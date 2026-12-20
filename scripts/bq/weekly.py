"""Weekly UTXO update that keeps nothing in BigQuery (the project is in the BigQuery sandbox: 10 GiB lifetime
storage, tables expire after 60 days). The cube lives as a parquet file on the `utxo-cube` GitHub release.

Usage: python weekly.py export | weekly | plan  [outdir] [cube.parquet]
export : reads the BigQuery cube table (a free table read, no query) and writes it as cube-<last day>.parquet.
weekly : takes the newest cube file, asks BigQuery for (a) the outputs created since its last complete day and
         (b) the spends since then, dated by the transaction that created each spent coin (~115 GB a run).
         Query results come back to the runner; no table is written. Applies them to the cube, rebuilds the
         metric files with the same maths as `backfill.py compute`, and writes the new cube file.
plan   : free dry run of the weekly queries.

Cube file columns: cdi, sdi (days since 2009-01-03; sdi = -1 for unspent), band, cb, ty, v (satoshis), n.
Its schema metadata `e` is the last complete day it holds.
"""
import datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, pandas as pd
import pyarrow as pa, pyarrow.parquet as pq

G0 = dt.date(2009, 1, 3)
GS = "DATE '2009-01-03'"
P = "`bigquery-public-data.crypto_bitcoin"
BUDGET = float(os.environ.get("BQ_BUDGET", 1050e9))
SAFE_BACK = 2           # the exported cube's last day(s) may be partial
KEYS = ["cdi", "sdi", "band", "cb", "ty"]
BAND = """CASE WHEN {x} < 10000000 THEN 0 WHEN {x} < 100000000 THEN 1 WHEN {x} < 1000000000 THEN 2
       WHEN {x} < 10000000000 THEN 3 WHEN {x} < 100000000000 THEN 4 ELSE 5 END"""
TY = """CASE {x} WHEN 'pubkey' THEN 0 WHEN 'pubkeyhash' THEN 1 WHEN 'scripthash' THEN 2
       WHEN 'witness_v0_keyhash' THEN 3 WHEN 'witness_v0_scripthash' THEN 3 WHEN 'witness_v1_taproot' THEN 4 ELSE 5 END"""
DI = lambda d: f"DATE_DIFF({d}, {GS}, DAY)"
TS = lambda d: f"TIMESTAMP(DATE '{d.isoformat()}')"
gi = lambda d: (d - G0).days
gd = lambda i: G0 + dt.timedelta(days=int(i))


def summary(lines):
    print("\n".join(lines))
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s:
        open(s, "a").write("```\n" + "\n".join(lines) + "\n```\n")


# ---------- cube file ----------
def save_cube(df, e, out, prefix="cube"):
    df = df.sort_values(KEYS).reset_index(drop=True)
    t = pa.table({"cdi": df.cdi.astype("int16"), "sdi": df.sdi.astype("int16"), "band": df.band.astype("int8"),
                  "cb": df.cb.astype("int8"), "ty": df.ty.astype("int8"), "v": df.v.astype("float64"),
                  "n": df.n.astype("int64")})
    t = t.replace_schema_metadata({"e": e.isoformat()})
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, f"{prefix}-{e.isoformat()}.parquet")
    pq.write_table(t, path, compression="zstd")
    print(f"wrote {path}: {len(df):,} rows, unspent {df.v[df.sdi < 0].sum()/1e8:,.2f} BTC")
    return path


def load_cube(path):
    t = pq.read_table(path)
    e = dt.date.fromisoformat(t.schema.metadata[b"e"].decode())
    df = t.to_pandas()
    for k in KEYS:
        df[k] = df[k].astype("int64")
    return df, e


def trim(df, e):
    """Cube as of day e: drop outputs created after e, mark spends after e as unspent."""
    ei = gi(e)
    df = df[df.cdi <= ei].copy()
    df.loc[df.sdi > ei, "sdi"] = -1
    return regroup(df)


def regroup(df):
    g = df.groupby(KEYS, as_index=False, sort=False)[["v", "n"]].sum()
    return g[g.n != 0].reset_index(drop=True)


def apply_window(cube, new_out, spends):
    """cube: as of e. new_out: outputs created after e (cdi, band, cb, ty, v, n), all counted as unspent first.
    spends: coins spent after e (cdi, sdi, band, cb, ty, v, n). Moves each spend from unspent to spent."""
    a = new_out.assign(sdi=-1)
    out_neg = spends.assign(sdi=-1, v=-spends.v, n=-spends.n)
    g = regroup(pd.concat([cube, a[KEYS + ["v", "n"]], out_neg[KEYS + ["v", "n"]], spends[KEYS + ["v", "n"]]], ignore_index=True))
    bad = g[(g.n < 0) | (g.v < -0.5)]
    return g, bad


