# Research Kingdom 科研架構與設計理由

[English](ARCHITECTURE.md) · [首頁](README.zh-Hant.md) · [Skill 入口](skills/research-kingdom/SKILL.md)

博士研究需要說明證據為何支持結論、有哪些競爭解釋，以及什麼新證據會使人改變判斷。Research Kingdom 把同一要求放進多人與 AI 協作的流程，使作者能追查一項結論從哪份材料提出、由誰核對、為何採用，以及修訂後如何驗證。

評審從數據、證明、文本或個案出發，逐步提煉研究真正建立的知識。寫作從有證據支持且經作者確認的核心論點出發，逐步向讀者展開機制、證據與意義。兩個方向透過版本化研究記錄與授權流程銜接。

**三個並行名額能完成三學院評審嗎？** [中央智能調度中心](skills/research-kingdom/references/orchestration.md)按依賴逐項派工，院長保留原會話，專家釋出名額後立即補位。中斷後先對帳再續作。每項工作記錄原始回覆、證據位置和判斷的變化。47 個現役角色按需要出場，另有 1 個歷史角色。

## 1. 按任務選擇工作路徑

| 任務 | 使用的路徑 | 主要交付 |
| --- | --- | --- |
| 查一項主張、章節、圖表或兩稿差異 | 指定範圍的科研評估 | 可定位的證據診斷與實際核驗深度 |
| 全面評估一項研究 | 三院綜合評估 | 三份獨立定論、三項分數、符合條件的等權平均和科學狀態 |
| 理解或發展論文思想 | 學術品味委員會 | 主席統合七位專家與作者聯絡官後的完整解讀 |
| 修改現有論文 | 經授權的品味委員會修訂 | 版本化評審修改意見、新稿、採納項目查核結果 |
| 指定期刊定向優化 | 期刊投稿策略辦公室 | 期刊畫像、適配度、定向修訂及模擬初審 |
| 深入檢查重要章節、理論成果或綜合論點 | 科研成果質量覆核 | 知識增量、遺漏成果、重要分歧和定性裁決 |
| 比較兩套系統對同一段文字的理解 | 選用 BonfireAi 與終端 Agent 逐段比較 | 每個選定自然段均有採用、修改採用或保留原文的紀錄 |

