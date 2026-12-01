# 科研王國 Research Kingdom

[English](README.md) · [試用範例](examples/README.md) · [參與貢獻](CONTRIBUTING.md)

**邀請全球研究者一起治理自己的科研王國。** 這是一套跨學科的 Codex Skill 和七個專家 Agents，用來審閱稿件、辨認研究的原創貢獻、追蹤投稿與分配研究責任。

核心問題與原創性各自評分。原創性要和最接近的文獻逐項對照，說清楚哪一步真正增加了知識。每個分數附理由與原文位置，缺少證據的項目標記 NE。資料、推導、圖表與引用的核驗進度也各自保留。

在自己的研究組合中，同一項研究使用一個 ID。投稿、審查、錄用、提前在線和正式見刊分開記錄。可以按研究內容和門檻提名候任，正式任命需要擁有者核准和相符的證據。研究團隊可以自訂職務名稱，也可以沿用國王、議會和各府的比喻。

採用郡關編制時，郡守與關隘守由中央直接管轄。十級郡守與九卿同級。五級關隘守落在同一品級序列，席次略低於九卿與十級郡守。

## 開始試用

```sh
git clone https://github.com/CPYMSU/research-kingdom.git
cd research-kingdom
```

在 Codex 開啟這個資料夾並開始新對話。可以直接輸入這段提示。

> 使用 $research-kingdom 審閱 examples/rain-garden-study.md。請原創性與證據 Agents 各自檢查最接近的既有研究和結果表，列出分數、引用位置與待核驗事項。

要在既有研究工作區使用，可將 `.agents/skills/research-kingdom/` 和需要的 `.codex/agents/` 設定放到對應目錄。倉庫範例是合成資料。自己的未公開論文與評審紀錄可以保存在私人工作區。 [評審標準](.agents/skills/research-kingdom/references/rubric.md) · [學科指南](.agents/skills/research-kingdom/references/discipline-profiles.md)

## Bonfire BIU API

在終端機建立自己的科研王國，並直接開啟 Bonfirework 專頁。

```sh
python .agents/skills/research-kingdom/scripts/biu_quickstart.py "我的科研王國" --open
```

已有 BIU 帳號可在終端機登入。新用戶加上 `--register` 即可在同一流程註冊。加上 `--rubric path/to/rubric.json` 可帶入自訂評估體系。專頁會檢查 BIU 登入狀態。 [快速通道與 API 規格](api/README.md)

## 一起改進

歡迎提出你的學科怎樣判定可靠的證據，也歡迎提交一份可公開的示例、學科評審標準或翻譯。若共同標準會漏掉本領域的重要貢獻，請附一個具體案例。 [參與貢獻](CONTRIBUTING.md)