# ---------- metrics from the cube (same maths as backfill.cmd_compute, without BigQuery) ----------
def compute(cube, e, out, cm=None):
    import backfill as B, metrics as M
    cm = B.coinmetrics() if cm is None else cm
    pr = cm.dropna(subset=["PriceUSD"])
    last_price = (pr["d"].max().date() - G0).days
    N = min(gi(e), last_price) + 1
    days = pd.date_range(G0, periods=N)
    Pr = pr.set_index("d")["PriceUSD"].reindex(days).ffill().bfill().to_numpy(float)
    print(f"days {N}, last day {days[-1].date()}, price {Pr[-1]:.0f}")
    c = cube[cube.cdi < N]
    cr = np.bincount(c.cdi, weights=c.v, minlength=N)[:N] / 1e8
    sp = c[(c.sdi >= 0) & (c.sdi < N)]
    core = sp.groupby(["cdi", "sdi"], as_index=False).v.sum()
    cdi, sdi, v = core.cdi.to_numpy(np.int64), core.sdi.to_numpy(np.int64), core.v.to_numpy() / 1e8
    print(f"core pairs {len(v):,}")
    created_L, spent_L = {}, {}
    pc, ps = Pr[sp.cdi.to_numpy()], Pr[sp.sdi.to_numpy()]
    w = sp.v.to_numpy()
    age = (sp.sdi - sp.cdi).to_numpy()
    for lab, names in (("band", M.BAND_NAMES), ("cb", ["noncoinbase", "coinbase"]), ("ty", M.TYPE_NAMES)):
        cl_, sl_ = c[lab].to_numpy(), sp[lab].to_numpy()
        for li, nm in enumerate(names):
            m = cl_ == li
            created_L[f"{lab}:{nm}"] = np.bincount(c.cdi.to_numpy()[m], weights=c.v.to_numpy()[m], minlength=N)[:N] / 1e8
            m = sl_ == li
            s = sp.sdi.to_numpy()[m]
            spent_L[f"{lab}:{nm}"] = {
                "v": np.bincount(s, weights=w[m], minlength=N)[:N] / 1e8,
                "cost": np.bincount(s, weights=w[m] * pc[m], minlength=N)[:N] / 1e8,
                "val": np.bincount(s, weights=w[m] * ps[m], minlength=N)[:N] / 1e8,
                "cds": np.bincount(s, weights=w[m] * age[m], minlength=N)[:N] / 1e8,
            }
    B.finish(N, days, Pr, cr, cdi, sdi, v, created_L, spent_L, cm, out)


# ---------- BigQuery ----------
def win(col, lo, hi, month=None):
    w = [f"{col} >= {TS(lo)}", f"{col} < {TS(hi + dt.timedelta(days=1))}"]
    if month:
        w.insert(0, f"{month} >= DATE_TRUNC(DATE '{lo.isoformat()}', MONTH)")
    return " AND ".join(w)


def new_out_sql(lo, hi):
    return f"""
SELECT {DI('DATE(o.block_timestamp)')} cdi, {BAND.format(x='o.value')} band, IF(t.h IS NOT NULL, 1, 0) cb,
  {TY.format(x='o.type')} ty, SUM(CAST(o.value AS FLOAT64)) v, COUNT(*) n
FROM {P}.outputs` o
LEFT JOIN (SELECT `hash` h FROM {P}.transactions` WHERE is_coinbase AND {win('block_timestamp', lo, hi, 'block_timestamp_month')}) t
  ON t.h = o.transaction_hash
WHERE o.type != 'nulldata' AND {win('o.block_timestamp', lo, hi)}
GROUP BY 1,2,3,4"""


def spends_sql(lo, hi):
    """Each input in the window, dated by the block time of the transaction that created the coin it spends.
    inputs.value and inputs.type are those of the spent output."""
    return f"""
SELECT {DI('DATE(t.block_timestamp)')} cdi, i.sdi, {BAND.format(x='i.value')} band, IF(t.is_coinbase, 1, 0) cb,
  {TY.format(x='i.type')} ty, SUM(CAST(i.value AS FLOAT64)) v, COUNT(*) n
FROM (SELECT spent_transaction_hash h, value, type, {DI('DATE(block_timestamp)')} sdi FROM {P}.inputs`
      WHERE spent_transaction_hash IS NOT NULL AND {win('block_timestamp', lo, hi)}) i
JOIN (SELECT `hash` h, block_timestamp, is_coinbase FROM {P}.transactions`
      WHERE block_timestamp < {TS(hi + dt.timedelta(days=1))}) t USING (h)
GROUP BY 1,2,3,4,5"""


def count_in_sql(lo, hi):
    return f"""SELECT COUNT(*) n FROM {P}.inputs`
WHERE spent_transaction_hash IS NOT NULL AND {win('block_timestamp', lo, hi)}"""


def client():
    import backfill as B
    return B.client()


def dry(c, sql):
    from google.cloud import bigquery
    return c.query(sql, job_config=bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)).total_bytes_processed


