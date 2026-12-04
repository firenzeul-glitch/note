# LING'S NOTES 維護規則
- 文章：content/essays/<slug>.md（開頭 - **日期**／**摘要**／**串起的書**；「> K-001 標題」會顯示成鎖住的想法卡；結尾 ## 補充影片）。
- 內容：content/reading/<編號>.md，照 Ling 的心得格式（## 基本資訊／一句話總結／適合誰／心得／這本書改變了我什麼／重點筆記／書中的幾句話／相關連結）。沒寫的區塊不顯示；一句話總結「待補」會隱藏。
- 封面：assets/covers/<編號>.jpg；首頁插圖：assets/img/hero.jpg。
- 改完執行 `python3 build.py`，產生 docs/，一起 commit 推上 main。GitHub Pages 從 main 的 /docs 發布。
- 網站上的判斷都是 Ling 的：Claude 只整理格式，整理的重點要標註。
