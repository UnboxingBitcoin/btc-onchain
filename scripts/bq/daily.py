"""Daily UTXO update: adds only the new days to the BigQuery cube, so the holder metrics stay current
without re-scanning the whole chain.

Usage: python daily.py plan | seed | daily [outdir]
plan  : free dry run of every query + table/quota facts. Writes nothing.
seed  : ONE-TIME full scan (about the size of the original cube build) that saves the set of coins still
        unspent at the cube's last complete day, trims the cube to that day and checks both agree.
daily : reads the new days of inputs/outputs plus the unspent-coin table, updates the cube, then
        rebuilds the metric files (same as `backfill.py compute`). Skips the day if the month's
        BigQuery use would pass BUDGET; skipped days are picked up by the next run.

Tables in <project>.onchain:
  cube_g<N>  (cd, sd, band, cb, ty, v, n)  current generation named in `state`
  utxo       (k, p, v)  one row per output unspent at its time of adding; k = fingerprint of txid:index,
             p = created_day*1000 + band*100 + cb*10 + ty (days since 2009-01-03), v = satoshis.
             Rows spent later stay until compaction; `spent` lists their keys.
  spent      (k, sdi)   keys of utxo rows spent since the last compaction.
  state      one row: e (last complete day in the cube), cube (table name), utxo_rows, spent_rows.
Commit order is cube_g<N+1> -> append utxo -> append spent -> state. If a run dies before `state`,
the row counts no longer match and the next run compacts away the half-written rows.
"""
import datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from google.cloud import bigquery
import backfill as B

PROJECT, DS, P, GS = B.PROJECT, B.DS, B.P, B.GS
UTXO, SPENT, STATE = f"{DS}.utxo", f"{DS}.spent", f"{DS}.state"
BUDGET = float(os.environ.get("BQ_BUDGET", 1050e9))   # bytes per calendar month (free tier is 1 TiB = 1099.5 GB)
COMPACT_AT = int(os.environ.get("COMPACT_AT", 25_000_000))
SEED_BACK = 2                                           # days to step back from the cube's last day (it may be partial)

BAND = """CASE WHEN {x} < 10000000 THEN 0 WHEN {x} < 100000000 THEN 1 WHEN {x} < 1000000000 THEN 2
       WHEN {x} < 10000000000 THEN 3 WHEN {x} < 100000000000 THEN 4 ELSE 5 END"""
TY = """CASE {x} WHEN 'pubkey' THEN 0 WHEN 'pubkeyhash' THEN 1 WHEN 'scripthash' THEN 2
       WHEN 'witness_v0_keyhash' THEN 3 WHEN 'witness_v0_scripthash' THEN 3 WHEN 'witness_v1_taproot' THEN 4 ELSE 5 END"""
KEY = "FARM_FINGERPRINT(CONCAT({h}, ':', CAST({i} AS STRING)))"
DI = lambda d: f"DATE_DIFF({d}, {GS}, DAY)"            # day index since genesis
TS = lambda d: f"TIMESTAMP(DATE '{d.isoformat()}')"


def gi(d):  # date -> genesis day index
    return (d - B.G0).days


def win(col, lo, hi, month=None):
    """Time filter; lo=None means from the start of the chain. month names a partition column to prune on."""
    w = [f"{col} < {TS(hi + dt.timedelta(days=1))}"]
    if lo is not None:
        w.insert(0, f"{col} >= {TS(lo)}")
        if month:
            w.insert(0, f"{month} >= DATE_TRUNC(DATE '{lo.isoformat()}', MONTH)")
    return " AND ".join(w)


def out_sql(lo, hi, unspent_only=False):
    """Outputs created in [lo, hi] as (k, cdi, l, v, sdi): sdi is the spend day if spent within [lo, hi]."""
    return f"""
SELECT {KEY.format(h='o.transaction_hash', i='o.index')} k,
  {DI('DATE(o.block_timestamp)')} cdi,
  ({BAND.format(x='o.value')})*100 + IF(t.h IS NOT NULL, 1, 0)*10 + ({TY.format(x='o.type')}) l,
  CAST(o.value AS FLOAT64) v,
  {DI('DATE(i.block_timestamp)')} sdi
FROM {P}.outputs` o
LEFT JOIN (SELECT spent_transaction_hash h, spent_output_index x, block_timestamp FROM {P}.inputs`
           WHERE {win('block_timestamp', lo, hi)}) i
  ON i.h = o.transaction_hash AND i.x = o.index
LEFT JOIN (SELECT `hash` h FROM {P}.transactions` WHERE is_coinbase
           AND {win('block_timestamp', lo, hi, 'block_timestamp_month')}) t ON t.h = o.transaction_hash
WHERE o.type != 'nulldata' AND {win('o.block_timestamp', lo, hi)}
{"AND i.h IS NULL" if unspent_only else ""}"""


