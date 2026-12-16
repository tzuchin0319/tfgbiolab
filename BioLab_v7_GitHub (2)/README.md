# BioLab V0.7 — GitHub Pages + Actions

學生端沿用 V0.6 的 136 題、6 份試卷及原有作答介面、手寫、螢光筆、自動評分。已部署 Netlify 網站內另行發布的雲端題庫不包含於原始碼，須另行匯入。兩個網站的 localStorage 各自獨立，舊作答紀錄不會自動移轉。

## 初次部署（免費公開專案）

1. GitHub 建立 Public repository，名稱建議 `biolab`，預設分支 `main`。
2. 將本 ZIP 解壓後的**全部內容**推送至 repository 根目錄，包含隱藏資料夾 `.github/workflows`。推薦 GitHub Desktop 或下方終端機指令，不要漏傳 `.github`。
3. Settings → Pages → Build and deployment → Source 選 GitHub Actions。
4. Settings → Secrets and variables → Actions → Secrets → New repository secret：`GEMINI_API_KEY`，值使用原本金鑰。不要將金鑰填入前端、README 或普通 Variables。
5. 可選：同頁 Variables 建立 `GEMINI_MODEL` 和 `GEMINI_FALLBACK_MODELS`（逗號分隔）；不填會嘗試從 Gemini API 取得支援 generateContent 的 Flash 模型清單，最多五個。模型列出不代表有免費額度；請以 AI Studio 為準。
6. Actions → 部署網站／發布已審核試卷 → Run workflow，草稿 ID 留空。完成後由 Settings → Pages 開啟網站網址。

終端機：在空的 GitHub repository 建立後，於解壓目錄執行（替換 OWNER/REPO）：

```sh
git init -b main
git add .
git commit -m 'BioLab V0.7'
git remote add origin https://github.com/OWNER/REPO.git
git push -u origin main
```

若 repository 已有 README 或其他內容，請先 clone，再把本包內容複製進去，commit/push。GitHub 登入由 GitHub Desktop 或 GitHub CLI 等官方工具處理。

## 命題

網站管理員頁面提供 GitHub 連結。只有有 repository 寫入權限的 GitHub 帳號可以啟動 Actions。沒有 Netlify 管理密碼，也不需要在網站輸入 GitHub token。

1. 上傳可合法公開與重製的原始 PDF 至 `papers/`（15 MiB 以下）。**公開 repo 的檔案及 Actions artifacts 都可能被其他人看到，勿上傳私人或未取得重製授權的資料。**
2. Actions → AI 命題草稿 → Run workflow，輸入如 `papers/article.pdf`、題數、勾選授權確認。每次模型最多等待 180 秒；暫時性錯誤重試一次，失敗則切換下一個模型。401/403 停止並提示設定錯誤。
3. 在 Actions 執行頁看日誌。成功後下載 `biolab-draft` artifact（保留 7 天）。內含試題、詳解、頁面圖及 JSON。檢查原始圖表裁切、科學內容、答案及授權，AI 格式驗證不等於科學正確。
4. 複製執行頁網址 `/actions/runs/123456789` 的數字 Run ID。
5. Actions → 部署網站／發布已審核試卷 → Run workflow，填入 Run ID 並勾選審核確認。程式下載草稿、驗證、將題庫及資源 commit 至 main，然後部署 Pages。同一 Run ID 再發布不會新增重複試卷。

## 手動匯入

將試題與答案 PDF 上傳 `papers/`，Actions → 手動匯入草稿，填寫檔案路徑、名稱、分類、時間與答案（例如 AC,BCD），勾選授權。成功後按上述審核及發布流程。無需 Gemini。

## 限制

- 免費公開 repo 不提供草稿保密。正式發布前不會列入學生題庫，但 artifacts 和來源文件可能公開可見。
- Gemini API 及 GitHub 使用限制仍適用；沒有保證永遠免費、503 不會發生，請勿開啟付費計費若希望避免費用。
- GitHub Pages 沒有常駐後端；管理操作移到 GitHub Actions，學生端仍為靜態網站。下架需編輯 public/config.json 並提交，刪除相應資源；公開 Git 歷史仍可能保留。
- V0.6 Netlify Blobs 裡已另行發布的試卷需另外手動匯入。舊網站答題/筆記紀錄不自動移轉。
- GitHub Actions 真實部署及 Gemini 真實連線需要使用者帳號測試。