def fetch(c, sql, limit):
    from google.cloud import bigquery
    j = c.query(sql, job_config=bigquery.QueryJobConfig(use_query_cache=False, maximum_bytes_billed=int(limit)))
    df = j.result().to_dataframe(create_bqstorage_client=False)
    return df, j.total_bytes_billed or 0


def last_complete_day(c):
    r = list(c.query(f"""SELECT DATE(MAX(block_timestamp)) d FROM {P}.transactions`
               WHERE block_timestamp_month >= DATE_TRUNC(DATE_SUB(CURRENT_DATE(), INTERVAL 40 DAY), MONTH)""").result())[0]
    return r.d - dt.timedelta(days=1)


# ---------- steps ----------
def export(out):
    import backfill as B
    c = client()
    t = c.get_table(B.CUBE)
    print(f"reading {B.CUBE}: {t.num_rows:,} rows (a table read, not a query)")
    try:
        tb = c.list_rows(t).to_arrow(create_bqstorage_client=True)
    except Exception as ex:
        print("bqstorage unavailable, falling back:", str(ex)[:120])
        tb = c.list_rows(t).to_arrow(create_bqstorage_client=False)
    df = tb.to_pandas()
    cd = pd.to_datetime(df.cd); sd = pd.to_datetime(df.sd)
    g0 = pd.Timestamp(G0)
    df = pd.DataFrame({"cdi": (cd - g0).dt.days.astype("int64"),
                       "sdi": ((sd - g0).dt.days).fillna(-1).astype("int64"),
                       "band": df.band.astype("int64"), "cb": df.cb.astype("int64"), "ty": df.ty.astype("int64"),
                       "v": df.v.astype(float), "n": df.n.astype("int64")})
    mx = int(max(df.cdi.max(), df.sdi.max()))
    save_cube(regroup(df), gd(mx), out, prefix="rawcube")   # untrimmed copy, for checking the new maths
    e = gd(mx - SAFE_BACK)
    save_cube(trim(df, e), e, out)
    summary([f"exported {len(df):,} cube rows; last day {gd(mx)}; trimmed to {e}"])


def weekly(out, path):
    import backfill as B
    cube, e = load_cube(path)
    c = client()
    d = last_complete_day(c)
    print(f"cube file complete to {e}; chain data complete to {d}")
    if d <= e:
        summary([f"nothing new after {e}"]); return
    lo = e + dt.timedelta(days=1)
    q_out, q_sp, q_n = new_out_sql(lo, d), spends_sql(lo, d), count_in_sql(lo, d)
    est = dry(c, q_out) + dry(c, q_sp) + dry(c, q_n)
    used = B.month_used(c)
    print(f"window {lo}..{d}; estimate {est/1e9:.1f} GB; used this month {used/1e9:.1f} GB; budget {BUDGET/1e9:.0f} GB")
    if used + est > BUDGET:
        summary([f"SKIPPED: {used/1e9:.0f} GB used this month and this run needs about {est/1e9:.0f} GB.",
                 "The missed days are added by the first run that fits."]); return
    new_out, b1 = fetch(c, q_out, est * 1.1)
    spends, b2 = fetch(c, q_sp, est * 1.1)
    n_in = int(fetch(c, q_n, est * 1.1)[0].n[0])
    for df in (new_out, spends):
        for k in [k for k in KEYS if k in df]:
            df[k] = df[k].astype("int64")
    n_hit = int(spends.n.sum())
    nxt, bad = apply_window(cube, new_out, spends)
    lines = [f"added {lo} to {d}: new outputs {int(new_out.n.sum()):,}, spends {n_hit:,} of {n_in:,} inputs",
             f"unspent BTC {cube.v[cube.sdi < 0].sum()/1e8:,.2f} -> {nxt.v[nxt.sdi < 0].sum()/1e8:,.2f}",
             f"groups that went negative: {len(bad)}", f"billed {(b1 + b2)/1e9:.1f} GB"]
    summary(lines)
    if n_in - n_hit > max(10, 1e-5 * n_in) or len(bad):
        sys.exit("ABORT: spends do not line up with the cube; nothing written")
    save_cube(nxt, d, out)
    compute(nxt, d, out)


def plan():
    c = client()
    d = last_complete_day(c)
    lo = d - dt.timedelta(days=6)
    lines = [f"week {lo}..{d}"]
    for name, sql in (("new outputs", new_out_sql(lo, d)), ("spends dated by creating tx", spends_sql(lo, d)),
                      ("input count", count_in_sql(lo, d))):
        try:
            lines.append(f"{dry(c, sql)/1e9:9.2f} GB  {name}")
        except Exception as ex:
            lines.append(f"ERROR {name}: {str(ex)[:300]}")
    summary(lines)


if __name__ == "__main__":
    a = sys.argv[1:] + [None, None, None]
    if a[0] == "export": export(a[1] or "out_u")
    elif a[0] == "weekly": weekly(a[1] or "out_u", a[2])
    elif a[0] == "plan": plan()
    else: sys.exit(__doc__)