def in_sql(lo, hi):
    return f"""
SELECT {KEY.format(h='spent_transaction_hash', i='spent_output_index')} k, {DI('DATE(block_timestamp)')} sdi
FROM {P}.inputs` WHERE spent_transaction_hash IS NOT NULL
  AND {win('block_timestamp', lo, hi)}"""


def seed_unspent_sql(e):
    return f"SELECT k, cdi*1000 + l p, v FROM ({out_sql(None, e, unspent_only=True)})"


def trim_sql(cube, e):
    """Cube as of day e: drop outputs created after e, mark spends after e as unspent."""
    ei = gi(e)
    return f"""SELECT cd, IF(sd IS NOT NULL AND {DI('sd')} > {ei}, NULL, sd) sd, band, cb, ty, v, n
FROM `{cube}` WHERE {DI('cd')} <= {ei}"""


def regroup(sql):
    return f"""SELECT * FROM (SELECT cd, sd, band, cb, ty, SUM(v) v, SUM(n) n FROM ({sql})
GROUP BY cd, sd, band, cb, ty) WHERE n != 0"""


def unpack(alias=""):
    a = alias + "." if alias else ""
    return (f"DATE_ADD({GS}, INTERVAL DIV({a}p, 1000) DAY) cd, DIV(MOD({a}p, 1000), 100) band, "
            f"DIV(MOD({a}p, 100), 10) cb, MOD({a}p, 10) ty")


def check_sql(cube_x, utxo_x):
    return f"""
WITH a AS (SELECT cd, band, cb, ty, SUM(v) v, SUM(n) n FROM {cube_x} WHERE sd IS NULL GROUP BY 1,2,3,4),
     b AS (SELECT {unpack()}, v FROM {utxo_x}),
     bb AS (SELECT cd, band, cb, ty, SUM(v) v, COUNT(*) n FROM b GROUP BY 1,2,3,4)
SELECT COUNT(*) ngroups, COUNTIF(a.v IS NULL OR bb.v IS NULL OR a.v != bb.v OR a.n != bb.n) bad,
       SUM(IFNULL(a.v,0))/1e8 cube_btc, SUM(IFNULL(bb.v,0))/1e8 utxo_btc, SUM(IFNULL(a.n,0)) cube_n, SUM(IFNULL(bb.n,0)) utxo_n
FROM a FULL JOIN bb USING (cd, band, cb, ty)"""


def spent_old_sql(utxo_x, in_x, ei):
    return f"""SELECT u.k, DIV(u.p, 1000) cdi, MOD(u.p, 1000) l, u.v, i.sdi
FROM {utxo_x} u JOIN {in_x} i ON i.k = u.k WHERE DIV(u.p, 1000) <= {ei}"""


def next_cube_sql(cube, e, so_x, nn_x):
    dl = lambda x: f"DATE_ADD({GS}, INTERVAL {x} DAY)"
    lv = "DIV(l, 100) band, DIV(MOD(l, 100), 10) cb, MOD(l, 10) ty"
    return regroup(f"""{trim_sql(cube, e)}
UNION ALL SELECT {dl('cdi')} cd, CAST(NULL AS DATE) sd, {lv}, -v, -1 FROM {so_x}
UNION ALL SELECT {dl('cdi')} cd, {dl('sdi')} sd, {lv}, v, 1 FROM {so_x}
UNION ALL SELECT {dl('cdi')} cd, IF(sdi IS NULL, NULL, {dl('sdi')}) sd, {lv}, v, 1 FROM {nn_x}""")


def compact_sql(utxo_x, spent_x, ei):
    return f"""SELECT u.k, u.p, u.v FROM {utxo_x} u
LEFT JOIN (SELECT DISTINCT k FROM {spent_x} WHERE sdi <= {ei}) s ON s.k = u.k
WHERE s.k IS NULL AND DIV(u.p, 1000) <= {ei}"""



# ---------- plumbing ----------
c = None
billed = 0


