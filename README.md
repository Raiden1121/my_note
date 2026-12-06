# my_note

課程筆記以靜態 HTML 保存，並透過 GitHub Pages 發布。[開啟筆記目錄](https://raiden1121.github.io/my_note/)。

## 新增筆記

將 HTML 頁面放在對應的資料夾並推送到 `main`。GitHub Actions 會重新產生網站目錄，使用頁面的 `<title>` 顯示連結；沒有標題時顯示檔名。頁面用到的圖片等檔案，可放在筆記所在的內容資料夾。

本機預覽：

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build_site.py --write-source
python3 -m http.server 8000 --directory _site
```

開啟 `http://localhost:8000/`。`--write-source` 也會更新 repository 內的 `catalog.html`；網站部署時會自動重新產生目錄。
