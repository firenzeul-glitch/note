# LING'S NOTES 維護規則
- 文章：content/essays/<slug>.md。配圖（選配）放 assets/img/essays/<slug>.jpg，沒放就只顯示漸層。開頭 - **日期**／**摘要**／**類別**／**串起的書**；第一段是導言；「> K001 句子」＝重點想法（彩色細線＋粗體，不顯示編號）；「> 文字」＝放大的金句；「== 文字」＝結尾漸層框（換行保留）；最後一個「## 標題」下列影片「- 名稱：網址」。
- 內容：content/reading/<編號>.md，照 Ling 的心得格式（## 基本資訊／一句話總結／適合誰／心得／這本書改變了我什麼／重點筆記／書中的幾句話／相關連結）。沒寫的區塊不顯示；一句話總結「待補」會隱藏。
- 封面：assets/covers/<編號>.jpg；首頁插圖：assets/img/hero.jpg。
- 改完執行 `python3 build.py`，產生 docs/，一起 commit 推上 main。GitHub Pages 從 main 的 /docs 發布。
- 網站上的判斷都是 Ling 的：Claude 只整理格式，整理的重點要標註。