def cl():
    global c
    if c is None:
        c = B.client()
    return c


def run(sql, dest=None, mode="WRITE_TRUNCATE", dry=False):
    global billed
    cfg = bigquery.QueryJobConfig(use_query_cache=False, dry_run=dry)
    if dest and not dry:
        cfg.destination = dest; cfg.write_disposition = mode
    j = cl().query(sql, job_config=cfg)
    if dry:
        return j.total_bytes_processed
    r = j.result(); billed += j.total_bytes_billed or 0
    return r


def one(sql):
    return list(run(sql))[0]


def table(name):
    try:
        return cl().get_table(name)
    except Exception:
        return None


def read_state():
    t = table(STATE)
    if not t or not t.num_rows:
        return None
    r = one(f"SELECT * FROM `{STATE}`")
    return {"e": r.e, "cube": r.cube, "utxo_rows": r.utxo_rows, "spent_rows": r.spent_rows}


def write_state(e, cube):
    s = {"e": e.isoformat(), "cube": cube, "utxo_rows": int(table(UTXO).num_rows),
         "spent_rows": int(table(SPENT).num_rows), "updated": dt.datetime.utcnow().isoformat()}
    schema = [bigquery.SchemaField("e", "DATE"), bigquery.SchemaField("cube", "STRING"),
              bigquery.SchemaField("utxo_rows", "INT64"), bigquery.SchemaField("spent_rows", "INT64"),
              bigquery.SchemaField("updated", "TIMESTAMP")]
    cl().load_table_from_json([s], STATE, job_config=bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE", schema=schema)).result()
    print("state ->", s)


def keep_alive(*names):
    """Tables in a dataset with a default expiry (e.g. the BigQuery sandbox) would vanish; push it back."""
    for n in names:
        t = table(n)
        if t is not None and t.expires is not None:
            try:
                t.expires = dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=59)
                cl().update_table(t, ["expires"])
            except Exception as e:
                print("WARN could not extend expiry of", n, str(e)[:160])


def last_complete_day():
    r = one(f"""SELECT DATE(MAX(block_timestamp)) d FROM {P}.transactions`
               WHERE block_timestamp_month >= DATE_TRUNC(DATE_SUB(CURRENT_DATE(), INTERVAL 40 DAY), MONTH)""")
    return r.d - dt.timedelta(days=1)


def summary(lines):
    print("\n".join(lines))
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s:
        open(s, "a").write("```\n" + "\n".join(lines) + "\n```\n")


# ---------- steps ----------
def compact(e):
    ei = gi(e)
    print(f"compacting utxo to day {e} (rows {table(UTXO).num_rows:,}, spent keys {table(SPENT).num_rows:,})")
    run(compact_sql(f"`{UTXO}`", f"`{SPENT}`", ei), dest=UTXO)
    run(f"SELECT k, sdi FROM `{SPENT}` WHERE FALSE", dest=SPENT)


def seed():
    old = read_state()
    cube = old["cube"] if old else B.CUBE
    t = table(cube)
    if t is None:
        sys.exit(f"no cube table {cube}: run bq-backfill query first")
    mx = one(f"SELECT MAX(GREATEST(cd, IFNULL(sd, cd))) d FROM `{cube}`").d
    e = mx - dt.timedelta(days=SEED_BACK)
    sql_u = seed_unspent_sql(e)
    est = run(sql_u, dry=True)
    used = B.month_used(cl())
    print(f"seed day {e}; estimate {est/1e9:.1f} GB; used this month {used/1e9:.1f} GB; guard {B.GUARD/1e9:.0f} GB")
    ut = table(UTXO)
    resume = ut is not None and bool(ut.num_rows) and not old
    if not resume and used + est > B.GUARD:
        sys.exit("ABORT: the seed would pass the monthly guard; try again next month")
    g1 = f"{DS}.cube_g1" if cube != f"{DS}.cube_g1" else f"{DS}.cube_g2"
    run(regroup(trim_sql(cube, e)), dest=g1)
    if resume:
        print(f"reusing the unspent table from an earlier seed attempt ({ut.num_rows:,} rows)")
    else:
        run(sql_u, dest=UTXO)
    run(f"SELECT CAST(0 AS INT64) k, CAST(0 AS INT64) sdi FROM (SELECT 1) WHERE FALSE", dest=SPENT)
    chk = one(check_sql(f"`{g1}`", f"`{UTXO}`"))
    lines = [f"seed day {e}", f"unspent BTC: cube {chk.cube_btc:,.4f} / utxo table {chk.utxo_btc:,.4f}",
             f"unspent outputs: cube {chk.cube_n:,} / utxo table {chk.utxo_n:,}",
             f"groups {chk.ngroups:,}, mismatched {chk.bad:,}", f"billed {billed/1e9:.1f} GB"]
    summary(lines)
    if abs(chk.cube_btc - chk.utxo_btc) > 1e-6 * max(chk.cube_btc, 1):
        sys.exit("ABORT: the unspent set does not match the cube; state not written")
    write_state(e, g1)
    keep_alive(g1, UTXO, SPENT, STATE)
    if cube != g1:   # the trimmed copy replaces it; frees room in a 10 GB sandbox
        cl().delete_table(cube, not_found_ok=True); print("removed", cube)


