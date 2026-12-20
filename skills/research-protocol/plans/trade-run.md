# Trade-map 5.0 | 協調者執行手冊

在 skills/research-protocol 執行。所有大寫路徑均為佔位符，使用私人工作區的絕對路徑。先核對 Git 提交與 Python、SymPy 版本。不要將本手冊當成發現端提示。主實驗無 API。維持兩個層次的遮蔽和兩次結果凍結。

## 啟動

```sh
python -m pip install -r requirements-logic.txt
python -B -m unittest discover -s scripts -v
python scripts/project.py init WORK --plan trade-map
python scripts/project.py status WORK
```

已有研究先 status，禁止覆蓋。新工作 ID 建議 TRADE-MAP-01，先查既有登記再選用。按 Research Kingdom 的學術記錄規範初始化同一私人目錄。鎖定前保留歷史接觸記錄。若新版本改變既有設計，在 DECISIONS.md 另記原因與時間。每步更新 STATUS.md、EVIDENCE.md，保存可續接命令。

## 資料管理者

按 PROTOCOL.md 從官方來源取得全球資料。獲取、解壓、欄名轉換及代碼對照依實際發行版另存本地腳本與原始摘要。不可在發現環境放置真實數據。可以封存原始檔和核對結構，候選凍結前不查看保留結果。先用合成資料測試。以下只是資料管理者分片指令，各 OUT 皆為不同且尚不存在的資料夾。

```sh
python scripts/trade_panel.py baci 2010 H0 CODES OUT1 BACI_CSV
python scripts/trade_panel.py X 202301 H6 CODES2 OUT2 CSV1 CSV2
python scripts/trade_panel.py M 202301 H6 CODES2 OUT3 CSV1 CSV2
```

按實際版本和年月替換例值。CODES 是該來源及期間已核准經濟體代碼清單，每行一碼。一次輸入相同版本、單期間、全球申報組的一個或多個互不重疊 CSV。BACI 只接收 H0 年度 t,i,j,k,v,q。Comtrade 以官方常見欄位 period,classificationCode,flowCode,aggrLevel,partner2Code,motCode,customsCode,reporterCode,partnerCode,cmdCode,primaryValue,netWgt 讀取；確認第二伙伴 0、運輸模式 0、海關 C00 與原檔一致。另保留 isReported、isAggregate、isNetWgtEstimated。若發行版不同，先做有記錄的映射，禁止靜默補欄。核對特殊商品與保密碼，事前移出不合資格細目並記金額。腳本不能自行判斷全球覆蓋或下載完整性。

輸出 audit.json 和 edges.sqlite，以前者存在及人工核對通過作為分片完成條件。重複鍵、混期與混版必須回源核查，失敗目錄留作診斷。network 視圖含 i,j,k,v,q,flags,ov,oc,dv,dc。v 為美元、q 為公斤，ov 與 dv 為同品同期間各端的連接總額，oc、dc 計正金額連接條數。i,j,k,t 只用作分組鍵，禁止作連續量。出入端、穩定分類和計量尺度不能混換。缺重量仍計入金額網絡。合計在本分片範圍內計算，全球覆蓋要另核。原始邊另存以備重構。

## 本地訓練與兩重盲測

參閱 [本地訓練](local-training.md) 的 CSV 格式。trade-knowledge 是三組重複的合成配額算例，只作工程驗證。正式工作前分別替換 WORK/knowledge/A 和 B 的四張表。只保留獨立核准、無測試關係和無結論的訓練折，禁止輸入原計畫或已知答案。記錄每個分組被遮蔽的等價式及依賴。模板內 part、total、mass、count 是量的類型，方向由匿名節點的端點保留。不能把任意局部量與無關總量視作同一集合。每一步須檢查對應邊是否屬於該總量、方向、域與口徑。正值域之外的樣本分表處理。計數無法從單一流量反推。範例的角色分類能力有限，未確認輸出只作待審。使用 E1–E6 評測後再做 E7，未完成的對照需另行編程。

DESIGN.json 的 T 代表匿名有向網絡，兩臂固定對稱欄位集合。可在鎖定前設定種子、深度和預算。A/B 的訓練庫不得使用其他組輸出。對每組先用 offline.py build 和 benchmark 加 --knowledge 指向該組目錄，檢查依賴組、正負例、未知率與多種子結果，不能把測試折重新混入正式訓練。匿名模型只讀角色化訓練資料、允許欄位與生成父節點，不獲取保管人檔案。人工評閱也要另給匿名副本。協調程序讀取私人檔案摘要並不構成作業系統權限隔離。由保管人額外控制各方可見資料。

完成 PROTOCOL.md、SOURCES.md、KEY.md、SPLITS.md、ENDPOINTS.md。SOURCES.md 登記資料清單、哈希、審計範圍、實際訓練集及代碼版本。未取得的留出資料可先鎖定來源、取得規則、凍結期限與延期理由，另存下載清單，不得事後改寫已鎖檔案。

```sh
python scripts/project.py lock WORK
python scripts/blind_study.py prepare WORK
python scripts/blind_study.py verify WORK
python scripts/blind_study.py local WORK --arm A
python scripts/blind_study.py local WORK --arm B
```

獨立保存 prepare 摘要。逐臂存檔 blind/A 或 blind/B 的 packet.json、weights.json 和 map.json。先完成兩組再審查。不得憑模板通過就宣稱正式結果。每臂用另一私人目錄重跑相同鎖定設計，核對摘要、排序、恢復路徑與差異。低信心或無新節點時照實報告，不得以預期答案補齊。獨立裁決後填寫 ADJUDICATION.md、SELECTION.md。

## 凍結與評估

```sh
python scripts/blind_study.py candidates WORK
```

以上程序重放兩臂，核對後凍結。保管人獨立保存摘要才開啟 A 的答案及主庫預留段。用本地記錄的 SQL 或腳本從全球明細構建以下評估輸入，保存轉換命令。每個方向、商品、年度一行，依文字鍵 i,j,k 排序，列為 i,j,k,year,flow,other_in,other_out,complete。flow 為雙邊量，other_in 為目的地自其他來源合計，other_out 為起點向其他市場合計，兩者排除該邊。三者必須同單位。分開產生重量與金額面板。按納入年份建立完整時間格，對口徑不一致、缺報和不可比行填 complete=0，直接觀測或有充分依據的零才能填 complete=1。對出現後消失的邊保留年份，切勿只篩當期正邊。不要從金額合計反推重量。

```sh
python scripts/trade_events.py WORK primary PANEL EVENTS --threshold 0.30 --minimum FLOOR
```

FLOOR 使用方案預先設定的最低基期量。此工具只生成首個合格事件和觀測差，按分析窗分表運行。零與缺失分離，未到期限保留空值。對照組、配對、區間、時間切分、外推和經濟解釋另由評估端按鎖定方案完成。驗證結果的單位與門檻，記錄無事件分母。完成 PRIMARY_RESULTS.md 與 TRANSFER.md 後執行第二次凍結。

```sh
python scripts/blind_study.py external WORK
python scripts/trade_events.py WORK external ANNUAL_PANEL CHECK_EVENTS --threshold 0.30 --minimum FLOOR
```

第二次核驗通過才允許打開 Comtrade 留出結果。月度動態另作同月或滾動十二月口徑，不可把月份直接當年度。程序只核對登記與命令順序，無法代替實際權限隔離或來源真實性審計。按 T4 返回證據，不自動發表或寫稿。
