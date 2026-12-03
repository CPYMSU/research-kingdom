# 科研王國 Research Kingdom

[English](README.md) · [試審第一案](#科研議會第一案) · [開始試用](#開始試用) · [加入討論](https://github.com/CPYMSU/research-kingdom/discussions)

**為博士研究、同行評審與稿件修訂設計的開源流程。**

博士論文要讓讀者看懂一個主張如何從證據推出，以及什麼情況會改變結論。科研王國把同樣的要求用在研究過程中。評審綁定明確的稿件版本，每項回饋都指出相關段落、研究結果或前人文獻，說明作者眼下能作什麼判斷，還有哪些問題需要證據。

這套流程用清楚的分工來管理研究。Codex 專家檢查證據，作者決定核心論點，獨立主席統籌論證與修訂。各段編輯可以在共用的術語與證據約定下並行工作。新稿完成後，研究團隊可以回到原來的評審紀錄，查清哪些問題已解決、哪些仍影響結論。

**學術寫作標準**逐項說明 22 個欄位的用途、寫法和查核方式。**研究身份檔案**為每篇研究保存各欄位的有效版本、證據和作者決定。論文正文、Autoreferat 和簡報都可以引用這些記錄，並標出各自的表達位置。實質研究內容變更時，可追查需要重審的欄位與位置。 [學術檔案流程](skills/research-kingdom/references/academic-records.md)

**V2.6 共用流程**先定範圍與證據，鎖定適用的研究檔案，再分派專家並核對交接。經濟、工程、數學和詮釋研究沿用同一順序，各學科以相符的證據建立主張。數值評審同時標明流程和量表版本。 [工作順序](skills/research-kingdom/SKILL.md#order-of-work) · [學科指南](skills/research-kingdom/references/discipline-profiles.md)

## 三院科研組織

**學術評估院**核對證據能建立什麼。**學術品味院**研究同一環境下的人為何有不同預期和選擇，以及他們的決策如何改變彼此的條件。**科研成果院**判斷已建立的發現為既有知識增加了什麼。

指定「三院綜合評估」時，三院以同一稿件與作者確認的核心論點各自形成唯讀報告，封存後才聯席交流。交付三份定論、三項獨立分數與有證據依據的分歧。稿件改寫由作者另行授權。名冊記錄 29 個虛擬 AI 角色，包含兩個經濟學專項 Plugin 身份。 [三院章程](skills/research-kingdom/references/three-institutes.md) · [人事名冊](skills/research-kingdom/references/personnel-registry.json)

由 Peiyuan Cai 發起與維護。 [作者與研究方向](README.md#author-and-research) · [評審與修訂流程](skills/research-kingdom/SKILL.md)

[![Research Kingdom 科研王國。這篇論文還能主張什麼？](examples/council-challenge.png)](#科研議會第一案)

## 科研議會第一案

輪到你審稿了。一份虛構的雨水花園研究做了四組配對試驗，記錄到的總溢流量少了 14 公升。你發現前人用過同一套導流規則，作者也沒附流量計校準紀錄。哪個結論現在可以保留？

- **A.** 我們發明了這套導流規則。
- **B.** 在這套小型試驗裝置上，採用導流規則時記錄到的溢流量較少。
- **C.** 這套導流規則能減少實際暴雨時的溢流量。

<details>
<summary>揭曉議會判斷</summary>

**B。** 表中採用導流規則時記錄到 34 公升，固定分流時為 48 公升。前人的報告採用了相同規則與比較方式。實地效果仍待驗證，測量查核也要等補齊校準紀錄與不確定性估計才能繼續。

[看原始證據與完整評審](examples/README.md) · [看這篇論文的席位決定](examples/governance-record.md#advisory-suggestion)

</details>

你的學科裡，哪個常見論點最值得挑戰？帶一個可公開或虛構的例子來，告訴我們什麼證據能讓你改變判斷。 [加入討論](https://github.com/CPYMSU/research-kingdom/discussions)

## 怎麼評審

單篇論文、博士論文與跨研究綜合都以七句式建立核心論點。從經濟學思想與現實反差切入，經方法、證據與主體行為推向更深的理論認識，最後交代讀者能改變什麼經濟判斷。逐句審查思想、表達、證據及前後推理。原創性與既有權重依評分規則處理。 [七句式核心論點](skills/research-kingdom/references/core-proposition-record.md#seven-sentence-core-proposition)

語言與論證評審以段落或完整論證單元為範圍，找出會影響讀者理解的指代、證據或推理問題。歷史評審依照原先鎖定的規則重現。 [語言與論證規則](skills/research-kingdom/references/language.md) · [表述有效性](skills/research-kingdom/references/statement-validity.md)

在支援段落覆核的 Bonfire 專案中，Codex 或 Claude Code 先記錄自己的判斷，再與 BonfireAi 逐段對照。每段留下採用、修後採用或保留原文的理由。主席可直接檢查影響推論的分歧。 [段落交叉覆核](skills/research-kingdom/references/paragraph-comparison.md)

V2.5 正式版把評估與創作分開。評估員唯讀核查、評分並交付證據和診斷。L 分數、Q／W、逐句檢查與讀者測試按需要使用。科學真實性與原學術評分規則繼續適用。 [評估權限](AGENTS.md) · [診斷記錄](skills/research-kingdom/references/records.md#current-language-diagnostics)

V2.6 品味委員會由七位專家提供合議成果，再由獨立主席作全文學術定論。主席判斷讀者獲得甚麼新認知、研究的推理與證據是否講透，以及哪些表達值得保留或補強。作者對接 Agent 負責核對指導文件與處理情形。取得改稿授權後，可將主席統合的表達另存新版本。 [委員會流程](skills/research-kingdom/references/creative-committee.md) · [主席 AGENTS.md](skills/research-kingdom/references/chair/AGENTS.md)

授權改稿前，主席先建立有版本的評審修訂意見。每項記錄原稿位置、證據、處理決定與驗證方式。撰稿 Agent 依分派的項目改稿，並回填新稿位置和核對結果。 [評審修訂意見流程](skills/research-kingdom/references/revision-opinions.md)

作者、學術品味委員會或評審機構都可以按需要發起成果質量覆核。六個角色分工核對相關研究、文獻、概念與思想整合。總審查官先獨立閱讀交付成果，再提交一份可追溯到證據位置的定性報告。適用於已形成的核心論點、章節、論文或跨研究綜合。 [成果質量覆核流程](skills/research-kingdom/references/result-quality-review.md)

同一項研究使用一個 ID，投稿、審查、錄用、提前在線和正式見刊各自記錄。已確認投稿的作品列為正式官員，其餘列為代理。研究方向相符且綜合分達標的作品，可先列為關鍵席位的候選，並標明尚未通過的創新門檻。完全達標的提名優先，具名正式任命仍須相符的證據與擁有者核准。研究團隊可以自訂職務或沿用議會與各府的比喻。[治理規則](skills/research-kingdom/references/governance.md)

採用郡關編制時，郡守與關隘守由中央直接管轄。十級郡守與九卿同級。五級關隘守落在同一品級序列，席次略低於九卿與十級郡守。

## 開始試用

| 科研任務 | 提供的材料 | 評審結果 |
| --- | --- | --- |
| 同行評審、評估學位論文答辯準備度 | 論文、圖表，以及相關摘要或簡報 | 完整核心論點、證據位置、評分和待查事項 |
| 三院綜合評估 | 同一版稿件、作者確認的核心論點及適用證據 | 三份唯讀定論、三項獨立分數及分歧紀錄 |
| 評審學術語言與表述有效性 | 特定版本的論文及其核心論點 | 有位置的問題診斷、理解影響，以及按需要提供的語言評分或讀者檢查 |
| 核對原創性、比較修訂稿 | 核心論點和最接近的文獻，或兩個明確版本 | 既有成果與新增貢獻的對照，或用同一套標準比較修訂前後 |
| 核對投稿與發表狀態 | 作品編號與各版本的投稿或出版憑證 | 去重後的作品數、已核實狀態和待確認事項 |

```sh
npx skills add CPYMSU/research-kingdom --skill research-kingdom --agent codex
```

安裝 Skill 即包含專家 Agent 的角色指引。直接要求評估論文、學位論文、段落或作品組合，Skill 會按範圍分派 Agent，保留其實際答覆及來源位置。每位正式盲讀者另開全新工作階段。下載完整倉庫也可試用範例。[任務對照與記錄](skills/research-kingdom/references/agent-reviews.md)

### 學科自適應評估

同一份評審可分別報告通用科研質量、學科貢獻與機構或期刊準備度。`research_discipline` 先研究官方分類、專業規範及代表性成果，再提出 0–5 分的學科標準。科研議會核對外部基準案例，由使用者批准並凍結確切版本。 [校準流程](skills/research-kingdom/references/discipline-calibration.md) · [世界經濟學 5.2.5 草案](skills/research-kingdom/references/profiles/world-economy-5.2.5.md)

```sh
git clone https://github.com/CPYMSU/research-kingdom.git
cd research-kingdom
npx skills add . --skill research-kingdom --agent codex
```

在 Codex 開啟這個資料夾並開始新對話。可以直接輸入這段提示。

> 使用 $research-kingdom 審閱 examples/rain-garden-study.md。請原創性與證據 Agents 各自檢查最接近的既有研究和結果表，列出分數、引用位置與待核驗事項。

在既有研究工作區安裝 Skill 後，可直接向獨立啟動的 Agent 提供套件內的角色指引，也可在 `.codex/agents/` 登記具名角色。倉庫範例是合成資料。自己的未公開論文與評審紀錄可以保存在私人工作區。 [評審標準](skills/research-kingdom/references/rubric.md) · [學科指南](skills/research-kingdom/references/discipline-profiles.md)

將 L 和 Q 共用的評審範本複製到私人工作區並填入稿件紀錄後，可用下列指令計算分數及查核缺項。 [範本](skills/research-kingdom/assets/language-review) · [記錄格式](skills/research-kingdom/references/records.md)

```sh
python skills/research-kingdom/scripts/audit.py language /path/to/language-review
```

## Bonfire BIU API

在終端機建立自己的科研王國，並直接開啟 Bonfirework 專頁。

```sh
python skills/research-kingdom/scripts/biu_quickstart.py "我的科研王國" --open
```

已有 BIU 帳號可在終端機登入。新用戶加上 `--register` 即可在同一流程註冊。加上 `--rubric path/to/rubric.json` 可帶入自訂評估體系。專頁會檢查 BIU 登入狀態。 [快速通道與 API 規格](api/README.md)

## 一起改進

歡迎提出你的學科怎樣判定可靠的證據，也歡迎提交一份可公開的示例、學科評審標準或翻譯。若共同標準會漏掉本領域的重要貢獻，請附一個具體案例。 [參與貢獻](CONTRIBUTING.md)