def daily(out="out_u"):
    st = read_state()
    if not st:
        summary(["Not set up yet: run this workflow once with step = seed."]); return
    e, cube = st["e"], st["cube"]
    ut, sp = table(UTXO), table(SPENT)
    if ut.num_rows != st["utxo_rows"] or sp.num_rows != st["spent_rows"]:
        print("a previous run stopped half way; cleaning up first")
        compact(e); write_state(e, cube)
    elif sp.num_rows > COMPACT_AT:
        compact(e); write_state(e, cube)
    d = last_complete_day()
    print(f"cube is complete to {e}; chain data complete to {d}")
    if d <= e:
        print("nothing new"); return
    lo, ei, di = e + dt.timedelta(days=1), gi(e), gi(d)
    # budget: the new days, the unspent table, the cube, plus ~8 GB for rebuilding the metric files
    est = run(in_sql(lo, d), dry=True) + run(out_sql(lo, d), dry=True) + table(UTXO).num_bytes + table(cube).num_bytes + 8e9
    used = B.month_used(cl())
    print(f"window {lo}..{d}; estimate {est/1e9:.1f} GB; used this month {used/1e9:.1f} GB; budget {BUDGET/1e9:.0f} GB")
    if used + est > BUDGET:
        summary([f"SKIPPED: {used/1e9:.0f} GB used this month; this run needs about {est/1e9:.0f} GB.",
                 "The missed days are added by the first run that fits the budget."])
        return
    NI, NN, SO = f"{DS}.stg_in", f"{DS}.stg_new", f"{DS}.stg_spent_old"
    run(in_sql(lo, d), dest=NI)
    run(out_sql(lo, d), dest=NN)
    run(spent_old_sql(f"`{UTXO}`", f"`{NI}`", ei), dest=SO)
    n_in = table(NI).num_rows
    n_hit = table(SO).num_rows + one(f"SELECT COUNT(*) n FROM `{NN}` WHERE sdi IS NOT NULL").n
    miss = n_in - n_hit
    print(f"inputs {n_in:,}; matched to a known output {n_hit:,}; unmatched {miss:,}")
    if miss > max(10, 1e-5 * n_in):
        sys.exit("ABORT: too many spends point at outputs the unspent table does not know; nothing changed")
    nxt = f"{DS}.cube_g{int(cube.rsplit('_g', 1)[1]) + 1 if '_g' in cube else 1}"
    run(next_cube_sql(cube, e, f"`{SO}`", f"`{NN}`"), dest=nxt)
    run(f"SELECT k, cdi*1000 + l p, v FROM `{NN}` WHERE sdi IS NULL", dest=UTXO, mode="WRITE_APPEND")
    run(f"SELECT k, sdi FROM `{SO}`", dest=SPENT, mode="WRITE_APPEND")
    write_state(d, nxt)
    if nxt != cube:
        cl().delete_table(cube, not_found_ok=True)
    keep_alive(nxt, UTXO, SPENT, STATE)
    summary([f"added {lo} to {d} ({di - ei} days); inputs {n_in:,}, unmatched {miss:,}",
             f"new unspent outputs {table(UTXO).num_rows - st['utxo_rows']:,}; billed {billed/1e9:.1f} GB before metrics"])
    compute(out)


def compute(out):
    st = read_state()
    B.CUBE = st["cube"] if st else B.CUBE
    B.cmd_compute(out)


