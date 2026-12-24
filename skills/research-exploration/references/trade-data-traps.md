# Trade statistics: known defects

BACI is CEPII's database of trade between pairs of countries. It reconciles what exporters and importers report to UN Comtrade. HS is the Harmonized System, the international classification of goods, revised every few years.

Each point below was checked in the release or on the date given. Check a later release before relying on it.

## CEPII BACI, release V202601

| What to expect | What to do |
|---|---|
| Three ISO3 codes have two numeric codes each: Belgium (56 and 58), Germany (276 and 280) and Sudan (729 and 736). A lookup table that keeps one of them can lose every current flow. | Select all numeric codes that carry the ISO3 code. Compare one total with a known figure. |
| From 2022 flows into Russia and Belarus rest on the exporter's report alone. Earlier years reconcile both sides. | Do not compare values, quantities or unit values across 2021 and 2022. Rebuild the series from exporters' own reports in every year. |
| Some origins vanish from Russia's imports in 2024, including the United Arab Emirates and Viet Nam. | Compute shares over origins that are present in every year. |
| Water under HS 220190 made up 56% of China's export tonnage in 2023 and 0.02% of its export value. Nearly all of it is piped to Hong Kong and Macao. | Remove it before using tonnes or value per kilogram. Look for other goods worth almost nothing per kilogram. |
| Electricity under HS 271600 has values and no quantities. | Take volumes from energy statistics. |
| Values are in thousands of US dollars and quantities in metric tons. UN Comtrade reports dollars. | Convert units before joining the two. |

## UN Comtrade

| What to expect | What to do |
|---|---|
| For China in 2015 to 2017, annual queries return extra rows by second partner beside the totals. Adding them counts trade twice. | Request `partner2Code=0`, `motCode=0` and `customsCode=C00`. Confirm that each key has one row. |
| Monthly data can stop while annual data continue. On 22 November 2026 China's monthly data ended in December 2024. | Ask the data availability service before planning a monthly study. It returns no trade values. |
| Separate downloads of one reporter overlap. | Remove repeated records by key before adding anything. |

## Product codes

| What to expect | What to do |
|---|---|
| HS 2022 moved electronic cigarettes from 8543.70 to 8543.40. China's exports under 8543.70 fell by about 40% between December 2021 and January 2022. | Add the two codes, or choose another product. |
| In the UN table from HS 2022 to HS 2012, most codes of chapter 84 are labelled "n:1", because new headings such as 8485 and 8524 also draw on the old codes. A filter for "1:1" removes most of the chapter. | Print coverage by chapter, in codes and in value, before accepting a matching rule. |
| In the same table six codes for electronic waste, such as 8549.21, are linked to 1,018 old codes each. Following every link joins 1,088 old codes from 20 chapters into one group. | Follow a link between two different codes only when both have few links. With a limit of ten, the largest group holds 12 old codes. |

## Calendar and codes

| What to expect | What to do |
|---|---|
| The Chinese New Year falls in January or in February. Changes from a year earlier in those months move together across unrelated goods. | Combine the two months, or repeat the result without them. |
| Namibia's two-letter code is NA, which many programs read as a missing value. The country list in BACI V202601 leaves it blank. | Read code columns as text, switch off automatic missing values and join on the three-letter or numeric code. |
