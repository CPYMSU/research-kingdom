# MK Academic Figure · 經濟學五大期刊圖形案例庫

25 個案例，取材自八篇論文的比較方式。圖形使用自行編寫的 Python 程式和合成數據。每個圖號指向所連版本，個別作者稿和期刊版的編號可能有別。圖中的數值、區間、地區與路徑僅供演示。不得據此引用原文結論。

[按研究問題搜尋](index.json) · [原文索引](sources.json) · [共用繪圖程式](engine.py) · [資料格式和盲測交接](USAGE.md)

從本目錄執行。Python 3.10 以上，依賴見 [requirements.txt](requirements.txt)。使用新的輸出路徑。

```sh
python -m pip install -r requirements.txt
python engine.py --search DID
python engine.py event_study --out ./demo
python engine.py all --out ./all_figures
```

每個案例提供獨立的 draw 函數和可替換的 JSON。共用程式處理資料檢查、排版及 PNG、SVG、PDF 輸出。下方展示由相同代碼直接渲染的 PNG。每個案例的審查提示用於決定能否把比較移植到另一篇論文。

1. [American Economic Review](#american-economic-review)
2. [Quarterly Journal of Economics](#quarterly-journal-of-economics)
3. [Econometrica](#econometrica)
4. [Journal of Political Economy](#journal-of-political-economy)
5. [Review of Economic Studies](#review-of-economic-studies)

## American Economic Review

- [Autor, Dorn & Hanson (2013) · The China Syndrome: Local Labor Market Effects of Import Competition in the United States](https://gordonhanson.scholars.harvard.edu/sites/g/files/omnuum6571/files/gordonhanson/files/china_syndrome_paper.pdf)

- [Chetty, Friedman & Saez (2013) · Using Differences in Knowledge Across Neighborhoods to Uncover the Impacts of the EITC on Earnings](https://eml.berkeley.edu/~saez/chetty-friedman-saezAER13EITC.pdf)

- [Lane et al. (2023) · Law and Norms: Empirical Evidence](https://research.nottingham.edu.cn/files/798234083/Lane_et_al_2023_AER_republication_version.pdf)

### 異量綱同步趨勢 · `aligned`

[原文 Fig. 1](https://gordonhanson.scholars.harvard.edu/sites/g/files/omnuum6571/files/gordonhanson/files/china_syndrome_paper.pdf) · [繪圖代碼](plots/aligned.py) · [輸入範例](data/aligned.json) · [原尺寸 PNG](previews/aligned.png)

![Import exposure and employment · synthetic illustration](previews/aligned.png)

原圖雙軸改為並列時間軸。同步變動須另行排除共同趨勢。

`python engine.py aligned --out ./output/aligned`

### 工具變量 IV 殘差圖 · `iv_pair`

[原文 Fig. 2 A–B](https://gordonhanson.scholars.harvard.edu/sites/g/files/omnuum6571/files/gordonhanson/files/china_syndrome_paper.pdf) · [繪圖代碼](plots/iv_pair.py) · [輸入範例](data/iv_pair.json) · [原尺寸 PNG](previews/iv_pair.png)

![First stage and reduced form · synthetic illustration](previews/iv_pair.png)

兩面板須用同樣控制變量與權重。第一階段強度、排除限制另驗。

`python engine.py iv_pair --out ./output/iv_pair`

### 折點聚集 Bunching · `bunching`

[原文 Fig. 1](https://eml.berkeley.edu/~saez/chetty-friedman-saezAER13EITC.pdf) · [繪圖代碼](plots/bunching.py) · [輸入範例](data/bunching.json) · [原尺寸 PNG](previews/bunching.png)

![Density near a tax kink · synthetic illustration](previews/bunching.png)

檢查組距與取整。聚集超額需要獨立的反事實分布。

`python engine.py bunching --out ./output/bunching`

### 前後分布比較 · `distribution`

[原文 Fig. 6](https://eml.berkeley.edu/~saez/chetty-friedman-saezAER13EITC.pdf) · [繪圖代碼](plots/distribution.py) · [輸入範例](data/distribution.json) · [原尺寸 PNG](previews/distribution.png)

![Earnings before and after a first birth · synthetic illustration](previews/distribution.png)

固定組界、樣本與權重。總體分布不能辨識個人流動。

`python engine.py distribution --out ./output/distribution`

### 真實與安慰劑門檻 · `placebo`

[原文 Fig. 2](https://research.nottingham.edu.cn/files/798234083/Lane_et_al_2023_AER_republication_version.pdf) · [繪圖代碼](plots/placebo.py) · [輸入範例](data/placebo.json) · [原尺寸 PNG](previews/placebo.png)

![Legal and placebo cutoffs · synthetic illustration](previews/placebo.png)

借用真實與虛擬門檻對照。未檢驗操縱前不可作因果解讀。

`python engine.py placebo --out ./output/placebo`

## Quarterly Journal of Economics

- [Chetty, Hendren, Kline & Saez (2014) · Where Is the Land of Opportunity? The Geography of Intergenerational Mobility in the United States](https://opportunityinsights.org/wp-content/uploads/2018/03/mobility_geo.pdf)

### 百分位分箱散點 Binscatter · `rank`

[原文 Fig. II](https://opportunityinsights.org/wp-content/uploads/2018/03/mobility_geo.pdf) · [繪圖代碼](plots/rank.py) · [輸入範例](data/rank.json) · [原尺寸 PNG](previews/rank.png)

![Parent and child income ranks · synthetic illustration](previews/rank.png)

事先鎖定排名母體與分箱方式。分箱均值隱藏箱內變異。

`python engine.py rank --out ./output/rank`

### 測量年齡敏感度 · `sensitivity`

[原文 Fig. III A](https://opportunityinsights.org/wp-content/uploads/2018/03/mobility_geo.pdf) · [繪圖代碼](plots/sensitivity.py) · [輸入範例](data/sensitivity.json) · [原尺寸 PNG](previews/sensitivity.png)

![Sensitivity to age at measurement · synthetic illustration](previews/sensitivity.png)

年齡改變時檢查可用世代是否也改變。

`python engine.py sensitivity --out ./output/sensitivity`

### 區域異質性梯度 · `gradients`

[原文 Fig. V](https://opportunityinsights.org/wp-content/uploads/2018/03/mobility_geo.pdf) · [繪圖代碼](plots/gradients.py) · [輸入範例](data/gradients.json) · [原尺寸 PNG](previews/gradients.png)

![Income gradients across regions · synthetic illustration](previews/gradients.png)

統一排名基準。交叉點並非已識別的結構臨界值。

`python engine.py gradients --out ./output/gradients`

### 區域分級設色圖 · `mobility_map`

[原文 Fig. VI](https://opportunityinsights.org/wp-content/uploads/2018/03/mobility_geo.pdf) · [繪圖代碼](plots/mobility_map.py) · [輸入範例](data/mobility_map.json) · [原尺寸 PNG](previews/mobility_map.png)

![Local mobility by region · synthetic illustration](previews/mobility_map.png)

原文地理區改為虛構等面積格網。不得將格網當成真實行政邊界。

`python engine.py mobility_map --out ./output/mobility_map`

### 相關係數森林圖 Forest · `forest`

[原文 Fig. VIII](https://opportunityinsights.org/wp-content/uploads/2018/03/mobility_geo.pdf) · [繪圖代碼](plots/forest.py) · [輸入範例](data/forest.json) · [原尺寸 PNG](previews/forest.png)

![Correlates of upward mobility · synthetic illustration](previews/forest.png)

改用有符號相關值與區間。逐項區間不代表聯合顯著。

`python engine.py forest --out ./output/forest`

## Econometrica

- [Dell (2010) · The Persistent Effects of Peru’s Mining Mita](https://scholar.harvard.edu/sites/scholar.harvard.edu/files/dell/files/ecta8121_0.pdf)

- [Carneiro, Heckman & Vytlacil (2010) · Evaluating Marginal Policy Changes and the Average Effect of Treatment for Individuals at the Margin](https://www.ucl.ac.uk/~uctppca/chv_econometrica.pdf)

### 地理處理邊界 · `boundary`

[原文 Fig. 1](https://scholar.harvard.edu/sites/scholar.harvard.edu/files/dell/files/ecta8121_0.pdf) · [繪圖代碼](plots/boundary.py) · [輸入範例](data/boundary.json) · [原尺寸 PNG](previews/boundary.png)

![Assignment on either side of a boundary · synthetic illustration](previews/boundary.png)

改用二元格網。邊界附近仍需驗證樣本平衡與跨界效應。

`python engine.py boundary --out ./output/boundary`

### 地理斷點觀察值 · `spatial_points`

[原文 Fig. 2](https://scholar.harvard.edu/sites/scholar.harvard.edu/files/dell/files/ecta8121_0.pdf) · [繪圖代碼](plots/spatial_points.py) · [輸入範例](data/spatial_points.json) · [原尺寸 PNG](previews/spatial_points.png)

![Observed outcomes along a boundary · synthetic illustration](previews/spatial_points.png)

點位代表區域中心。距離、聚類、人口權重須另行處理。

`python engine.py spatial_points --out ./output/spatial_points`

### 空間預測曲面 · `surface`

[原文 Fig. 3](https://scholar.harvard.edu/sites/scholar.harvard.edu/files/dell/files/ecta8121_0.pdf) · [繪圖代碼](plots/surface.py) · [輸入範例](data/surface.json) · [原尺寸 PNG](previews/surface.png)

![Predicted outcomes by location · synthetic illustration](previews/surface.png)

以俯視圖顯示預測曲面。標記外推區域，區分預測和觀察。

`python engine.py surface --out ./output/surface`

### 空間模型規格對照 · `spatial_specs`

[原文 Fig. 3](https://scholar.harvard.edu/sites/scholar.harvard.edu/files/dell/files/ecta8121_0.pdf) · [繪圖代碼](plots/spatial_specs.py) · [輸入範例](data/spatial_specs.json) · [原尺寸 PNG](previews/spatial_specs.png)

![How spatial specifications change fitted values · synthetic illustration](previews/spatial_specs.png)

比較同一格網、色階與估計樣本。曲面差異不等於因果效應。

`python engine.py spatial_specs --out ./output/spatial_specs`

### 政策邊際權重 MPRTE · `policy_weights`

[原文 Fig. 1](https://www.ucl.ac.uk/~uctppca/chv_econometrica.pdf) · [繪圖代碼](plots/policy_weights.py) · [輸入範例](data/policy_weights.json) · [原尺寸 PNG](previews/policy_weights.png)

![Policy weights across resistance ranks · synthetic illustration](previews/policy_weights.png)

用簡化密度比較邊際人群。權重函數與邊際處理效果須分開。

`python engine.py policy_weights --out ./output/policy_weights`

## Journal of Political Economy

- [Kaplan, Mitman & Violante (2020) · The Housing Boom and Bust: Model Meets Evidence](https://violante.scholar.princeton.edu/sites/g/files/toruqf5621/files/documents/kaplan-et-al-2020-the-housing-boom-and-bust-model-meets-evidence.pdf)

### 生命週期剖面 · `life_cycle`

[原文 Fig. 2 A](https://violante.scholar.princeton.edu/sites/g/files/toruqf5621/files/documents/kaplan-et-al-2020-the-housing-boom-and-bust-model-meets-evidence.pdf) · [繪圖代碼](plots/life_cycle.py) · [輸入範例](data/life_cycle.json) · [原尺寸 PNG](previews/life_cycle.png)

![Income and spending across the life cycle · synthetic illustration](previews/life_cycle.png)

跨年齡剖面須區分世代、時期與年齡。

`python engine.py life_cycle --out ./output/life_cycle`

### 模型擬合與觀察值 · `model_fit`

[原文 Fig. 2 C](https://violante.scholar.princeton.edu/sites/g/files/toruqf5621/files/documents/kaplan-et-al-2020-the-housing-boom-and-bust-model-meets-evidence.pdf) · [繪圖代碼](plots/model_fit.py) · [輸入範例](data/model_fit.json) · [原尺寸 PNG](previews/model_fit.png)

![Homeownership in the model and the data · synthetic illustration](previews/model_fit.png)

分辨校準目標和樣本外驗證。接近校準矩未必驗證模型。

`python engine.py model_fit --out ./output/model_fit`

### 反事實路徑 · `counterfactual`

[原文 Fig. 6 A](https://violante.scholar.princeton.edu/sites/g/files/toruqf5621/files/documents/kaplan-et-al-2020-the-housing-boom-and-bust-model-meets-evidence.pdf) · [繪圖代碼](plots/counterfactual.py) · [輸入範例](data/counterfactual.json) · [原尺寸 PNG](previews/counterfactual.png)

![Consumption under alternative model inputs · synthetic illustration](previews/counterfactual.png)

逐項開啟模型輸入。若有交互作用，禁止將單項路徑相加作貢獻率。

`python engine.py counterfactual --out ./output/counterfactual`

### 非線性定價曲線 · `pricing`

[原文 Fig. 8](https://violante.scholar.princeton.edu/sites/g/files/toruqf5621/files/documents/kaplan-et-al-2020-the-housing-boom-and-bust-model-meets-evidence.pdf) · [繪圖代碼](plots/pricing.py) · [輸入範例](data/pricing.json) · [原尺寸 PNG](previews/pricing.png)

![Mortgage pricing under two credit regimes · synthetic illustration](previews/pricing.png)

須固定借款條件及期限。報價表與成交利率分布分開。

`python engine.py pricing --out ./output/pricing`

### 競爭機制判別 · `mechanisms`

[原文 Fig. 9](https://violante.scholar.princeton.edu/sites/g/files/toruqf5621/files/documents/kaplan-et-al-2020-the-housing-boom-and-bust-model-meets-evidence.pdf) · [繪圖代碼](plots/mechanisms.py) · [輸入範例](data/mechanisms.json) · [原尺寸 PNG](previews/mechanisms.png)

![Two mechanisms with similar price paths · synthetic illustration](previews/mechanisms.png)

用第二個結果區分機制。先列出可否定每種解釋的觀測。

`python engine.py mechanisms --out ./output/mechanisms`

## Review of Economic Studies

- [Borusyak, Jaravel & Spiess (2024) · Revisiting Event-Study Designs: Robust and Efficient Estimation](https://www.restud.com/wp-content/uploads/2024/01/main.pdf)

### 動態模型識別 · `identification`

[原文 Fig. 1](https://www.restud.com/wp-content/uploads/2024/01/main.pdf) · [繪圖代碼](plots/identification.py) · [輸入範例](data/identification.json) · [原尺寸 PNG](previews/identification.png)

![Staggered timing and alternative decompositions · synthetic illustration](previews/identification.png)

原例延伸。共同線性漂移可由單位與時間項吸收，路徑需額外限制。

`python engine.py identification --out ./output/identification`

### 事件研究 DID 與前趨勢 · `event_study`

[原文 Fig. 2](https://www.restud.com/wp-content/uploads/2024/01/main.pdf) · [繪圖代碼](plots/event_study.py) · [輸入範例](data/event_study.json) · [原尺寸 PNG](previews/event_study.png)

![Dynamic estimates around treatment · synthetic illustration](previews/event_study.png)

須記錄基準期、處理世代、有效樣本與同時區間。前期不顯著不等於平行趨勢。

`python engine.py event_study --out ./output/event_study`

### 累積估計權重 · `cumulative`

[原文 Fig. 3](https://www.restud.com/wp-content/uploads/2024/01/main.pdf) · [繪圖代碼](plots/cumulative.py) · [輸入範例](data/cumulative.json) · [原尺寸 PNG](previews/cumulative.png)

![Cumulative weight by response horizon · synthetic illustration](previews/cumulative.png)

累積權重可能超過一。用相鄰差值檢查負權重。

`python engine.py cumulative --out ./output/cumulative`

### 估計方法與長期窗口 · `horizons`

[原文 Fig. 4](https://www.restud.com/wp-content/uploads/2024/01/main.pdf) · [繪圖代碼](plots/horizons.py) · [輸入範例](data/horizons.json) · [原尺寸 PNG](previews/horizons.png)

![Estimator comparisons across horizons · synthetic illustration](previews/horizons.png)

比較相同估計對象與時間窗。方法差異須另計聯合不確定性。

`python engine.py horizons --out ./output/horizons`

### 相對區間長度與效率 · `precision`

[原文 Fig. 6 B](https://www.restud.com/wp-content/uploads/2024/01/main.pdf) · [繪圖代碼](plots/precision.py) · [輸入範例](data/precision.json) · [原尺寸 PNG](previews/precision.png)

![Relative interval lengths by horizon · synthetic illustration](previews/precision.png)

先核對覆蓋率與估計對象。區間短並不保證覆蓋正確。

`python engine.py precision --out ./output/precision`