def plan():
    """Free: dry-run every query with stand-ins for tables that do not exist yet."""
    cube = B.CUBE
    st = read_state() if table(STATE) else None
    if st:
        cube = st["cube"]
    lines = []
    ds = cl().get_dataset(DS)
    lines.append(f"dataset default expiry: {ds.default_table_expiration_ms and ds.default_table_expiration_ms/864e5} days")
    for n in (cube, UTXO, SPENT, STATE):
        t = table(n)
        lines.append(f"{n}: " + (f"{t.num_rows:,} rows, {t.num_bytes/1e9:.2f} GB, expires {t.expires}" if t else "absent"))
    lines.append(f"used this month {B.month_used(cl())/1e9:.1f} GB")
    try:   # DML is refused in the BigQuery sandbox (no billing account); a dry run costs nothing
        run(f"DELETE FROM `{cube}` WHERE FALSE", dry=True); lines.append("billing: DML allowed, so billing is on (not the sandbox)")
    except Exception as ex:
        lines.append(f"billing: DML refused: {str(ex)[:300]}")
    d = last_complete_day()
    mx = one(f"SELECT MAX(GREATEST(cd, IFNULL(sd, cd))) d FROM `{cube}`").d if table(cube) else None
    e = (st["e"] if st else mx - dt.timedelta(days=SEED_BACK))
    lines.append(f"cube last day {mx}; seed/state day {e}; chain complete to {d}")
    lo = e + dt.timedelta(days=1)
    U = "(SELECT CAST(1 AS INT64) k, CAST(5000 AS INT64) p, 1.0 v)"
    I = "(SELECT CAST(1 AS INT64) k, CAST(5 AS INT64) sdi)"
    N = "(SELECT CAST(1 AS INT64) k, CAST(5 AS INT64) cdi, CAST(0 AS INT64) l, 1.0 v, CAST(NULL AS INT64) sdi)"
    seed_sql = seed_unspent_sql(e)
    Q = {
        "seed: unspent set (one time)": seed_sql,
        "seed: trim cube (one time)": regroup(trim_sql(cube, e)),
        f"daily: inputs {lo}..{d}": in_sql(lo, d),
        f"daily: outputs {lo}..{d}": out_sql(lo, d),
        "daily: spends of old coins (stand-in tables)": spent_old_sql(U, I, gi(e)),
        "daily: new cube (stand-in tables)": next_cube_sql(cube, e, N.replace("CAST(NULL AS INT64) sdi", "CAST(6 AS INT64) sdi"), N),
        "daily: compaction (stand-in tables)": compact_sql(U, I, gi(e)),
        "seed check (stand-in unspent table)": check_sql(f"`{cube}`", U),
        "weekly: spends of the last 7 days dated by their creating transaction": f"""
SELECT DATE(t.block_timestamp) cd, i.sd, {BAND.format(x='i.value')} band, IF(t.is_coinbase,1,0) cb, {TY.format(x='i.type')} ty,
  SUM(CAST(i.value AS FLOAT64)) v, COUNT(*) n
FROM (SELECT spent_transaction_hash h, value, type, DATE(block_timestamp) sd FROM {P}.inputs`
      WHERE spent_transaction_hash IS NOT NULL AND {win('block_timestamp', d - dt.timedelta(days=6), d)}) i
JOIN (SELECT `hash` h, block_timestamp, is_coinbase FROM {P}.transactions` WHERE block_timestamp < {TS(d + dt.timedelta(days=1))}) t USING (h)
GROUP BY 1,2,3,4,5""",
        f"catch-up: spends {lo}..{d} dated by their creating transaction": f"""
SELECT DATE(t.block_timestamp) cd, i.sd, SUM(CAST(i.value AS FLOAT64)) v
FROM (SELECT spent_transaction_hash h, value, type, DATE(block_timestamp) sd FROM {P}.inputs`
      WHERE spent_transaction_hash IS NOT NULL AND {win('block_timestamp', lo, d)}) i
JOIN (SELECT `hash` h, block_timestamp, is_coinbase FROM {P}.transactions` WHERE block_timestamp < {TS(d + dt.timedelta(days=1))}) t USING (h)
GROUP BY 1,2""",
    }
    for name, sql in Q.items():
        try:
            b = run(sql, dry=True); lines.append(f"{b/1e9:9.2f} GB  {name}")
        except Exception as ex:
            lines.append(f"ERROR {name}: {str(ex)[:400]}")
    summary(lines)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "plan": plan()
    elif cmd == "seed": seed()
    elif cmd == "daily": daily(*(sys.argv[2:3]))
    else: sys.exit(__doc__)
