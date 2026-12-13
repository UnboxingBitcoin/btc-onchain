// Plain-language explanations for every indicator on the page.
// Each entry: t = name, w = what it shows, c = how it's worked out, r = how to read it, n = what to keep in mind,
// l = the lines drawn on that chart. Keys are chart ids; u- charts reuse their c- twin where they match.
window.INFO = {
  "cs": {
    t: "On-chain score",
    w: "One number from 0 to 100 that combines seven of the most watched on-chain valuation indicators. Low means Bitcoin looks cheap on chain, high means it looks hot.",
    c: "Each indicator is scaled to 0–100 between the level where past cycle lows formed (0) and the level where past cycle tops formed (100), and capped at both ends. The seven are MVRV (1 to 3.5), MVRV Z-score (0 to 7), NUPL (0 to 0.75), STH MVRV (0.8 to 1.5), supply in profit (50% to 95%), Mayer multiple (0.8 to 2.4) and Puell multiple (0.5 to 4). The score is the plain average of the seven, so each counts equally. A day needs at least five of them to get a score.",
    r: "Under 25 is cheap: most indicators sit near where past cycle lows formed. 25 to 55 is neutral, 55 to 75 is heated, and above 75 is hot, the zone of past cycle tops. The rows under the score show which indicators pull it up or down.",
    n: "The ranges come from past cycles, and recent tops have peaked lower than earlier ones, so a top may form before the score reaches 100. It is a valuation gauge, not a timing signal.",
    l: [["On-chain score", "Daily average of the seven scaled indicators."], ["BTC price", "Daily close, on the left axis."]]
  },
  "c-cb": {
    t: "Price vs cost bases",
    w: "Compares Bitcoin's price with the average price that different groups of holders paid for their coins. It shows at a glance which groups are sitting on profit and which are under water.",
    c: "Realized price is realized cap divided by supply, where realized cap values every coin at the price on the day it last moved. The short-term holder (STH) line does the same for coins that moved in the last 155 days, and the long-term holder (LTH) line for coins older than that. The 200-week average is the mean daily close over the last 1,400 days.",
    r: "When price is above a line, that group is in profit on average. In bull markets the STH line tends to act as a floor, and a clean break below it often marks a shake-out. Price near or under the realized price or the 200-week average has marked the deepest value zones of past cycles.",
    n: "Cost bases move slowly. They are levels to watch, not timing signals on their own.",
    l: [["Price", "Daily close of BTC in USD."], ["Realized", "Average cost of every coin, at the price it last moved."], ["STH", "Average cost of coins moved in the last 155 days, the recent buyers."], ["LTH", "Average cost of coins held longer than 155 days."], ["200W MA", "Average daily close of the last 200 weeks."]]
  },
  "c-mb": {
    t: "Mayer bands",
    w: "Shows price against its 200-day moving average, with a cheap band at 0.8× and an overheated band at 2.4× that average.",
    c: "The 200-day average is the mean of the last 200 daily closes. The bands are that average multiplied by 0.8 and by 2.4. The ratio of price to the average is the Mayer multiple.",
    r: "Price under the 0.8× band has happened only in deep bear phases and has been a strong buying zone. Price above 2.4× marked the blow-off tops of 2013 and 2017. Most of the time price lives between the 200-day line and about 1.5×.",
    n: "The 2021 top peaked well below 2.4×, so the upper band may now be too high to be reached.",
    l: [["Price", "Daily close of BTC in USD."], ["200D MA", "Average of the last 200 daily closes."], ["0.8×", "80% of the 200-day average, the cheap line."], ["2.4×", "2.4 times the 200-day average, the overheated line."]]
  },
  "c-mvrv": {
    t: "MVRV",
    w: "Market Value to Realized Value. It tells you how far the market price is above or below the average price holders paid.",
    c: "Market cap divided by realized cap. Market cap is price × supply. Realized cap values each coin at the price when it last moved, so it approximates what the whole network paid. STH and LTH versions use the cost basis of each cohort instead.",
    r: "Above 1 the average coin is in profit; below 1 the average coin is under water, which has only happened near cycle bottoms. Above about 3.5 holders are sitting on very large gains and past cycle tops have formed there. STH MVRV near 1 means recent buyers are at break-even, a level that often acts as support in uptrends and resistance in downtrends.",
    n: "Each cycle's peak MVRV has been lower than the one before, so the top zone may arrive earlier than 3.5.",
    l: [["MVRV", "All coins: market cap ÷ realized cap."], ["STH MVRV", "Price ÷ the average cost of recent buyers (coins under 155 days)."], ["LTH MVRV", "Price ÷ the average cost of long-term holders."]]
  },
  "sthmvrv": {
    t: "STH MVRV",
    w: "Short-term holder MVRV shows whether recent buyers, people whose coins moved in the last 155 days, are in profit or loss.",
    c: "Price divided by the short-term holder realized price, which is the average price at which coins younger than 155 days last moved.",
    r: "Near 1.0 recent buyers are at break-even, and that level often decides the trend: holding above it keeps an uptrend healthy, failing below it signals stress. Under 0.9 recent buyers are deep in loss and tend to capitulate, which has marked local bottoms. Above about 1.3 they hold big paper gains, and local tops have formed there.",
    n: "This reacts much faster than full MVRV, so it is better for swings within a cycle than for the cycle itself."
  },
  "c-z": {
    t: "MVRV Z-score",
    w: "Measures how stretched market cap is above realized cap, scaled by how volatile market cap has been through history.",
    c: "(Market cap − realized cap) ÷ the standard deviation of market cap over all history up to that day.",
    r: "Below 0 the market is priced under its aggregate cost, which has marked every major cycle low. Between 0 and 3 is normal. Above 7 has marked the cycle tops of 2011, 2013 and 2017, and 2021 came close.",
    n: "Peak readings have fallen each cycle as Bitcoin grows and volatility drops, so treat 7 as an outer limit, not a target."
  },
  "c-zb": {
    t: "MVRV Z-score as price levels",
    w: "Turns the Z-score zones into dollar prices so you can see where BTC would sit at a Z of 0, 3 and 7 today.",
    c: "Z = 0 is the realized price. The Z = 3 and Z = 7 lines are the prices at which market cap would be 3 or 7 standard deviations above realized cap, divided by supply.",
    r: "The gap between price and each line shows how far the market is from historical cheap and hot levels in plain dollars. Price at the Z = 0 line has been a generational buy; price approaching the Z = 7 line has been a cycle top.",
    n: "The levels move every day as realized cap and volatility change.",
    l: [["Price", "Daily close of BTC in USD."], ["Z = 0", "The realized price, where the Z-score is zero."], ["Z = 3", "Price at which the Z-score would reach 3."], ["Z = 7", "Price at which the Z-score would reach 7, the historical top zone."]]
  },
  "c-may": {
    t: "Mayer multiple",
    w: "How far price is above or below its 200-day average, as a single number.",
    c: "Price ÷ the 200-day moving average of price.",
    r: "Below 0.8 price is at least 20% under its 200-day average, a rare cheap zone. Around 1.0 price sits on the average. 1.5 to 2.4 is stretched, and above 2.4 has marked overextended tops in earlier cycles.",
    n: "It only looks at price, not on-chain behaviour, so pair it with MVRV or NUPL."
  },
  "c-tmm": {
    t: "Investor price & true market mean",
    w: "Two refined cost-basis models that try to estimate what active investors, rather than every coin ever mined, paid on average.",
    c: "Both come from BGeometrics. They start from the realized cap and leave out coins that look lost or long dormant, and coins still held by miners, then divide by the supply that remains. This gives a cost basis for the coins that actually trade.",
    r: "Price above these lines means active investors are in profit on average. Losing the true market mean has historically marked the move from bull to bear, and reclaiming it has marked recoveries.",
    n: "These are model estimates; the exact exclusions differ between data providers.",
    l: [["Price", "Daily close of BTC in USD."], ["True market mean", "Average cost of actively traded coins."], ["Investor price", "Average cost of coins held by investors rather than miners."]]
  },
  "c-nupl": {
    t: "NUPL",
    w: "Net Unrealized Profit/Loss: the share of Bitcoin's market cap that is unrealized profit. It works like a sentiment gauge built from on-chain cost.",
    c: "(Market cap − realized cap) ÷ market cap. The cohort versions use each group's realized cap and supply.",
    r: "Below 0 the network is in net loss, called capitulation. 0 to 0.25 is hope or fear, 0.25 to 0.5 optimism, 0.5 to 0.75 belief or greed, and above 0.75 euphoria, which has marked past cycle tops.",
    n: "Like MVRV, the peaks have been lower in each cycle.",
    l: [["NUPL", "All holders."], ["STH", "Recent buyers, coins under 155 days."], ["LTH", "Long-term holders."]]
  },
  "c-prof": {
    t: "Supply in profit",
    w: "The share of all BTC whose price when it last moved was below today's price.",
    c: "For each coin, compare the price on the day it last moved with today's price, then count the coins that are in profit as a share of supply.",
    r: "Above 95% almost everyone is in profit, which happens in strong rallies and near tops. Under 50% most supply is in loss, a rare condition seen near cycle bottoms. The 50% line is drawn for reference.",
    n: "It can stay above 90% for months in a bull market, so high readings alone are not a sell signal."
  },
  "c-sopr": {
    t: "SOPR",
    w: "Spent Output Profit Ratio shows whether coins being moved today are being sold at a profit or a loss.",
    c: "For every coin spent, divide its USD value when spent by its USD value when it was created, then combine across all coins. The chart shows a 7-day average. The STH line uses only coins younger than 155 days.",
    r: "Above 1 holders are taking profit; below 1 they are taking losses. In uptrends dips to 1 often hold because holders refuse to sell at a loss. In downtrends 1 tends to act as a ceiling as holders sell at break-even. Long stretches below 1 mark capitulation.",
    n: "It is noisy day to day, which is why it is smoothed here.",
    l: [["SOPR", "All coins spent."], ["STH", "Coins spent within 155 days of their last move."]]
  },
  "sthsopr": {
    t: "STH SOPR",
    w: "SOPR for recent buyers only, showing whether people who bought in the last 155 days are selling at a profit or a loss.",
    c: "USD value of short-term coins when spent ÷ their USD value when they were bought, averaged over 7 days.",
    r: "Below 1 recent buyers are selling at a loss, typical of fear and local bottoms. Bounces off 1 in an uptrend show buyers defending their cost. Sharp spikes above 1 show quick profit taking.",
    n: "This is the most reactive profit gauge on the page and swings a lot."
  },
  "c-nrpl": {
    t: "Net realized profit / loss",
    w: "The dollar amount of profit minus loss locked in each day by coins that moved.",
    c: "Realized profit (gain on coins spent above their cost) minus realized loss (loss on coins spent below their cost), 7-day average.",
    r: "Large green bursts mean heavy profit taking, which tends to cluster near local tops. Deep red troughs mean holders are dumping at a loss, which tends to happen at capitulation bottoms.",
    n: "Values grow with Bitcoin's market cap, so compare against recent history rather than old cycles."
  },
  "c-cdd": {
    t: "Coin days destroyed",
    w: "Tracks how much old coin is moving. Long-held coins moving can signal experienced holders selling.",
    c: "Each coin builds one coin day for every day it sits unmoved. When it moves, those coin days are destroyed: 1 BTC held for 100 days destroys 100 coin days. The chart shows the 30-day average.",
    r: "Spikes mean old coins are waking up, often because long-term holders are selling into strength. Quiet readings mean old holders are sitting tight.",
    n: "Exchanges and custodians moving coins between their own wallets can cause false spikes."
  },
  "c-vdd": {
    t: "VDD multiple",
    w: "Value days destroyed compared with its normal level, showing whether old coins are being spent at high prices.",
    c: "Coin days destroyed multiplied by price gives value days destroyed. That is divided by its own 365-day average.",
    r: "Above about 2.9 old coins are being spent heavily at high prices, a pattern seen near cycle tops. Readings below 1 mean old holders are inactive, typical of bottoming phases.",
    n: "Single custodial reshuffles can push it up for a day or two."
  },
  "u-lso": {
    t: "Long-term holder SOPR",
    w: "SOPR for coins held longer than 155 days, showing how much profit experienced holders take when they sell.",
    c: "USD value of long-term coins when spent ÷ their USD value when last moved, averaged over 7 days. Computed by this site from the UTXO set.",
    r: "High spikes mean long-term holders are cashing out at large multiples, which happens through bull-market tops. Dips toward or below 1 mean even long-term holders are selling at a loss, a sign of deep capitulation.",
    n: "Few long-term coins move each day, so single large sales can cause spikes."
  },
  "u-pl": {
    t: "Net realized profit / loss",
    w: "The dollar amount of profit minus loss locked in each day by coins that moved, computed by this site from the UTXO set.",
    c: "Realized profit minus realized loss across all coins spent, 30-day average.",
    r: "Green means the market is taking profit, which clusters near tops. Red means it is taking losses, which clusters near capitulation bottoms.",
    n: "Compare against recent history; amounts scale with market cap."
  },
  "u-pl2": {
    t: "Realized profit vs loss",
    w: "Shows realized profit and realized loss as two separate lines instead of netting them.",
    c: "Daily USD profit on coins sold above cost, and USD loss on coins sold below cost, each as a 30-day average on a log scale.",
    r: "When the profit line pulls far above the loss line the market is in a profit-taking phase. When loss catches up or crosses above profit, sellers are capitulating.",
    n: "Both lines rise over time with the size of the market.",
    l: [["Profit", "USD gained on coins sold above their cost."], ["Loss", "USD lost on coins sold below their cost."]]
  },
  "u-vdd": {
    t: "Value days destroyed",
    w: "Coin days destroyed weighted by price, showing the dollar weight of old coins moving.",
    c: "Coin days destroyed × price, 30-day average. Computed by this site from the UTXO set.",
    r: "Rising values mean old coins are moving at high prices, which happens as long-term holders distribute in bull markets.",
    n: "This is the raw value; the VDD multiple chart compares it with its yearly norm."
  },
  "u-sth": {
    t: "STH vs LTH supply",
    w: "How much BTC is held by recent buyers versus long-term holders.",
    c: "Coins that last moved within 155 days count as short-term holder supply; older coins count as long-term holder supply.",
    r: "Long-term supply rises when holders accumulate and sit tight, typical of bear markets. It falls when they sell to new buyers, typical of bull markets, while short-term supply rises.",
    n: "Long-term supply rises automatically as coins age past 155 days, so a rise lags actual buying.",
    l: [["STH supply", "BTC last moved under 155 days ago."], ["LTH supply", "BTC last moved over 155 days ago."]]
  },
  "u-old": {
    t: "Supply last moved over 1, 3, 5 and 10 years ago",
    w: "The share of supply that has not moved for at least 1, 3, 5 or 10 years. It shows how much Bitcoin is held by patient or lost wallets.",
    c: "For each age band, the BTC that has not moved for at least that long, as a percentage of circulating supply. Computed by this site from the UTXO set.",
    r: "Rising lines mean holders are not selling. Falling lines mean old coins are being spent, which tends to happen in bull markets as long-term holders take profit.",
    n: "Some of the oldest coins are probably lost forever and will never move.",
    l: [["> 1 yr", "Coins unmoved for at least 1 year."], ["> 3 yr", "At least 3 years."], ["> 5 yr", "At least 5 years."], ["> 10 yr", "At least 10 years."]]
  },
  "u-live": {
    t: "Liveliness",
    w: "A single number for how active long-held coins are over Bitcoin's whole history.",
    c: "Total coin days destroyed since launch ÷ total coin days created since launch. Computed by this site from the UTXO set.",
    r: "It rises when old coins are spent, which happens as long-term holders sell in bull markets. It falls when coins sit still and holders accumulate.",
    n: "It changes slowly; the direction matters more than the level."
  },
  "u-mn1": {
    t: "Miner coins spent per day",
    w: "How much BTC from mining rewards is being spent each day.",
    c: "BTC from coinbase outputs, the new coins paid to miners, that are spent each day, as a 30-day average. Computed by this site from the UTXO set.",
    r: "Rising spending can mean miners are selling more, often under financial pressure or into strength. Falling spending means miners are holding.",
    n: "Spending is not always selling; miners also move coins between their own wallets."
  },
  "u-mn2": {
    t: "Miner SOPR",
    w: "SOPR for coins that came straight from mining rewards, showing whether miners are selling at a profit.",
    c: "USD value of coinbase coins when spent ÷ their USD value when mined, 30-day average. Computed by this site from the UTXO set.",
    r: "Below 1 miners are selling coins for less than they were worth when mined, a sign of stress. Well above 1 they are selling into strength.",
    n: "Miner flows are a small part of daily volume, so this reflects miner health more than market direction."
  },
  "c-xf": {
    t: "Exchange net flow",
    w: "Whether coins are moving onto exchanges or off them, in dollars.",
    c: "Outflows minus inflows across tracked exchange wallets, 7-day average in USD.",
    r: "Green bars are net withdrawals: coins leaving exchanges, usually to self-custody, which reduces supply ready to sell. Red bars are net deposits, which can come before selling.",
    n: "Exchange wallet labels are incomplete, and internal wallet moves can cause big one-off bars."
  },
  "c-xs": {
    t: "BTC on exchanges",
    w: "How much BTC sits in known exchange wallets.",
    c: "Exchange supply from Coin Metrics, based on labelled exchange addresses.",
    r: "A falling balance means coins are leaving for self-custody or long-term storage, which tightens available supply. A rising balance means more coins are ready to be sold.",
    n: "Coins held by ETF custodians may not be counted as exchange supply."
  },
  "c-etf": {
    t: "Spot ETF daily flow",
    w: "How much BTC US spot Bitcoin ETFs bought or sold each day.",
    c: "Net creations minus redemptions across all US spot ETFs, converted to BTC. Source: Farside.",
    r: "Green bars mean new money is buying BTC through ETFs. Red bars mean investors are redeeming. Streaks matter more than single days.",
    n: "Flows are reported with a delay of about a day."
  },
  "c-etfh": {
    t: "BTC held by US spot ETFs",
    w: "The running total of BTC held by US spot Bitcoin ETFs.",
    c: "Cumulative sum of daily ETF flows in BTC.",
    r: "A rising line means institutions and advisers keep adding exposure. A flat or falling line means demand from this channel has stalled.",
    n: "Holdings rise when investors buy shares, not when the price rises."
  },
  "c-stb": {
    t: "Stablecoin supply",
    w: "The total value of USD stablecoins in circulation.",
    c: "Sum of all USD-pegged stablecoins from DefiLlama.",
    r: "Growing supply means more dollars are sitting on crypto rails, ready to buy BTC and other assets. Shrinking supply means capital is leaving crypto.",
    n: "Not all stablecoins are aimed at Bitcoin; much of it serves trading and payments elsewhere."
  },
  "c-cbp": {
    t: "Coinbase premium",
    w: "Whether US buyers on Coinbase are paying more or less than traders on Binance.",
    c: "(Coinbase BTC-USD daily close − Binance BTC-USDT daily close) ÷ Binance close, as a percentage, 7-day average.",
    r: "A positive premium means US demand, often institutional, is strong. A negative premium means US investors are selling or demand is weak.",
    n: "Moves in the USDT peg can distort it slightly."
  },
  "c-hr": {
    t: "Hashrate & hash ribbons",
    w: "How much computing power secures Bitcoin, and whether miners are under stress.",
    c: "The 30-day and 60-day averages of estimated network hashrate, in exahashes per second.",
    r: "When the 30-day line falls under the 60-day line, miners are switching machines off, a capitulation phase. When it crosses back above, the stress is over, and that recovery has historically been a good buying signal.",
    n: "Hashrate is estimated from block times, so short-term readings are noisy.",
    l: [["30D", "30-day average hashrate."], ["60D", "60-day average hashrate."]]
  },
  "c-diff": {
    t: "Difficulty",
    w: "How hard it is to mine a block.",
    c: "Bitcoin adjusts difficulty every 2,016 blocks, about two weeks, so that blocks keep arriving roughly every 10 minutes. Shown in trillions.",
    r: "Rising difficulty means more hashpower is competing for blocks. A drop means miners have left the network, often after a price fall or a halving.",
    n: "It follows hashrate with a delay of up to two weeks."
  },
  "c-pu": {
    t: "Puell multiple",
    w: "How miner income compares with its yearly norm.",
    c: "The USD value of coins issued each day ÷ its 365-day average.",
    r: "Under 0.5 miners earn far less than usual, which forces weaker miners to sell or shut down and has marked cycle bottoms. Above 4 miners earn far more than usual, which has marked past tops.",
    n: "Halvings cut issuance in half overnight, so readings after a halving run lower."
  },
  "c-hp": {
    t: "Hashprice",
    w: "How much a miner earns for each unit of computing power each day.",
    c: "Daily miner revenue divided by network hashrate. Source: BGeometrics.",
    r: "A falling hashprice squeezes miner profits, and the least efficient miners shut down. A rising hashprice means mining is getting more profitable.",
    n: "Hashprice tends to fall over time as hashrate grows and halvings cut rewards."
  },
  "c-rev": {
    t: "Miner revenue",
    w: "Total USD that miners earn per day.",
    c: "Block subsidy plus transaction fees, valued in USD, 30-day average.",
    r: "Rising revenue supports more hashrate and network security. Sudden drops follow price falls or halvings.",
    n: "The subsidy halves about every four years, so fees matter more over time."
  },
  "c-fee": {
    t: "Fees as share of miner revenue",
    w: "How much of miners' income comes from fees rather than newly minted coins.",
    c: "Daily fees ÷ total miner revenue, as a percentage, 30-day average.",
    r: "It rises when demand for block space surges, such as bull-market rushes or new on-chain trends. A low share means block space is cheap.",
    n: "This matters for Bitcoin's long-term security budget as the subsidy shrinks."
  },
  "c-aa": {
    t: "Active addresses",
    w: "How many addresses send or receive BTC each day.",
    c: "Unique addresses that appear in a transaction each day, 30-day average.",
    r: "Rising activity points to growing use and interest, often in bull markets. Falling activity points to quieter conditions.",
    n: "Addresses are not people: one person can use many addresses and exchanges batch many users into one."
  },
  "c-tx": {
    t: "Transactions per day",
    w: "How many transactions are confirmed on the blockchain each day.",
    c: "Count of confirmed transactions per day, 30-day average.",
    r: "Higher counts mean more on-chain demand for block space.",
    n: "Batching and layer-two networks such as Lightning mean one transaction can carry many payments, so this understates real use."
  },
  "c-nvt": {
    t: "NVT signal",
    w: "Network Value to Transactions: whether Bitcoin's market value is high or low compared with the value moving on chain.",
    c: "Market cap ÷ the 90-day average of daily on-chain transfer volume in USD. Source: BGeometrics.",
    r: "A high reading means price is running ahead of on-chain use, which can signal overvaluation. A low reading means the network is moving a lot of value for its price.",
    n: "A lot of trading now happens off chain on exchanges and in ETFs, which weakens this signal."
  },
  "c-fees": {
    t: "Total fees per day",
    w: "How much users pay in total to get transactions confirmed.",
    c: "Sum of all transaction fees per day in USD, 7-day average.",
    r: "Spikes mean the network is congested and users are competing for space, often during sharp price moves or hype.",
    n: "Fees can spike from one-off activity unrelated to price."
  },
  "c-oi": {
    t: "Futures open interest",
    w: "How much money is tied up in open Bitcoin futures positions.",
    c: "Total USD value of all open futures contracts across tracked exchanges.",
    r: "Rising open interest with rising price means leverage is building. Very high open interest raises the risk of a sharp move that wipes out leveraged traders. A sudden drop means positions were closed or liquidated.",
    n: "It shows how much leverage there is, not which side it is on."
  },
  "c-fr": {
    t: "Funding rate",
    w: "Whether traders in perpetual futures are mostly betting on price going up or down.",
    c: "Perpetual futures pay a funding fee every few hours between longs and shorts to keep their price near spot. This is the 7-day average rate.",
    r: "Positive means longs pay shorts, so the crowd is bullish; very high positive funding often comes before a pullback. Negative means shorts pay longs, so the crowd is bearish, which has often happened near bottoms.",
    n: "It is a crowd sentiment gauge and works best at extremes."
  },
  "c-liq": {
    t: "Liquidations per day",
    w: "How many leveraged futures positions were forcibly closed each day.",
    c: "The value of positions closed by exchanges because traders ran out of margin, split into longs and shorts.",
    r: "A big spike in long liquidations means a leverage flush, which often marks a short-term low. A big spike in short liquidations means a short squeeze, which often marks a short-term high.",
    n: "Not every exchange reports liquidations in full, so the totals are partial."
  },
  "c-fg": {
    t: "Fear & Greed index",
    w: "A 0 to 100 score of market mood.",
    c: "Published by alternative.me. It blends price volatility, momentum and volume, social media activity, Bitcoin dominance and search trends.",
    r: "Under 25 is extreme fear, which has often been a good time to buy. Above 75 is extreme greed, which often comes before pullbacks. It works best as a contrarian signal at the extremes.",
    n: "It reflects short-term mood and can stay extreme for weeks.",
    l: [["Fear & Greed", "Daily score."], ["30d avg", "30-day average of the score."]]
  }
};
// UTXO charts that match a main chart reuse its text, noting they're computed by this site.
for (const [u, c] of [["u-cb", "c-cb"], ["u-mvrv", "c-mvrv"], ["u-z", "c-z"], ["u-nupl", "c-nupl"], ["u-sopr", "c-sopr"], ["u-cdd", "c-cdd"]]) {
  const b = INFO[c];
  INFO[u] = Object.assign({}, b, { n: b.n + " This version is computed by this site directly from the UTXO set." });
}
INFO["u-sopr"].l = [["SOPR", "All coins spent."], ["Adjusted", "Leaves out coins created and spent on the same day, which are mostly noise."], ["STH", "Coins spent within 155 days of their last move."]];
INFO["u-nupl"].l = null;
INFO["u-cb"].l = INFO["c-cb"].l.slice(0, 4);
INFO["u-mvrv"].l = [["MVRV", "All coins."], ["STH", "Recent buyers."], ["LTH", "Long-term holders."]];
INFO["sopr"] = INFO["c-sopr"]; INFO["mvrv"] = INFO["c-mvrv"]; INFO["z"] = INFO["c-z"]; INFO["nupl"] = INFO["c-nupl"]; INFO["profit"] = INFO["c-prof"]; INFO["mayer"] = INFO["c-may"]; INFO["puell"] = INFO["c-pu"]; INFO["fg"] = INFO["c-fg"];
INFO["c-cs"] = INFO["cs"];
