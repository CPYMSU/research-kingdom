# Research Kingdom 5.2.0 · 從經濟學矛盾發現問題

品味學院的經濟學問題發現研究所現有四個研究室、二十個無評分權的角色。先讓八位研究員各自提出問題，再討論哪些值得做。原始提問、深入追問與取捨理由都保留在獨立研究機會報告裡。

- [四個標準案例與二十部代表作](https://github.com/CPYMSU/research-kingdom/blob/v5.2.0/skills/research-kingdom/references/question-atlas.md)保留四個原始問題的兩層問法，並從經濟學獎得主的二十部作品各提煉一題。每題附原作、獲獎資料及另列的延伸構想。
- [八種思想發現方法](https://github.com/CPYMSU/research-kingdom/blob/v5.2.0/skills/research-kingdom/references/question-discovery.md)先於六項盲測。可有理由地保留空結果，缺少會話則維持待完成。初審退稿、局部審查、學位論文仍要獨立交付研究機會報告。
- [經典理論延伸盲測](https://github.com/CPYMSU/research-kingdom/blob/v5.2.0/skills/research-kingdom/references/theory-frontier.md)給出已解決的經濟學問題及其條件，再要求研究員提出下一個可檢驗的問題。二十張匿名結果卡搭配四張封閉對照卡。照搬教學問題不算延伸。

## Use and compatibility

- Install the standalone Skill or the full plugin, then reload the host. Both distributions include the new roles. The plugin and repository agent copies cover 48 roles in total.
- Run `python scripts/guide.py route discovery` or `python scripts/guide.py route frontier` in the Skill directory. Use `route cases` for post-round discussion only.
- RK-QD/2 now requires `generate` and `pool` before `prepare`. Preserve all eight independent responses. Verify completed v1 reports in place. Finish in-progress v1 rounds on 5.1.0.
- RK-RD/1 retains reconstruction as a separate exercise. RK-TF/1 measures extensions, prior recognition and control errors separately. Scoring, writing diagnostics, academic attribution and editorial decisions remain independent of discovery.
- The host supplies isolated runs, transcripts, evidence checks and scholarly judgment. Automated tests use synthetic replies. Public cards cannot establish unseen creative performance or literature novelty.

Check both ZIP files and the standalone reading copy against `SHA256SUMS`. Inside the Skill folder the atlas also links to the operating guides.