成果覆核可由作者、委員會或評審機構在現有權限內發起。工作量按任務決定。查一個段落只需讀適用的研究紀錄，整體評分才需要完整三院流程。 [Skill 任務路由](skills/research-kingdom/SKILL.md#choose-the-mode)

## 2. 一項研究如何維持共同的學術來源

每項研究保持同一識別身分，並按版本保存學術欄位。正文、Autoreferat 和簡報可以用各自適合的篇幅表達同一項研究決定。 [22 項學術寫作標準](skills/research-kingdom/references/academic-fields/INDEX.md) · [研究身份檔案](skills/research-kingdom/references/academic-records.md)

| 記錄 | 要回答的問題 | 何時更新 |
| --- | --- | --- |
| 稿件版本及範圍 | 評的是哪一份文件、看到哪些內容？ | 新稿、伴隨文件或不同範圍各有紀錄 |
| 核心論點 | 全部成果共同建立哪一個最重要的思想？ | 證據支持時可提出候選；作者明確確認後，該確切版本才生效 |
| 目的、客體、對象、任務 | 想取得什麼認識？研究什麼現象？研究其哪些關係？需回答哪些問題？ | 學術含義改變時，追查各欄位及稿件位置 |
| 假設與協議 | 哪個命題有待論證？檢驗何時預先設定？ | 保留凍結版本及原有確認性、事後探索性分類 |
| 結果、創新、意義、結論 | 建立了什麼？比最接近文獻新增什麼？能改善誰的判斷？各成果合起來說明什麼？ | 依結果、原始文獻和文稿位置核對變化 |
| 作者指導文件 | 作者要求什麼？哪些是必須執行、偏好或背景？ | 新的實質要求由聯絡官與委員會和作者討論，經確認確切版本後用於寫作 |
| 評審修改意見 | 主席採納、調整、延後或不採納哪些意見？如何檢查結果？ | 修訂前另存一版並綁定本次稿件及工作 |

例如，改清楚一條假設的措辭，可交由負責段落的編輯處理。假設所檢驗的內容一旦改變，就要回查協議、結果、科學創新和三份交付文件的位置。版本記錄讓這個影響有路徑可查。 [核心論點規範](skills/research-kingdom/references/core-proposition-record.md) · [作者指導文件](skills/research-kingdom/references/author-brief.md)

## 3. 三院如何從具體證據走到整體分數

| 步驟 | 負責角色 | 讀取與交付 |
| --- | --- | --- |
| 基準 | 兩位建立者和一位挑戰者，在評分之前 | 有現成的學科基準就直接用。沒有的話，由 Agent 從該領域最偉大的作品和最嚴格的證明要求建立[極高的基準](skills/research-kingdom/references/benchmark.md)。沒有完成的基準，分數只能是暫評 |
| 鎖定 | 協調員和作者 | 核對稿件版本、學科基準、研究設計、審查範圍及可用證據。核心論點可記為已確認、候選或尚無 |
| 獨立首讀 | 三位院長 | 各自在新上下文先讀鎖定稿件。協調員延後交付其他意見、核心論點記錄及配套材料，並保存首讀與實際執行身分 |
| 專家解讀 | 各院的適用專家 | 核對公式、數據、來源和反例，寫出一份有位置及證據的獨立判斷。當期整體分數由院長給出 |
| 文獻比較與定論 | 原來三位院長 | 讀取本院專家解讀及鎖定證據，與最接近的原始研究及相關領域高水平原始作品比較。每院給完整定論、整體整數分數或未評定 |
| 封存與交換 | 協調員、驗收程式 | 驗證首讀、報告、版本、執行身分與分數的對應關係，封存後才讓三院互看 |
| 綜合 | 協調員 | 保留三院定論、分數、實際範圍、執行狀態及科學狀態。同一範圍且有依據的三個分數可計等權平均，並標示正式、暫評或診斷 |

- **學術評估院**判斷證據能建立什麼、推理是否成立、實際核到了哪一步。
- **學術品味院**判斷內行的讀者讀完之後，是否更懂得世界怎樣運行，而且這是作者做到的。它追查論文有沒有證明各部分如何互相作用、對更大的整體做了什麼，以及整體如何反過來改變各部分。
- **科研成果院**判斷相對於已有知識真正新增了什麼，哪些結果合讀可以產生更深的理解。

每位院長只回答本院的一個問題，親自重做其中一件工作，再逐條判斷二十個陳述。每一條都要用原文證明才算成立，常見的得 2 分，罕見的最多得 8 分，所以分數可以落在 0 到 100 的任何位置。85 分以上，必須能與[真正改變了人類認識或做法的作品](skills/research-kingdom/references/ruler.md)相比。這樣一來，三個院不會把同一個總印象寫三遍，核心數字有錯時科學分數會減半。 [三院評分標準](skills/research-kingdom/references/institute-scores.md)

學術品味院有一行陳述是門檻，不只是加分。論文的分析要證明各部分對更大的整體做了什麼、整體又怎樣反過來影響各部分，而且問題、主要結果、解釋和結論都要建立在這個證明上。評審會假設研究對象單獨存在，再看論證還站不站得住。如果照樣站得住，論文就只解釋了它自己的對象。這時學術品味的總和除以二，綜合狀態標為 `FILTERED`，不給正式等級。用除法而不設共同的上限，被濾掉的論文之間仍然分得出高低。另外兩個院的分數照常成立，因為仔細而有用的研究應該得到它自己的數字。我們把它設成門檻，是因為一個小問題做得很工整，在其他地方也能累積不少分數，看起來就像偉大的研究。 [從現象到系統](skills/research-kingdom/references/system-thinking.md) · [真正證明了系統的論文](skills/research-kingdom/references/system-papers.md)

每位院長還要用本院自己的標準估計預期影響力，也就是十年後這篇作品會超過 100 篇同類作品中的幾篇。我們最初的做法是把影響力分成五個階段來加分。用舊論文測試後發現，遇到讀者不認識的論文，加出來的總分看不出它後來的命運，直接估計位置反而看得出來。所以五個階段現在只用來說明理由，不再加分。 [預期影響力](skills/research-kingdom/references/expected-influence.md)

第二位讀者會獨立判斷同一批陳述。一位讀者看錯了一段，自己往往不會發現，而兩個不同的模型比同一個模型跑兩次更不容易犯同樣的錯。兩位都在原文裡找到依據，這一條才算成立。 [判斷指南](skills/research-kingdom/references/statement-guide.md)

三個分數各自保留。若重要科學問題待核或未通過，已有的平均分只能作診斷，正式品級暫緩。若某院未評定、未完成或只給暫定分，整體平均留空。分開首讀耗時，換來可比較不同院長在看見其他意見前，從稿件本身獨立讀出了什麼。 [三院章程、紀錄格式及指令](skills/research-kingdom/references/three-institutes.md)

### Agent 組織與分工

箭頭表示誰把證據或決定交給誰。三院評分時，院長先封存只讀原稿的首讀，之後才收到這些材料。姓名為虛擬 AI 角色。技術 ID 連到可供調用的角色定義。 [完整人事名冊](skills/research-kingdom/references/personnel-registry.json)

#### 學術評估院

~~~mermaid
flowchart TB
    Q["研究問題與原創性<br/>A02 與 A05"] --> Lead["A01 Prof. Dr. Edmund Lu<br/>科學評估、核驗與評分"]
    M["研究方法與實證證據<br/>A03 與 A04"] --> Lead
    V["圖表與論證<br/>A06 與 A07"] --> Lead
    X["依任務加入<br/>獨立讀者、發表核查或學科校準<br/>A08 至 A10"] --> Lead
~~~

| 人事編號 | 虛擬身份及職責 | Agent 技術 ID | 角色範例 |
| --- | --- | --- | --- |
| A01 | Prof. Dr. Edmund Lu · 學術評估院院長／首席學術評審 | [`research_council`](skills/research-kingdom/agents/research_council.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_council) |
| A02 | Prof. Dr. Adrian Shen · 研究問題與核心命題評審主任 | [`research_question`](skills/research-kingdom/agents/research_question.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_question) |
| A03 | Prof. Dr. Victor Cheng · 數理與研究方法評審主任 | [`research_methods`](skills/research-kingdom/agents/research_methods.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_methods) |
| A04 | Dr. Marcus Xu · 數據與實證證據審計主任 | [`research_evidence`](skills/research-kingdom/agents/research_evidence.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_evidence) |
| A05 | Prof. Dr. Julian Zhou · 原創性與文獻評審主任 | [`research_originality`](skills/research-kingdom/agents/research_originality.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_originality) |
| A06 | Dr. Clara Lin · 科學可視化評審主任 | [`research_visuals`](skills/research-kingdom/agents/research_visuals.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_visuals) |
| A07 | Dr. Eleanor Ye · 語言與論證評審主任 | [`research_language`](skills/research-kingdom/agents/research_language.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_language) |
| A08 | Dr. Sophie Tang · 獨立學術讀者 | [`research_reader`](skills/research-kingdom/agents/research_reader.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_reader) |
| A09 | Dr. Helena Su · 期刊與發表資格審查主任 | [`research_publication`](skills/research-kingdom/agents/research_publication.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_publication) |
| A10 | Prof. Dr. Felix Han · 學科標準校準主任 | [`research_discipline`](skills/research-kingdom/agents/research_discipline.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_discipline) |

文章及學位論文的基本評審由研究問題、方法、證據、原創性、圖表和語言論證專家參與。是否加入讀者、發表或學科角色，取決於任務。需要建立新學科尺度時，由學科專家起草，另一個獨立評審 Agent 核對。 [各評審模式與可分派角色](skills/research-kingdom/references/agent-reviews.md)

#### 學術品味院

~~~mermaid
flowchart TB
    Writerly["核心論點、摘要、引言<br/>T02 至 T04"] --> Chair["T01 Prof. Dr. Alexander Gu<br/>全文定論與品味判斷"]
    Analysis["理論、模型、數據<br/>T05 至 T07"] --> Chair
    Conclusion["結論<br/>T08"] --> Chair
    Author["作者"] <-->|意圖與回饋| Liaison["T09 Dr. Vivian Bai<br/>版本化作者指導文件"]
    Liaison --> Chair
    Chair --> Report["唯讀評審定論"]
    Chair --> Plan["修訂決定及查核方式"]
    Author -->|明確授權改稿| Plan
    Plan --> Writer["T10 Dr. Arthur Liu<br/>撰稿與統合"]
    Writer --> Draft["獨立新稿與查核結果"]
    Journal["T11 Dr. Lydia Lin<br/>期刊畫像及適配度"] -->|獨立讀稿後| Chair
    Draft --> Screen["獨立模擬初審"]
~~~

| 人事編號 | 虛擬身份及職責 | Agent 技術 ID | 角色範例 |
| --- | --- | --- | --- |
| T01 | Prof. Dr. Alexander Gu · 學術品味院主席／首席學術主編 | [`research_creative_chair`](skills/research-kingdom/agents/research_creative_chair.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_creative_chair) |
| T02 | Prof. Dr. Theodore Xie · 核心論點首席專家 | [`research_creative_core`](skills/research-kingdom/agents/research_creative_core.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_creative_core) |
| T03 | Prof. Dr. Elizabeth Song · 摘要首席專家 | [`research_creative_abstract`](skills/research-kingdom/agents/research_creative_abstract.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_creative_abstract) |
| T04 | Prof. Dr. Nicholas Xiao · 引言與研究問題首席專家 | [`research_creative_introduction`](skills/research-kingdom/agents/research_creative_introduction.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_creative_introduction) |
| T05 | Prof. Dr. Leonard Liang · 理論與經濟機制首席專家 | [`research_creative_theory`](skills/research-kingdom/agents/research_creative_theory.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_creative_theory) |
| T06 | Prof. Dr. Felix He · 數學模型與理論表達首席專家 | [`research_creative_model`](skills/research-kingdom/agents/research_creative_model.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_creative_model) |
| T07 | Dr. Daniel Fang · 數據發現與實證敘事首席專家 | [`research_creative_data`](skills/research-kingdom/agents/research_creative_data.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_creative_data) |
| T08 | Prof. Dr. Samuel Zhang · 結論與認知深化首席專家 | [`research_creative_conclusion`](skills/research-kingdom/agents/research_creative_conclusion.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_creative_conclusion) |
| T09 | Dr. Vivian Bai · 作者事務聯絡官 | [`research_author_liaison`](skills/research-kingdom/agents/research_author_liaison.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_author_liaison) |
| T10 | Dr. Arthur Liu · 學術統稿執行主編 | [`research_writer`](skills/research-kingdom/agents/research_writer.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_writer) |
| T11 | Dr. Lydia Lin · 期刊投稿策略辦公室主任 | [`research_journal_strategy`](skills/research-kingdom/agents/research_journal_strategy.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_journal_strategy) |

品味院的唯讀評估由七位專家及主席完成學術解讀，實際作者要求有需要時由聯絡官跟進。授權創作則依作者指導文件及獨立的寫作授權辦理。作者授權後才進入改稿流程，局部表達可分派給負責段落的編輯。研究核心論點有實質變更，須由作者另外確認。圖中的 `T01` 至 `T11` 是人事編號。主席定論中的 `taste:T01` 至 `taste:T06` 是六項定性發現。 [委員會角色與授權](skills/research-kingdom/references/creative-committee.md)

T11 是品味院專項投稿策略角色，不加入原七位專家，也不改變三院評分。期刊證據在獨立讀稿後交給主席。新稿須經模擬初審和證據核對；實際投稿仍由 A09 核實。 [JOM-V1.0](skills/research-kingdom/references/journal-submission-strategy.md)

#### 科研成果院

~~~mermaid
flowchart TB
    Index["O02 研究索引<br/>作品、版本及材料缺口"]
    Index --> Findings["O03 科學發現"]
    Index --> Literature["O04 最近原始文獻"]
    Index --> Concepts["O05 概念與理論"]
    Findings --> Packet["可定位的發現、區別與替代解釋"]
    Literature --> Packet
    Concepts --> Packet
    Packet --> Synthesis["O06 思想整合<br/>各項成果合讀後增加的認知"]
    Packet --> Lead["O01 Prof. Dr. Benjamin Meng<br/>獨立成果報告"]
    Synthesis --> Lead
~~~

| 人事編號 | 虛擬身份及職責 | Agent 技術 ID | 角色範例 |
| --- | --- | --- | --- |
| O01 | Prof. Dr. Benjamin Meng · 科研成果院主席／首席成果鑑定官 | [`research_quality_lead`](skills/research-kingdom/agents/research_quality_lead.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_quality_lead) |
| O02 | Dr. Isaac Qin · 研究檔案與成果索引主任 | [`research_quality_index`](skills/research-kingdom/agents/research_quality_index.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_quality_index) |
| O03 | Prof. Dr. Gabriel Zhao · 科學研究發現鑑定主任 | [`research_quality_findings`](skills/research-kingdom/agents/research_quality_findings.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_quality_findings) |
| O04 | Prof. Dr. Oliver Fu · 學術文獻與學科價值鑑定主任 | [`research_quality_literature`](skills/research-kingdom/agents/research_quality_literature.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_quality_literature) |
| O05 | Prof. Dr. Helena Wei · 經濟概念與理論鑑定主任 | [`research_quality_concepts`](skills/research-kingdom/agents/research_quality_concepts.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_quality_concepts) |
| O06 | Prof. Dr. Sebastian Luo · 研究綜合與知識增量鑑定主任 | [`research_quality_synthesis`](skills/research-kingdom/agents/research_quality_synthesis.toml) | [範例](skills/research-kingdom/references/role-examples.md#research_quality_synthesis) |

總審查官取得研究索引及五位專家的解讀後作出全文裁決。獨立成果覆核交付定性裁決。當成果院參與三院綜合評估時，由同一位院長負責本院整體分數。 [成果質量覆核及各角色的交接](skills/research-kingdom/references/result-quality-review.md) · [經濟學孿生倉庫的角色](https://github.com/CPYMSU/econ-research-evaluation/blob/main/ARCHITECTURE.zh-Hant.md)

### 獨立研究機會報告

品味學院下的[經濟學問題發現研究所](skills/research-kingdom/references/question-discovery.md)在評審封存後獨立工作。初審退稿同樣需要報告。Q01 提取事實。Q11 至 Q18 各自提出問題。八份回覆封存後由 Q19 整合，才進入六項盲測並交 Q03 獨立裁決。Q20 另行評審[經典理論延伸盲測](skills/research-kingdom/references/theory-frontier.md)。交付前核對原評審與報告的綁定。盲測不改原稿分數或作者貢獻。經典反向測試另用合成案例和獨立答案庫。

## 4. 通用、學科和機構要求如何相接

通用層判斷研究問題、方法、證據、推理與誠信。學科層用經批准的專項尺度理解研究在該領域的價值。機構與場景層核對實際期刊、學位或答辯委員會的要求。三層可以引用同一份證據，各自指向不同判斷。 [學科指南](skills/research-kingdom/references/discipline-profiles.md) · [學科校準](skills/research-kingdom/references/discipline-calibration.md)

例如，數學審查要檢查反例有沒有滿足定理前提。工程審查要區分數值復算成功與真實工況的量測。經濟學要說明識別比較、受影響的主體及機制。歷史研究要回到史料語境並處理相反證據。架構提供一致的工作順序及查核紀錄，學科判斷決定證據的含義。

通用模板的要求和任何預設的學科一樣高。沒有合適的基準時，兩位建立者各自搜尋，第三位專門找理由推翻每一條，這樣標準就不會只取決於某一位讀者剛好記得什麼。 [學科基準](skills/research-kingdom/references/benchmark.md)

經濟學孿生倉庫提供專業 Agent、機制解讀及相應的 Claude Code 入口，並附有與本 Skill 完全相同的規則和程式。 [經濟學孿生倉庫的詳細架構](https://github.com/CPYMSU/econ-research-evaluation/blob/main/ARCHITECTURE.zh-Hant.md)

## 5. 回饋怎樣成為可以查核的修訂

1. 主席先獨立讀稿。核心論點、摘要、引言、理論、模型、數據和結論七位專家各自解讀。
2. 聯絡官核對作者要求。第二輪交接封存後，同一位主席才綜合專家意見、證據、研究欄位和確切指導文件，形成全文定論。
3. 需要改稿時，主席為每項被採納或調整的意見記下原稿位置、決定、執行方式及查核步驟。核心論點有實質改變，需作者另外批准。改稿本身亦需作者授權。
4. 編輯在授權範圍內修改。統稿員合併成獨立新版本，核對科學含義、段落交界及每一項修改結果。
5. 下一輪評審能把同一問題接回原稿、修改意見與新稿位置，查明它已解決到什麼程度。

例如，原評審指出一個比較無法區分兩種解釋。修改記錄須說明本輪收窄了主張、補上了能區分的比較，還是把這項問題留待後續研究。即使換了 Agent 或編輯，也能依這條紀錄接續工作。 [品味委員會](skills/research-kingdom/references/creative-committee.md) · [版本化修改意見](skills/research-kingdom/references/revision-opinions.md)

## 6. 長論文如何並行，以及哪裡需要主席

| 設計 | 為什麼這樣做 | 需要協調的部分 |
| --- | --- | --- |
| 避免分派互相重疊的區塊 | 段落編輯能直接修正自己範圍內的表達 | 同一稿件版本及兩側相鄰論證是共用輸入 |
| 使用簡短的唯讀術語、符號和證據卡 | 避免局部改寫造成定義、符號或主張強度漂移 | 需要改共用約定時，由主席與相關編輯協調 |
| 後段定稿前讀取前段已完成的文字 | 讓論證、指代與時間範圍在交界接得上 | 前段結尾有變動，重查受影響的交界 |
| 只升級牽涉全局的實質問題 | 主席處理會改變證據、造成重複或引發術語衝突的決定 | 用 `EVIDENCE`、`OVERLAP` 或 `TERM` 標記附具體位置 |
| 由一位統稿員整合共用 Word 檔 | 可明確核對合併結果、段落覆蓋與新版本 | 統稿時回查修改意見與關鍵證據 |

在已授權而且服務端支援逐段功能的 Bonfire 項目，可額外用 BonfireAi 提供第二份解讀。Codex 或 Claude Code 編輯先封存自己的讀法，再看另一份提案。每段依原稿及證據作出 `adopt`（採用）、`revise_and_adopt`（修改後採用）或 `keep_original`（保留原文），並記理由。紀錄綁定修訂號、段落 ID 和原文雜湊。原文變動需重新比對，失敗或等待中的段落會保持顯示。 [段落分工](skills/research-kingdom/references/paragraph-review.md) · [逐段對照和 CLI](skills/research-kingdom/references/paragraph-comparison.md)

## 7. 重要研究成果如何另行覆核

成果院總審查官先獨立讀鎖定成果，並與成果的主要創作者保持獨立。五位專家分別交付以下材料，供同一總審查官形成定性報告。

| 角色 | 要交付的學術內容 |
| --- | --- |
| 研究檔案與索引 | 相關論文、版本、研究協議、結果和材料缺口 |
| 科學發現梳理 | 真正建立的發現、反證，以及哪項成果被弱化或遺漏 |
| 文獻與學科 | 最接近的原始研究及本成果的原創性範圍 |
| 概念與理論 | 定義、關鍵區別、假設和推論是否成立 |
| 思想整合與價值 | 各項結果合讀能解釋什麼、還有哪些競爭解釋 |
| 成果質量總審查官 | 有位置與證據的整體裁決、優先事項和重要分歧 |

一份博士論文章節可能逐項引用所有研究，讀者卻仍無法理解它們共同建立的命題。覆核要找出研究之間可以支持的聯繫，以及哪些進一步推論仍需要新證據。深度覆核適合用於重要成果及明確發起的工作。 [成果質量覆核規範與報告](skills/research-kingdom/references/result-quality-review.md)

## 8. 用公開虛構案例看設計如何影響裁決

雨水花園的桌上實驗記錄到較少溢流，前人已公開同一導流規則，本次流量計校準又有資料缺口。評估院能指出校準問題影響何種量測。品味院能寫清楚當前仍可保留的小型裝置比較。成果院能說明規則已有先例，新的比較才是可討論的貢獻。聯席報告可以同時保留這三項判斷，將野外暴雨效能和正式定級留在各自的科學狀態。 [查看案例原始資料和完整評審](examples/README.md)

## 8a. 投稿前英文質量審計

由 A07 負責 ELQA-V1.0：本地規則候選檢測、實際語言模型逐句審查、錯誤分類與去重，再由 Python 核對文本覆蓋、版本雜湊、候選處置及確定性評分。宿主仍需負責忠實提取全文、真實執行模型審查、語境判斷和學術含義核驗。授權寫作後，以新稿進行獨立英文複審及 T11 模擬初審；不增加研究院、官職或原有學術/JFS 評分權重。 [ELQA 規程](skills/research-kingdom/references/english-language-quality.md)

## 8b. V2.7 綜合科研能力及科研治理

學術質量 AQS 仍沿用 V2.6 /4 三院獨立流程。CRS-V1.0 新增六維固定權重：品味院負責思想及表達，成果院負責創新及現實價值，評估院負責 ERQ 實證及 MRQ 數理。各院在封存獨立定論前記錄其兩個維度；核驗程式核對原稿雜湊、範圍、六維狀態、固定子權重及 AQS/科學狀態。確認不存在記零，未核驗或棄權不產生完整總分。真正的證據核驗與獨立評審仍由宿主及評審完成。

現行經濟學論文綜合能力排名採正式 CRS；綜合官職以 CRS 為總門檻，專業官職以 AQS 和事先明定的專業維度為門檻。新版治理重新讀取評審記錄，保留投稿和作者批准等獨立條件；科研綜合國力列出六維已核驗覆蓋率和全體數學上下界。舊版記錄僅作歷史回放。[評分規程](skills/research-kingdom/references/comprehensive-research-score.md) · [治理規則](skills/research-kingdom/references/governance.md)

## 9. 程式與 Agent 各自能查到什麼

| 元件 | 職責 |
| --- | --- |
| [Skill 與角色說明](skills/research-kingdom/SKILL.md) | 選擇路徑、分配角色、定義各角色可收取的輸入及交付 |
| [科研評審驗收](skills/research-kingdom/scripts/agent_review.py) | 檢查文件、執行識別、評審覆蓋及成果覆核紀錄 |
| [委員會驗收](skills/research-kingdom/scripts/committee_review.py) | 檢查主席首讀、第二輪交接、可核對原句以及授權寫作條件 |
| [三院驗收](skills/research-kingdom/scripts/institute_review.py) | 驗證共用計畫和封存紀錄，執行系統門檻，按規則計算可用平均 |
| [專業表達庫](skills/research-kingdom/scripts/expression_base.py) | 為建庫者寫出中立的說明，核對每一條引文，列出值得細讀的段落，檢查讀者的記錄，並比較新舊兩版。意義由人判斷 |
| [基準檢查](skills/research-kingdom/scripts/benchmark.py) | 為建立者寫出中立的說明，列出基準還缺什麼，並把它的指紋鎖進計畫 |
| [Claude Code 角色](skills/research-kingdom/scripts/claude_agents.py) | 由同一份角色文件生成 Claude Code 的 Agent，內容不一致時會停下來 |
| [學科檔案驗收](skills/research-kingdom/scripts/discipline_profile.py) | 檢查學科標準版本及批准紀錄 |
| Agent 執行環境與協調員 | 實際分派獨立對話，控制閱讀時點與材料權限，落實作者授權 |
| 研究者與專家 | 核對證明、量測、文獻及其所支持的科學含義 |

雜湊能發現已登記的文件是否不同，執行身分和回覆能用於追查交接。上下文是否真的隔離，取決於執行環境當時交付的內容。共用上下文的角色流程要如實標示。作者稿件、未公開數據、私人要求和審查結果保留在授權的工作空間。 [評審模式](skills/research-kingdom/references/agent-reviews.md)

Bonfire BIU 是可選的私人頁面託管服務。逐段對照另需相容的 Bonfire Research 服務和已授權的項目。本地研究與評估可使用文件中指定的執行環境及角色。 [BIU API](api/README.md) · [終端快速通道](README.md#bonfire-biu-integration)
