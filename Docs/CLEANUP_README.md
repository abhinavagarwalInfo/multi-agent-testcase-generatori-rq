# Cleanup Scripts - Quick Start

## 🧹 What Are These Scripts?

Cross-platform cleanup scripts to prepare your project for sharing by removing:
- User uploaded files and generated exports
- Log files
- Python virtual environment
- Cache files
- (Optional) Node modules

## 📋 Quick Commands

### Unix/Mac/Linux
```bash
chmod +x cleanup.sh    # Make executable (first time only)
./cleanup.sh          # Basic cleanup
./cleanup.sh --all    # Full cleanup (includes node_modules)
```

### Windows
```cmd
cleanup.bat           # Basic cleanup
cleanup.bat --all     # Full cleanup (includes node_modules)
```

## ⚠️ Important Notes

1. **This is SAFE** - Only removes data/logs/cache, NOT source code
2. **You'll be asked to confirm** before anything is deleted
3. **After cleanup**, you'll need to reinstall dependencies
4. **Use before** sharing project or committing to Git

## 🔄 After Cleanup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Frontend (if --all was used):**
```bash
cd frontend
npm install
```

## 📁 What Gets Deleted

- ✅ `backend/data/uploads/` - Your uploaded test files
- ✅ `backend/data/exports/` - Generated Excel/CSV/ZIP files
- ✅ `backend/data/chroma_db/` - Vector database
- ✅ `backend/logs/` - All log files
- ✅ `backend/venv/` - Python virtual environment
- ✅ Python cache (`__pycache__`, `.pyc` files)
- ✅ `frontend/node_modules/` (with --all flag)

## 💾 Storage Savings

Typical cleanup reduces project from **~2.2 GB** to **~50 MB** (98% reduction)!

## 🛡️ Privacy & Security

Perfect for:
- Removing test data with sensitive information
- Preparing project for Git commit
- Sharing project with team members
- Creating clean project archives
- Reducing project size for transfer

## 📖 Full Documentation

See `UI_AND_CLEANUP_GUIDE.md` for complete documentation.
