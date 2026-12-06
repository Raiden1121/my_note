# GitHub Pages 筆記目錄設計

## 目標

將 `Raiden1121/my_note` 發布為 GitHub Pages。開啟網站根網址或 `catalog.html` 時，可看到資料夾內的 HTML 筆記，按連結進入原頁面。日後新增 HTML 筆記並推送 `main` 後，網站目錄自動更新。

## 已選做法

每次推送由 GitHub Actions 執行 Python 標準函式庫產生 `_site/catalog.html`，複製公開內容，並透過 Pages artifact 部署。另一種瀏覽器即時呼叫 GitHub API 的方式已討論，使用者選擇部署時產生。

## 範圍與限制

- 列出所有非隱藏內容資料夾及根目錄的 `.html` 筆記；僅排除根目錄入口 `index.html`、目錄 `catalog.html` 與根目錄的工具、測試、文件資料夾。
- 發布內容資料夾的資源檔，以及根目錄常見的網頁資源檔。
- 用 HTML `<title>` 當顯示文字，缺少標題時用檔名；路徑需支援中文與巢狀資料夾。
- 根目錄以 `index.html` 導向 `catalog.html`；原筆記內容與路徑保持原樣。
- GitHub Pages 網站是公開的，來源為 repository 的 `main` 分支 GitHub Actions。
- 不加入前端框架或 Python 第三方套件。

## 驗收

本機產生的目錄連結要解析到輸出資料夾內的實際檔案；GitHub Actions 成功部署後，網站根網址、目錄與現有筆記頁面均可開啟。區分本機驗證與正式網址驗收。
