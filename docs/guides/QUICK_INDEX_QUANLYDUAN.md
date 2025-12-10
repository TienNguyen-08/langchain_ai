# Quick Guide: Index QuanLyDuAn Folder

## 🚀 Quick Start

### Option 1: Using LangGraph Studio (Easiest)

1. Start LangGraph Studio:
   ```bash
   langgraph dev
   ```

2. In the Input Panel:
   - **Messages**: `"Index folder"`
   - **Folder Path**: `./document/QuanLyDuAn`
   - Click **Submit**

3. Wait for: `✅ Successfully indexed X document(s)...`

### Option 2: Using Chat Message

Just type in chat:
```
Index folder ./document/QuanLyDuAn
```

### Option 3: Using Python Script

```bash
python test_index_quanlyduan.py
```

---

## ✅ Verify It Works

After indexing, test with:
- `"What is Le Bruder E&C?"`
- `"How many phases are in the PMP process?"`
- `"What is step [1-1] about?"`

---

## 📝 What Gets Indexed

- ✅ All `.md` files (Markdown)
- ✅ All `.docx` files (Word)
- ✅ All `.txt` files (Text)
- ✅ All `.pdf` files (PDF)
- ✅ All `.xlsx` / `.xls` files (Excel)

**Not indexed**: `.png`, `.svg`, `.xml`, `.mmd` (diagram files)

---

## ⚠️ Important Notes

- **In-Memory**: Indexed documents are lost when chatbot restarts
- **Re-index after restart**: You'll need to index again after restarting
- **Keyword Search**: Uses simple keyword matching (not semantic search)

---

For detailed instructions, see: `docs/guides/INDEX_QUANLYDUAN_FOLDER.md`

