# Worked example: four patterns in a harbour table

The data are invented. This command writes them: 60 harbours, two kinds of catch and the years 2015 to 2024.

```
python scripts/first_look.py example harbours.csv
```

`price` is the recorded price, and `report` says whose reports it uses. `seller_price` comes from the seller's report alone. `catch_change` and `price_change` are log changes from the year before. The year 2024 is reserved.

A first look suggested four findings, and each one came with a ready story.

| ID | What the table seemed to show | The story |
|---|---|---|
| C1 | Northern prices fell by about a quarter against southern prices in 2021. | A new ferry brought competitors to the north. |
| C2 | Small cod harbours raised their catch by 28% after the subsidy of 2020. | The subsidy worked. |
| C3 | A larger catch hardly lowers the price. Weighted by tonnes, the slope of price on catch is −0.036, so a catch 10% larger goes with a price 0.4% lower. | Buyers pay a fixed price. |
| C4 | A larger cod catch lowers the price much less in harbours with a cold store. | A store lets sellers wait. |

## C1 is a change of source

```
python scripts/first_look.py structure harbours.csv --time year --key harbour,kind --hold-out 2024
python scripts/first_look.py ordinary harbours.csv --unit harbour,kind --time year --value price \
  --from 2020 --event 2021 --group region --hold-out 2024
```

The structure check gives one warning. Until 2020 the northern price combined the reports of buyers and sellers. From 2021 it uses sellers alone.

With the recorded price, the gap between south and north moves by +0.268 in 2021. With `seller_price` in every year it moves by +0.044. Ordinary years run from −0.044 to +0.036, so little is left to explain. C1 is dropped.

The comparison with ordinary years did not catch this problem. No other year showed such a change, which made the pattern look stronger. The five questions find different problems, so ask all of them.

## C2 is a return to normal

```
python scripts/first_look.py ordinary harbours.csv --unit harbour --time year --value tonnes \
  --from 2019 --event 2020 --max-base 300 --where kind=cod --hold-out 2024
```

The pattern used harbours that caught less than 300 tonnes in 2019. Some were always small. Others had a bad year in 2019 and then returned to normal. The same rule gives growth in every other pair of years, from +0.173 to +0.297, and the subsidy year gives +0.244. Harbours chosen by their average catch in both years show −0.053. C2 is dropped.

## C3 describes one harbour

```
python scripts/first_look.py weights harbours.csv --y price_change --x catch_change --weight tonnes \
  --unit harbour --time year --hold-out 2024
```

Harbour H07 carries 40% of the weighted slope, and its price behaves differently. Without H07 the slope is −0.414. Without weights it is −0.441. The weighted result describes the average tonne and the unweighted result describes the typical harbour. For the typical harbour the price falls with the catch, which every fish buyer knows. C3 is dropped.

## C4 survives

```
python scripts/first_look.py weights harbours.csv --y price_change --x catch_change --unit harbour \
  --group cold_store --where kind=cod --time year --hold-out 2024
```

The card was written first. It said that a store lets a harbour hold back part of a large cod catch, so the price should fall less than in a harbour without a store. Fresh oysters cannot wait, so a store should make no difference to them.

| | Without a store | With a store | Difference |
|---|---:|---:|---:|
| Cod | −0.495 | −0.153 | +0.343 |
| Oysters | −0.480 | −0.508 | −0.028 |

No harbour carries more than 4% of the cod result. The strongest rival says that harbours with stores are simply better run, so all their prices are steadier. That rival predicts steadier oyster prices too, and the oysters contradict it.

One explanation stays open. Nobody placed the stores at random, and a harbour with regular cod buyers may have been the one to build a store. The kept sentence therefore describes an association: when the cod catch is 10% larger, the price is about 5% lower in harbours without a store and about 1.5% lower in harbours with one.

## What the record and the report say

```
python scripts/explore.py add WORK/lines/prices --id C2 --verdict drop \
  --pattern "Small cod harbours grew by 28% after the subsidy" \
  --reason "The same rule gives growth in every ordinary year"
```

Four patterns were computed and one was kept. The change of source in 2021 matters to everyone who uses `price`, so the report names it as a defect of the data. The recommended next step is a separate plan that fixes the rule for C4 and only then opens 2024.

In this table 2024 repeats the pattern, because the pattern was built in. Real candidates often fail at that point.
