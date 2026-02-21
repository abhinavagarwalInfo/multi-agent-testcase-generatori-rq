#!/bin/bash

###############################################################################
# Backend Export Endpoints Diagnostic
# Finds where your export/download endpoints are defined
###############################################################################

echo "🔍 Checking Backend Export Endpoints"
echo "====================================="
echo ""

cd backend 2>/dev/null || { echo "❌ Error: Run this from project root (where backend/ folder is)"; exit 1; }

echo "📁 Backend Structure:"
echo "--------------------"
echo "Routers:"
ls -1 app/routers/*.py 2>/dev/null | sed 's/^/  /'
echo ""
echo "Agents:"
ls -1 app/agents/*.py 2>/dev/null | sed 's/^/  /'
echo ""

echo "🔎 Searching for Export-Related Code:"
echo "-------------------------------------"
echo ""

echo "1. Export functions:"
grep -r "def export" app/ --include="*.py" 2>/dev/null | grep -v "__pycache__" | head -10
echo ""

echo "2. Download functions:"
grep -r "def download" app/ --include="*.py" 2>/dev/null | grep -v "__pycache__" | head -10
echo ""

echo "3. Router registrations in main.py:"
grep -E "include_router|APIRouter" app/main.py 2>/dev/null
echo ""

echo "4. Export-related routes:"
grep -r "@router\|@app" app/ --include="*.py" 2>/dev/null | grep -iE "export|download" | grep -v "__pycache__" | head -15
echo ""

echo "📋 Quick Checks:"
echo "---------------"

if [ -f "app/routers/export.py" ]; then
    echo "✅ export.py router exists"
    echo "   Routes defined:"
    grep -E "@router\.(get|post)" app/routers/export.py | sed 's/^/   /'
else
    echo "❌ export.py router NOT found"
fi
echo ""

if grep -q "export" app/main.py 2>/dev/null; then
    echo "✅ Export router registered in main.py"
else
    echo "❌ Export router NOT registered in main.py"
fi
echo ""

echo "🎯 Next Steps:"
echo "-------------"
echo "1. Start backend: cd backend && uvicorn app.main:app --reload"
echo "2. Open API docs: http://localhost:8000/docs"
echo "3. Look for these endpoints:"
echo "   - GET /api/v1/export/{session_id}/{format}"
echo "   - GET /api/v1/export/{session_id}/bdd"
echo "   - GET /api/v1/export/{session_id}/step-definitions"
echo "   - GET /api/v1/download/{filename}"
echo ""
echo "4. If endpoints are at DIFFERENT paths:"
echo "   → Update frontend/src/services/api.js to match"
echo ""
echo "5. If endpoints DON'T EXIST:"
echo "   → Add export router to backend (see FIX_404_EXPORT_ENDPOINTS.md)"
echo ""
