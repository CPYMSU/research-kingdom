# 科研王國 Research Kingdom

**三個並行名額能完成三學院評審嗎？** [中央智能調度中心](skills/research-kingdom/references/orchestration.md)按依賴逐項派工，院長保留原會話，專家釋出名額後立即補位。中斷後先對帳再續作。每項工作記錄原始回覆、證據位置和判斷的變化。47 個現役角色按需要出場，另有 1 個歷史角色。

**價格競爭能否維持自身存在所需要的競爭者？** 品味學院下的[經濟學問題發現研究所](skills/research-kingdom/references/question-discovery.md)改為八種方法各自提出問題，封存後再篩選，六項盲測接著檢驗每個候選問題。初審退稿也要獨立交付報告。原始問法與淘汰理由均保留，評審的建議不計入作者得分。[閱讀四個標準案例及二十部諾獎得主代表作](skills/research-kingdom/references/question-atlas.md)。另設[經典理論延伸盲測](skills/research-kingdom/references/theory-frontier.md)，先給已知結論，再看讀者能否提出新問題。執行 `python skills/research-kingdom/scripts/guide.py route discovery`。

**怎樣寫得專業，又不顯得油膩？** 讀者能多推論出什麼，才是知識密度。[專業表達庫](skills/research-kingdom/references/expression-base.md)為每個概念寫明含義、使用條件、最容易混淆的鄰近概念，並附上已發表作品的原句。作者先確定關係，再選用詞。文中已經滿足條件的概念，用來換掉原本冗長的描述；條件不足的術語就不用。評審據此找出三種問題：講了概念卻沒有點名、用了術語卻沒有依據、用故事代替分析。修改後再用 `compare` 找出術語擁擠的句子、反覆出現的句式和遺失的數字。[怎樣開頭](skills/research-kingdom/references/openings.md)收錄諾貝爾經濟學獎得主 69 部學位論文、論文、著作與演講的真實開頭，並分清學位論文與大眾讀物的寫法。經濟學已經可以使用，其他學科用同一套模板建立自己的庫。執行 `python skills/research-kingdom/scripts/guide.py route expression`。

**多篇研究能共同證明什麼？** [MK Research Synthesis](skills/mk-research-synthesis/SKILL.md) 可獨立安裝。用 `$mk-research-synthesis` 或 `python skills/research-kingdom/scripts/guide.py route synthesis` 比較共同機制、核對模型、安排四組盲讀與留出預測，再交給學位論文或專著流程。

**論文的每一段為什麼存在？** [逐段檢查論證](skills/research-kingdom/references/argument-review.md)，再核對各章如何共同支持核心論點。評審補出的解釋與未來研究不能替作者加分。摘要優先交代科學主體、科學問題、科學創新、科學貢獻、科學邏輯與定性分析。

**怎樣把幾項研究寫成學位論文或學術著作？** 一篇接一篇放在一起，它們仍然只是幾篇論文。[學位論文與著作模式](skills/research-kingdom/references/long-form.md)先畫出整個系統，再把每項研究放到它所支撐的那條箭頭上，然後逐一推導每次連接：前一項發現留下兩種都說得通的解釋，後一項研究判斷哪一種成立，它的答案又改變讀者對前一項發現的理解。最後，整部作品必須證明一個讀完任何單篇都學不到的命題。程式會把每段引文與原文核對，報告會指出最先要補哪一步。Keynes 的《通論》示範了一本書怎樣交代自己的連接。執行 `python skills/research-kingdom/scripts/guide.py route thesis` 或 `route monograph`。

[章際推演庫](skills/research-kingdom/references/narrative-atlas.md)分列 13 位得主的博士研究及 11 本專著，標明原文、提綱、版本與書目證據。[逐章對照](skills/research-kingdom/references/narrative-benchmarks.md)分開檢查閱讀順序與證明依賴，分別回到答辯命題或讀者判斷。[作者自己的話](skills/research-kingdom/references/author-joins.md)引用諾貝爾獎得主和他們的學生怎樣從一章推到下一章。Koopmans 和 Mirrlees 的博士論文，大部分銜接都是推導出來的。

