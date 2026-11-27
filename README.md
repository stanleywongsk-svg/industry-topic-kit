# 99 行業出帖靈感助手

今日出甚麼帖？填入自己的行業、客人及平台，先取得 10 條具體題目，再揀一條寫成帖文或短片口播稿。

這是一份送給讀者的免費內容工具，特別適合香港中小企、自僱人士及內容創作者。產品主題是「99 行業爆款 Topic」；題庫提供原創選題示例，沒有聲稱已經用流量數據驗證，也不保證觸及、查詢或銷售結果。

## 有甚麼可以用

- 可安裝的 `industry-topic-kit` skill。
- `COPY-PASTE.md`：不安裝也能使用的獨立指令。
- `references/industry-index.md`：99 個行業索引，每行業 5 條題目，共 495 條。
- `references/examples.md`：餐飲、髮型、裝修、寵物美容及服裝網店共 5 個完整示範，包含 10 題、揀題及起稿。

題庫以客人日常問題為主。選題會考慮用手機、自家產品及工作場景就能製作的內容，減少額外拍攝及準備。

## 最快試用：複製版

在這個 repository 開啟 `COPY-PASTE.md`，把文字框內整段貼進你慣用的 AI 對話，填寫末段資料。AI 先出題，你回覆題目編號後再起稿。

例如：

```text
行業／服務：髮型屋，剪髮及造型諮詢
主要產品：日常容易整理的髮型
目標客人：返工前不想花太多時間整頭髮的人
發佈平台：Instagram
內容目的：讓新客人了解諮詢過程
可用素材／製作限制：手機、假髮頭及工具，不拍客人樣貌
```

複製版不會自動取得完整題庫，但使用相同的選題流程。想用題庫示例，可以自行從相關行業段落複製到對話。

## 在 Codex 安裝 Skill

在支援 skill 安裝的 Codex 對話中輸入：

```text
請用 skill-installer 從 GitHub repository stanleywongsk-svg/industry-topic-kit 安裝 skill。repository 內路徑是 .，安裝名稱請用 industry-topic-kit。不要覆蓋已存在的同名 skill。
```

這個 repository 的 `SKILL.md` 位於根目錄，因此安裝時必須指定名稱，不能把 `.` 當成 skill 名稱。

安裝後在下一輪對話輸入：

```text
用 $industry-topic-kit 幫我諗 10 條內容題目。
我是做寵物美容的，客人是第一次帶狗狗去美容的主人。
想放在 Instagram，解答預約前的疑問。
可以拍工具及空間，但不拍客人的寵物。
```

維護者如已備有 Codex 的 skill-installer 腳本，也可以在該 skill 的資料夾執行：

```sh
python3 scripts/install-skill-from-github.py --repo stanleywongsk-svg/industry-topic-kit --path . --name industry-topic-kit
```

本項目以 Codex 安裝器檢查下載及檔案安裝流程；實際驗證範圍見 `VALIDATION.md`。其他 AI 工具請使用複製版，未經實測的原生 skill 安裝方式暫不列出。

## 每次會得到甚麼

每條題目包含題目、開場、內容重點及準備素材。選好後，預設寫一篇約 250–400 中文字的帖文；選口播則約 45–60 秒，時長只作估算。你可以指定其他長度、數量、語氣或語言。

行業沒有收錄也可以用。交代具體產品、客人及常見疑問，助手會以題庫外延伸方式構思。

這份工具只選題及起稿，沒有自動發佈、圖片生成、即時熱榜或帳戶操作。生成由你使用的 AI 工具完成，使用限制及費用按該工具安排；這個 repository 不要求輸入 API key。

## 維護與檢查

本項目沒有執行時套件或伺服器依賴。維護者可用 Python 3.9 或以上版本執行內容檢查：

```sh
python3 scripts/validate_content.py
```

檢查涵蓋 99 個行業、495 條題目、索引對應、跨行業完全重複題目及 5 個完整示範。行為試用的範圍和限制記錄在 `VALIDATION.md`。

作者：stanleywongsk-svg