[English](README.md) · [完整架構與設計理由](ARCHITECTURE.zh-Hant.md) · [試審第一案](#科研議會第一案) · [開始試用](#開始試用) · [加入討論](https://github.com/CPYMSU/research-kingdom/discussions)

**為博士研究、同行評審與稿件修訂設計的開源流程。**

博士論文要讓讀者看懂一個主張如何從證據推出，以及什麼情況會改變結論。科研王國把同樣的要求用在研究過程中。評審綁定明確的稿件版本，每項回饋都指出相關段落、研究結果或前人文獻，說明作者眼下能作什麼判斷，還有哪些問題需要證據。

這套流程用清楚的分工來管理研究。Codex 或 Claude Code 裡的專家 Agent 檢查證據，作者決定核心論點，獨立主席統籌論證與修訂。各段編輯可以在共用的術語與證據約定下並行工作。新稿完成後，研究團隊可以回到原來的評審紀錄，查清哪些問題已解決、哪些仍影響結論。

**這項研究對未來、對世界意味著什麼？** 每一項任務都從這個問題開始。答案要說清楚：人們現在相信什麼、怎麼做；以後誰會有不同的判斷或行動；換個地方還成不成立；從此可以追問什麼。換成另一篇論文就不成立的答案才算數，所以用[五個問題](skills/research-kingdom/references/future-and-world.md)把它說具體。這套系統最鼓勵開創一個領域的研究。早期的計量經濟學就是榜樣：它把只能爭論的理論，變成了可以用資料判斷對錯的問題。

**論文有沒有證明一個系統？** 研究可以從極小的現象開始，數據和數學也可以很具體，但它必須發現現象背後的系統，或者證明這個現象本身就是系統性的問題。[系統標準](skills/research-kingdom/references/system-thinking.md)要求論文說清楚：各部分怎樣互相作用，對電網、市場或城鎮這樣更大的整體做了什麼，整體的負擔或風險因此變了多少，整體又怎樣反過來影響各部分。模型或數據要證明這些，問題、主要結果、解釋和結論也都要建立在這個證明上。檢驗的方法很簡單：假設研究對象單獨存在，論證如果照樣站得住，這篇論文就只解釋了一件東西和它的修法。這時學術品味的總和除以二，不給正式等級，報告第一句就說明這一點。某個結果碰到了系統不算，結尾補一句關於系統的話也不算。[真實的論文](skills/research-kingdom/references/system-papers.md)示範了這種證明要做到什麼程度，其中一篇從失效的輸電線路開始，發現防住小停電反而可能讓大停電更常發生。選題、研究計劃、寫作、插圖和修回都用同一個標準。

**內審採用[逐人六項門檻](skills/research-kingdom/references/readiness.md)。** 每位參評者都必須獨立核對六個問題，逐項提供依據並給出 Yes 或 Can be improved。任何一項 Must be improved 或主張缺少必要證據都不能通過。缺評列為未完成，學術分數另計。

**研究揭示了什麼機制？** 從研究目的出發，沿著[條件變化、當事人的選擇及其後果](skills/research-kingdom/references/mechanism.md)，檢查各章如何回答同一個問題。用[思維導圖](skills/research-kingdom/references/mind-map.md)整理論證，再用 [Mermaid](skills/research-kingdom/references/mermaid.md) 繪圖。每格只放一個詞或一句完整的話。從總圖點進各題，就能看到條件如何影響選擇、哪些證據支持推論，以及什麼情況下結論會改變。可在本機輸出互動網頁、PDF 與 SVG，另保留 FreeMind 匯出功能。[虛構的果園案例](skills/research-kingdom/assets/mind-map/orchard.json)說明每公頃用水量下降，為何可能促使農戶擴大灌溉面積。在專案根目錄執行 `python skills/research-kingdom/scripts/guide.py route mind-map` 即可查看指南。

**一個主張需要幾層證明？** 先[沿著推論找必要前提](skills/research-kingdom/references/claim-support.md)，分清哪些必須同時成立、哪些可以互相替代。[虛構的客運案例](skills/research-kingdom/assets/evaluation/claim-support.json)說明上車人次增加為何未必表示乘客人數增加。多輪修訂時，依[前次決定逐檔核對](skills/research-kingdom/references/revision-scope.md)正文、圖說、附錄和回信。[精簡入口](skills/research-kingdom/SKILL.md#choose-the-mode)讓每次任務只讀相應指南。

**學術寫作標準**逐項說明 22 個欄位的用途、寫法和查核方式。**研究身份檔案**為每篇研究保存各欄位的有效版本、證據和作者決定。論文正文、Autoreferat 和簡報都可以引用這些記錄，並標出各自的表達位置。實質研究內容變更時，可追查需要重審的欄位與位置。 [學術檔案流程](skills/research-kingdom/references/academic-records.md)

**學者翻開這一頁，會讀出什麼？** 先連讀每頁前幾段和每段首句，再回到全文核對。讀者看到一個現象，應能明白哪個學科問題值得追問，作者的研究又改變了哪項判斷。[掃讀與寫作](skills/research-kingdom/references/reading-path.md)說明如何安排關鍵段落。[交付核查](skills/research-kingdom/references/delivery-review.md)追蹤沿用舊文時漏掉的學術功能，以及歷次審閱仍未解決的問題。

**可以少說，說出來的每一句都要讓人看懂。** 為了字數上限刪字，往往事實都還在，讀者卻讀不懂了。先[規劃篇幅](skills/research-kingdom/references/sentence-check.md)，整條刪去次要內容，留下的句子寫完整。[句子檢查](skills/research-kingdom/scripts/sentence_check.py)會列出沒有解釋的代號、沒有比較對象的比較和連串短句，也會指出每次修改丟失了什麼。由沒有參與修改的人在最終稿中確認問題已經消失，這條意見才算解決。寫給作者的報告也用同一標準。

**有疑慮，就把原因分析清楚。** 「結果應謹慎解讀」只讓讀者知道作者不放心，沒有說為什麼。[用分析換掉這句話](skills/research-kingdom/references/paragraph-review.md#remove-defensive-prose)，寫明結果衡量什麼、由什麼造成、差別多大，以及哪些結論仍然成立。兩種方法得出不同結果時，先[檢驗解釋](skills/reviewer-acceptance/references/claim-and-evidence.md#explain-a-discrepancy)，再寫進論文。句子檢查和回信檢查會列出常見的防禦性說法，並附上每句話還沒有回答的問題。

**V2.6 共用流程**先定範圍與證據，再讓專家從具體事實、推理和反例建立獨立解讀。經濟、工程、數學及詮釋研究採用各自適用的證據。現行全文評分由三位院長比較相關原始研究之後給出。 [工作順序](skills/research-kingdom/SKILL.md#order-of-work) · [學科指南](skills/research-kingdom/references/discipline-profiles.md)

**審稿意見是一份論證，修回是為論文辯護的機會。** 語言模型習慣順著眼前的文字走，面前放一份批評報告，它就容易替審稿人說話，連證據支持的結論也開始自我懷疑。[為作者的論文辯護](skills/reviewer-acceptance/references/authors-case.md)先寫下論文自己的立場，再把每條意見拆開，問一句：如果這條意見完全正確，論文裡哪一句話會錯？核實有錯，或者有相反的證據，才改主張，否則就站穩。與主張有關的反證留在明處，並解釋清楚。只因審稿人提起話題才冒出來的結果，任何文件都不放。檢查腳本會列出變弱的主張、以自我否定收尾的回覆，以及本該拿掉卻仍留在文件裡的內容。

**回覆編輯與審稿人。** 開頭用一段謙和的文字感謝審閱與指引，逐點答覆再交代已核實的修改或理由及可查閱的位置。若只要求調整[開頭致謝](skills/research-kingdom/references/reviewer-responses.md#open-with-thanks)，保留原有答覆，只交付指定收件人和格式的文件。編輯信與審稿人回信分開計算。[回覆審稿意見](skills/research-kingdom/references/reviewer-responses.md)

**從公開審稿學習。** [八篇公開案例](skills/research-kingdom/references/public-peer-review.md)把審稿問題、作者回覆、可查的後續決定與刊出版對照起來。從面板改成年度平均、比較兩組估計、修正整批表格時，哪些結論需要重看？執行 `python skills/research-kingdom/scripts/guide.py route public-reviews` 即可找到指南。

**同一問題再次出現時。** [審稿回覆方案](skills/reviewer-acceptance/SKILL.md)會分清編輯要求、審稿人建議的方法，以及前一輪仍未解決的部分。先核實主張和證據，再[把回信數字核對到指定表格的列與欄](skills/reviewer-acceptance/references/claim-and-evidence.md#check-the-cited-cell)，逐項決定站穩、補證據、解釋、限定、更正或說明不採納的理由。[外科手術式修訂](skills/surgical-revision/SKILL.md)負責將授權修改落實到 Word 新版本。

**數據裡的意外規律站得住嗎？** [探索研究](skills/research-exploration/SKILL.md)在題目確定之前搜尋規律。每條線先寫下機制和放棄的條件再計算，試過的全部記錄，然後逐一檢查：這是不是數據口徑、選樣方式或少數單位造成的？兩支腳本負責記錄和檢查。[虛構的漁港案例](skills/research-exploration/references/worked-example.md)從四條看似驚人的規律開始，最後只留下一條。

**[經濟學五大期刊圖形案例庫](skills/mk-academic-figure/gallery/README.md)** 收錄 25 個案例。每例附原文圖號、Python 程式、合成數據、渲染預覽和科學審查提示。

**圖形能否獨立傳達論點？** [MK Academic Figure](skills/mk-academic-figure/SKILL.md) 可獨立安裝。使用 `$mk-academic-figure` 或 Research Kingdom 的 `figures`，對照 MK Research Compute 結果，封存命題後交兩位讀者盲讀。分開報告統計核對、讀者理解和因果識別。

**讓插圖撐起整篇論證。** [論文插圖](skills/research-figures/SKILL.md)先由論證推出一組圖，再用同一套設計語言按印刷欄寬繪製。數字全部來自分析結果，機制畫成從一個均衡移到另一個均衡。文字互相碰到、座標軸切掉數據或有人手填數字時，腳本會停下來。它也能把向量圖放進 Word 稿件的副本。[圖庫](skills/research-figures/assets/gallery.png)是一篇虛構論文的九張圖。

**目標期刊投稿策略（JOM-V1.0）**：指定期刊及文章類型後，建立有日期與來源的期刊畫像、獨立適配度評估、定向修訂與模擬編輯初審。JFS-V1.0 不改變三院評分或學術排名，也不代表錄用概率；核心論點、證據及作者授權仍須保留。 [投稿策略](skills/research-kingdom/references/journal-submission-strategy.md)

**英文語言質量（ELQA-V1.0）**：由 A07 執行逐句審查，結合本地規則候選檢測與實際語言模型核驗，利用確定性 Python 程序按語法35%、可讀性30%、寫作規範20%、詞彙15%計分。全文漏審或候選未核驗不得給完整分數，嚴重錯誤及語義問題單獨處理。95分為待校準的內部目標，並非任何出版社的分數。 [英文評估規程](skills/research-kingdom/references/english-language-quality.md)

**V2.7 綜合科研能力（CRS-V1.0）**：完整經濟學論文保留三院學術質量 AQS，另按固定權重計算思想20%、創新20%、實證計量20%、數學建模15%、現實意義15%、學術表達10%。確認缺少實證或數理成果記0分；未核驗或棄權則不給完整總分。只有與原稿、三院封存記錄一致的正式結果可用於新版綜合能力排名。 [完整評分規程](skills/research-kingdom/references/comprehensive-research-score.md)

**這篇值不值得看下去？** 編輯在評審之前先回答這一個問題。[品味院初審](skills/research-kingdom/references/taste-desk.md)先把論文的想法寫成一句不帶國名、公司名和數字的話，再逐步檢查論證能否串起來，並與經濟學和複雜系統的[五十多個核心觀點](skills/research-kingdom/references/core-ideas.json)對照。只說現象、前後步驟接不上，或只解釋零件怎樣失靈、從不追問相關的人當時怎樣判斷的論文，品味院直接給 0 分，不再評審。複雜系統的每一環都由客觀事實和主觀判斷互相推動，找到失效的密封圈，還不算解釋了[挑戰者號為什麼失事](skills/research-kingdom/references/system-thinking.md#every-link-joins-a-fact-and-a-judgment)。退稿須由兩位編輯各自獨立得出同一結論，並引用原文指出論證斷在哪裡。

編輯要回答八個問題。[現象與判斷](skills/research-kingdom/references/phenomena-and-judgment.md)說明一項研究怎樣才能回答它們。

| 編號 | 學術准入問題 |
| --- | --- |
| 01 | 作者是否發現了真實世界中值得解釋的客觀現象？ |
| 02 | 作者是否追溯了產生這個現象的歷史與現實原因？ |
| 03 | 作者是否識別了影響系統的相關決策主體？ |
| 04 | 作者是否研究了主體當時掌握的資訊、經驗及認知局限？ |
| 05 | 作者是否解釋了主體為什麼作出這些判斷與選擇？ |
| 06 | 作者是否證明這些選擇如何共同改變客觀系統？ |
| 07 | 作者是否研究了客觀結果如何反過來影響後續判斷？ |
| 08 | 作者是否通過真實數據與經驗證據支持上述機制，並揭示具有一般意義的規律？ |

**評審不能替作者補答。** 作者沒有研究的內容，即使評審能夠輕易想像出來，也不給分。

**編輯帶著五個問題去讀。**

1. **世界為什麼是今天這個樣子？**
2. **世界原本還可以是什麼樣子？**
3. **是誰在什麼認知與約束下，通過哪些選擇，使世界走向了今天？**
4. **在什麼時刻，其他可能性被消滅了？當時的人們是否知道自己正在消滅這些可能性？**
5. **今天的我們，正在通過哪些看似合理的選擇，消滅哪些尚未被自己意識到的未來？**

> 研究已經發生的歷史，是為了理解那些沒有發生的歷史為什麼失去了發生的可能，並由此認識今天仍然可以被改變的未來。

**論文走到了哪一層，又為什麼停在那裡？** 編輯要確定論文包含[十二個研究層次](skills/research-kingdom/references/research-levels.md)中的哪幾層，各層是不是一層一層地遞進，最後停在哪一層，原因是什麼，然後才作出決定。還沒有走到人的判斷與選擇就停下來的論文，不再評審。

| 層次 | 研究境界 | 核心科學問題 |
| --- | --- | --- |
| Ⅰ | 現象觀察 | 發生了什麼？ |
| Ⅱ | 規律發現 | 哪些現象具有共同規律？ |
| Ⅲ | 因果識別 | 什麼原因造成了這些現象？ |
| Ⅳ | 機制解釋 | 原因通過什麼過程產生結果？ |
| Ⅴ | 認知與判斷 | 人們如何理解當時的客觀世界？ |
| Ⅵ | 選擇與約束 | 在當時的資訊和條件下，人們為什麼作出這些選擇？ |
| Ⅶ | 相互作用 | 不同主體的選擇如何相互影響、抵消與放大？ |
| Ⅷ | 秩序湧現 | 為什麼無數個體共同創造了任何個體都未曾設計的結果？ |
| Ⅸ | 動態制衡 | 哪些力量維持了現有秩序？為什麼變化此前沒有發生？ |
| Ⅹ | 臨界轉變 | 哪一種推力的積累或阻力的消失，使系統在特定時刻改變方向？ |
| Ⅺ | 不可逆性 | 系統何時失去了返回原有狀態的能力？人們何時才意識到這一點？ |
| Ⅻ | 可能性的形成與消失 | 為什麼歷史最終實現了這一種可能性，而其他曾經真實存在的可能性逐漸消失？ |

**忘記案例之後，還留下什麼？** 一部好的經濟學著作，應當讓讀者在忘記作者使用了哪些案例之後，仍然記得作者教會了他怎樣理解這個世界。所以編輯會遮住所有國名、企業、年份和數字，[只讀剩下的文字](skills/research-kingdom/references/taste-desk.md#the-seven-audits)。如果什麼都沒有留下，或者只剩人人早已知道的常識，兩位編輯可以退稿，品味分為 0，作者需要重新構建立論。短論文和著作都要通過這一關。另外六項審查會問：每個案例為什麼而來，個體選擇怎樣形成整體，整體又怎樣改變後來的選擇，以及單讀開頭和結尾能不能重建理論。執行 `python skills/research-kingdom/scripts/read_theory.py cover paper.docx --standing`，可以看到一篇文字拿掉案例之後的樣子。中文沒有大寫字母，程式認不出專有名詞，所以每個名稱都要加上 `--hide`，例如 `--hide 俄羅斯 --hide 中國`。寫法見[理論帶路，例子服務](skills/research-kingdom/references/theory-leads.md)。

**學位論文或著作是不是一部作品？** 編輯還要[逐章檢查，並核對每一次連接](skills/research-kingdom/references/taste-desk.md#a-thesis-or-a-book)。書稿有沒有從前一章還沒有決定的問題推出下一章，還是只寫了一句過渡？整部作品又證明了什麼，是任何一章都沒有單獨證明的？如果沒有，它就只是論文合集，兩位編輯可以退稿；其中每篇論文仍然可以單獨成立。

**每次審讀都會給出[完整的編輯報告](skills/research-kingdom/references/taste-desk.md#every-reading-ends-in-a-complete-report)，** 送審和退稿都一樣。報告寫明哪些部分站得住、思考停在哪裡、下一個問題是什麼、用什麼來回答，以及如果解釋是錯的，作者能從中學到什麼。

**每位編輯和三個學院都要給出[自己的審閱意見和獨立的修改建議](skills/research-kingdom/references/independent-opinions.md)。** 他們在看到別人的意見之前就寫好，並且指明原文位置、怎樣修改，以及做到什麼程度才算完成。

[系統動力學](skills/research-kingdom/references/system-dynamics.md)說明怎樣找出推動系統的力量、維持系統的力量和不可逆的臨界點。這些是評判品味的標準，也是寫作的思路，相關名稱不必出現在論文裡。

**人何時失去了選擇權，又是何時才意識到的？** 最容易的選擇最先消失，而那時各項數字往往還很好看。一項研究要確定[這兩個時刻](skills/research-kingdom/references/system-dynamics.md#the-choices-that-disappear)，並解釋兩者之間的距離。證據也可以推翻不可逆的假設。如果系統始終能夠恢復，說清楚[究竟是哪種力量保護了這種能力](skills/research-kingdom/references/system-dynamics.md#when-the-system-always-returns)，同樣可以是非常深刻的發現。

**分數是怎麼來的？** 每個院只回答自己的一個問題，再逐條判斷[關於這篇作品的二十個陳述](skills/research-kingdom/references/institute-scores.md)成不成立。成立必須引用原文證明。幾乎每篇都做得到的只值 2 分，很少作品做得到的值 8 分，所以分數能從 0 分散到 100 分。過去三個院共用一張評分表，寫得工整但沒有新意的論文也能拿到 80 分，查出錯誤也不會扣分。現在核心結果有錯時，其他部分寫得再好也補不回來。最高的分數由[真正改變了人類認識或做法的作品](skills/research-kingdom/references/ruler.md)決定，例如 Snow 對倫敦兩家自來水公司的比較，以及 Akerlof 的二手車市場。

**沒有預設基準的學科，標準由誰定？** 由 Agent 定，而且在評分之前就定得極高。兩位研究者各自去找該領域最偉大的作品，以及最嚴格的同行要求什麼證明。每個來源都要打開核對，再由第三位想辦法推翻每一條。留下來的就是[學科基準](skills/research-kingdom/references/benchmark.md)，會鎖進評審計畫。Skill 自帶[經濟學](skills/research-kingdom/references/benchmarks/economics.json)以及[結構與基礎設施網絡](skills/research-kingdom/references/benchmarks/structures-networks.json)兩份基準。基準沒有完成之前，所有分數都只能算暫評。

**它能影響多遠？** 除了分數，每個院還要估計：十年後，這篇作品會超過 100 篇同類作品中的幾篇。學術評估院看有多少後來的研究建立在它上面，學術品味院看有多少人因為它改變想法，科研成果院看有多少人拿它來工作或決策。三個位置並列呈現，不影響分數。我們用 2015 年的論文檢驗過這些估計。 [預期影響力](skills/research-kingdom/references/expected-influence.md)

**換一個 AI 評，結果會一樣嗎？** 兩位讀者各自獨立判斷同一批陳述，第二位最好用不同的模型。容易有爭議的情況寫在[判斷指南](skills/research-kingdom/references/statement-guide.md)裡，程式會列出兩人答案不同的地方。在最近的測試裡，兩個 Claude 模型對品味的陳述有 94% 判得一樣，其他陳述有 92% 判得一樣，分數平均相差 6 到 8 分。它們各自讀了十九篇作品，過濾掉的七篇完全相同。其他公司的模型還沒有測試過。

## 先研究，再寫論文

題目還沒定時，先用[探索研究](skills/research-exploration/SKILL.md)。它交出一份排好次序的候選名單，並寫明每一條還要通過什麼檢驗。

使用 [Research Protocol](skills/research-protocol/SKILL.md) 建立私人研究目錄，選擇[通用方案](skills/research-protocol/plans/general.md)或[邏輯地圖實例](skills/research-protocol/plans/logic-map.md)。保留舊稿、鎖定驗證方案、記錄反例與復現命令。先交研究報告，再由作者決定論文主張。

```sh
npx skills add CPYMSU/research-kingdom --skill research-exploration --agent codex
npx skills add CPYMSU/research-kingdom --skill research-protocol --agent codex
```

搭配下方 Research Kingdom 安裝指引使用。

## 三院科研組織

```mermaid
flowchart TB
    Author["作者<br/>研究方向、核心論點、寫作授權"]
    Author --> Scope["共用稿件與研究紀錄"]
    Scope --> Science["學術評估院<br/>Prof. Dr. Edmund Lu<br/>評審專家"]
    Scope --> Taste["學術品味院<br/>Prof. Dr. Alexander Gu<br/>七位專家與作者聯絡官"]
    Scope --> Output["科研成果院<br/>Prof. Dr. Benjamin Meng<br/>五位成果覆核專家"]
```

**學術評估院**判斷細心的讀者能多有把握地相信核心主張是真的。**學術品味院**判斷內行的讀者讀完之後，是否更懂得世界怎樣運行，而且這是作者做到的。它追問各部分如何改變彼此的條件，合起來形成什麼，整體又怎樣反過來改變它們。**科研成果院**判斷現在能知道或做到什麼以前做不到的事。

完整論文預設使用唯讀三院評估。入案時記錄核心論點為已確認、候選或尚無，三位院長先各自讀稿，再核對本院專家的獨立解讀，與同領域的最接近研究及代表性高水平原始研究比較。聯席報告保留三份定論、三項分數及分歧。三個同範圍且有依據的數字可計算等權平均，並標示正式、暫評或診斷。報告另列實際執行及科學狀態。重大科學疑點待核驗或未通過時，正式品級暫緩。圖中姓名是虛擬 AI 角色。 分數適用於相同領域、研究設計和主張層級，對照一篇同類論文的完整打分須另行提出。 [分數可比性](skills/research-kingdom/references/score-comparability.md) [各院 Agent 分工與交接](ARCHITECTURE.zh-Hant.md#agent-組織與分工) · [三院章程](skills/research-kingdom/references/three-institutes.md)

指定研究和版本後，評審先獨立讀稿並檢查證據，最後合併三院已封存的定論。作者授權修訂時，主席把選定意見轉成有負責人和查核方式的工作。新稿可回到同一條證據鏈檢查當初的問題。 [查看完整流程、權限、例外與設計取捨](ARCHITECTURE.zh-Hant.md)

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

單篇論文、博士論文與跨研究綜合都以七句式建立核心論點。作者從核心思想展開到機制和證據。評審從具體研究重建推論，判斷讀者能獲得什麼新理解。 [七句式核心論點](skills/research-kingdom/references/core-proposition-record.md#seven-sentence-core-proposition)

語言與論證評審以段落或完整論證單元為範圍，找出會影響讀者理解的指代、證據或推理問題。歷史評審依照原先鎖定的規則重現。 [語言與論證規則](skills/research-kingdom/references/language.md) · [表述有效性](skills/research-kingdom/references/statement-validity.md)

在支援段落覆核的 Bonfire 專案中，Codex 或 Claude Code 先記錄自己的判斷，再與 BonfireAi 逐段對照。每段留下採用、修後採用或保留原文的理由。主席可直接檢查影響推論的分歧。 [段落交叉覆核](skills/research-kingdom/references/paragraph-comparison.md)

評估專家唯讀核查並提交解讀和證據。三院院長形成整體判斷與分數。A、N、V、L、Q、W 與 T 提供可追查的評審線索，G 與 R 記錄科學查核及深度。歷史加權分依原規則重現，改稿仍由作者另行授權。 [評估權限](AGENTS.md) · [評審記錄](skills/research-kingdom/references/records.md)

V2.6 品味委員會由七位專家提供合議成果，再由獨立主席作全文學術定論。主席判斷讀者對世界的運行多懂了什麼、研究的推理與證據是否講透，以及哪些表達值得保留或補強。作者對接 Agent 負責核對指導文件與處理情形。取得改稿授權後，可將主席統合的表達另存新版本。 [委員會流程](skills/research-kingdom/references/creative-committee.md) · [主席 AGENTS.md](skills/research-kingdom/references/chair/AGENTS.md)

授權改稿前，主席先建立有版本的評審修訂意見。每項記錄原稿位置、證據、處理決定與驗證方式。撰稿 Agent 依分派的項目改稿，並回填新稿位置和核對結果。 [評審修訂意見流程](skills/research-kingdom/references/revision-opinions.md)

每一處高光都要對照指定原稿，逐項檢查恢復原文是否會導致數據或統計解釋錯誤、漏答審稿意見、作出超出證據的推論，以及作者或教授是否明確要求這項修改。四項皆否時恢復原文。 [逐處檢查的四個問題](skills/research-kingdom/references/revision-opinions.md#check-each-highlight)

作者、學術品味委員會或評審機構都可以按需要發起成果質量覆核。六個角色分工核對相關研究、文獻、概念與思想整合。總審查官先獨立閱讀交付成果，再提交一份可追溯到證據位置的定性報告。適用於已形成的核心論點、章節、論文或跨研究綜合。 [成果質量覆核流程](skills/research-kingdom/references/result-quality-review.md)

同一項研究使用一個 ID，投稿、審查、錄用、提前在線和正式見刊各自記錄。已確認投稿的作品列為正式官員，其餘列為代理。研究方向相符且綜合分達標的作品，可先列為關鍵席位的候選，並標明尚未通過的創新門檻。完全達標的提名優先，具名正式任命仍須相符的證據與擁有者核准。研究團隊可以自訂職務或沿用議會與各府的比喻。[治理規則](skills/research-kingdom/references/governance.md)

採用郡關編制時，郡守與關隘守由中央直接管轄。十級郡守與九卿同級。五級關隘守落在同一品級序列，席次略低於九卿與十級郡守。

## 開始試用

| 科研任務 | 提供的材料 | 評審結果 |
| --- | --- | --- |
| 從數據裡找研究題目 | 數據表、欄位說明，以及已知的發現 | 排好次序的候選名單、全部嘗試的記錄，以及每一條還要通過的檢驗 |
| 規劃、繪製或重畫論文插圖 | 論證、圖背後的數據，以及期刊的欄寬 | 風格一致的向量圖、開頭就說出發現的圖題，以及需要跟著改的句子 |
| 同行評審、評估學位論文答辯準備度 | 論文、圖表，以及相關摘要或簡報 | 核心論點、證據位置、實質缺陷及待查事項 |
| 三院綜合評估 | 同一版稿件、核心論點狀態及可用證據 | 三位院長的定論與獨立分數、可得的等權平均及分歧紀錄 |
| 評審學術語言與表述有效性 | 特定版本的論文及其核心論點 | 有位置的問題診斷，以及具體的理解影響 |
| 用學科的概念寫作，或為其他學科建立表達庫 | 稿件；或學科名稱與研究對象 | 值得細讀的段落清單、逐段判斷與改寫的記錄，以及新舊版本的比較 |
| 為還沒有基準的學科建立基準 | 學科、研究對象與作品類型，不必提供題目或結果 | 該領域最偉大的作品、最嚴格的證明要求和常見陷阱，每一條都附來源和最有力的反對意見 |
| 核對原創性、比較修訂稿 | 核心論點和最接近的文獻，或兩個明確版本 | 既有成果與新增貢獻的對照，或用同一套標準比較修訂前後 |
| 核對投稿與發表狀態 | 作品編號與各版本的投稿或出版憑證 | 去重後的作品數、已核實狀態和待確認事項 |

在 Claude Code 裡，一行指令就能裝好全部六個 Skill 和 48 個角色，其中二十個是沒有評分權的問題發現研究員。

```text
/plugin install research-kingdom --marketplace CPYMSU/research-kingdom
```

這些角色啟動後都是獨立的 Agent，看不到您的筆記，也看不到先前的對話。完整評估至少要用六個，Skill 會先告訴您數量。[在 Claude Code 裡怎麼用](skills/research-kingdom/references/claude-code.md)列出每一步。

在 Codex 和其他環境裡，按名稱逐個安裝。

```sh
npx skills add CPYMSU/research-kingdom --skill research-kingdom --agent codex
```

配套的 Skill 用同樣的方法安裝，例如把名稱換成 `research-figures`。安裝 Skill 即包含專家 Agent 的角色指引。直接要求評估論文、學位論文、段落或作品組合，Skill 會按範圍分派 Agent，保留其實際答覆及來源位置。每位正式盲讀者另開全新工作階段。下載完整倉庫也可試用範例。[任務對照與記錄](skills/research-kingdom/references/agent-reviews.md)

### 學科自適應評估

同一份評審可分別報告通用科研質量、學科貢獻與機構或期刊準備度。`research_discipline` 先研究官方分類、專業規範及代表性成果，再提出 0–5 分的學科標準。科研議會核對外部基準案例，由使用者批准並凍結確切版本。 [校準流程](skills/research-kingdom/references/discipline-calibration.md) · [世界經濟學 5.2.5 草案](skills/research-kingdom/references/profiles/world-economy-5.2.5.md)

```sh
git clone https://github.com/CPYMSU/research-kingdom.git
cd research-kingdom
npx skills add . --skill research-kingdom --agent codex
```

在 Codex 開啟這個資料夾並開始新對話。可以直接輸入這段提示。

> 使用 $research-kingdom 審閱 examples/rain-garden-study.md。請原創性與證據 Agents 各自檢查最接近的既有研究和結果表，交付有引用位置的獨立解讀及待查事項。

在既有研究工作區安裝 Skill 後，可直接向獨立啟動的 Agent 提供套件內的角色指引，也可在 `.codex/agents/` 登記具名角色，或用 `claude_agents.py` 寫進 `~/.claude/agents/`。倉庫範例是合成資料。自己的未公開論文與評審紀錄可以保存在私人工作區。 [評審標準](skills/research-kingdom/references/rubric.md) · [學科指南](skills/research-kingdom/references/discipline-profiles.md)

重現有原始版本紀錄的語言評審時，可用下列指令核對該版本的計算與缺項。 [範本](skills/research-kingdom/assets/language-review) · [記錄格式](skills/research-kingdom/references/records.md)

```sh
python skills/research-kingdom/scripts/audit.py language /path/to/language-review
```

### 經濟學能力評分及科研治理

[六維評分模板](skills/research-kingdom/assets/evaluation/capacity-review.json) · [新版治理模板](skills/research-kingdom/assets/evaluation/capacity-portfolio.json)。綜合官職採 CRS，專業官職採 AQS 及事先確定的專項門檻；兩者均須正式核驗及作者批准。綜合國力按六個維度報告覆蓋率及全體上下界，不得把未評論文當作滿分。舊分數、舊任命保留原始記錄，不自動重排。

```sh
python skills/research-kingdom/scripts/research_capacity.py portfolio /private/current-portfolio.json
```

## Bonfire BIU API

在終端機建立自己的科研王國，並直接開啟 Bonfirework 專頁。

```sh
python skills/research-kingdom/scripts/biu_quickstart.py "我的科研王國" --open
```

已有 BIU 帳號可在終端機登入。新用戶加上 `--register` 即可在同一流程註冊。加上 `--rubric path/to/rubric.json` 可帶入自訂評估體系。專頁會檢查 BIU 登入狀態。 [快速通道與 API 規格](api/README.md)

## 一起改進

歡迎提出你的學科怎樣判定可靠的證據，也歡迎提交一份可公開的示例、學科評審標準或翻譯。若共同標準會漏掉本領域的重要貢獻，請附一個具體案例。 [參與貢獻](CONTRIBUTING.md)
