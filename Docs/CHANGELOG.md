# Changelog

All notable changes to the QA Test Case Generator project.

## [1.2.0] - 2026-02-11 (Major Update - Enterprise UI)

### 🐛 Critical Bug Fix

#### Module/Scenario Count Issue
- **Fixed:** Module count always showing 8 instead of actual count
- **Root Cause:** Hardcoded limits in feature extraction
- **Files Changed:**
  - `backend/app/agents/context_analyzer.py` (Line 253, 285)
- **Solution:**
  - Removed `features[:8]` limit
  - Removed `unique_features[:10]` limit
  - Now returns all extracted features
- **Impact:** Accurate feature/module counting from documents

### 🎨 Major UI/UX Overhaul - Enterprise Level

#### Complete Frontend Redesign
Transformed entire frontend with modern, professional design system.

**Design System Implemented:**
- CSS Custom Properties (Design Tokens)
- 6-level elevation system (shadows)
- Professional color palette
- 8-point spacing grid
- Systematic typography scale

**Visual Enhancements:**
- Glassmorphism header with backdrop blur
- Gradient text effects
- Smooth animations (fadeIn, slideDown, slideIn)
- Ripple effects on buttons
- Micro-interactions throughout
- Professional card designs
- Modern form styling

**Files Completely Redesigned:**
- `frontend/src/App.css` (450+ lines)
- `frontend/src/components/InputForm.css` (250+ lines)
- `frontend/src/components/ConfigurationPanel.css` (200+ lines)
- `frontend/src/components/ExportPanel.css` (200+ lines)
- `frontend/src/components/TestCaseList.css` (400+ lines)
- `frontend/src/index.css` (updated)

**Key Features:**
- **Responsive Design:** Mobile-first with breakpoints at 480px, 768px, 1024px
- **Animations:** Staggered card animations, hover effects, transitions
- **Accessibility:** Proper focus indicators, color contrast, keyboard navigation
- **Modern Effects:** Gradients, glassmorphism, elevation, ripples
- **Professional Details:** Custom scrollbars, selection styling, print styles

**Color Palette:**
- Primary Blue: #2563eb
- Accent Purple: #7c3aed
- Success Green: #10b981
- Warning Yellow: #f59e0b
- Error Red: #ef4444

**Component Improvements:**
- Stats Panel: Gradient stat cards with hover animations
- Input Form: Modern file upload, animated type selection
- Configuration: Smooth collapsible panel, styled controls
- Export Panel: Format-themed buttons (Excel=Green, CSV=Blue, BDD=Purple)
- Test Case Cards: Professional cards with badges, sections, hover effects

### 📊 Visual Impact

**Before:** Basic UI with simple styling  
**After:** Enterprise-grade interface with professional design

### 🎯 Benefits

- ✅ Professional, modern appearance
- ✅ Better user experience
- ✅ Improved readability
- ✅ Enhanced accessibility
- ✅ Consistent design language
- ✅ Smooth interactions
- ✅ Mobile-optimized

### 🔄 Breaking Changes
None - All changes are visual only. Functionality remains identical.

### 📝 Migration
No migration required. Simply update and enjoy the new UI!

---

## [1.1.1] - 2026-02-11 (Hotfix)

### 🐛 Critical Bug Fix

#### Pydantic Validation Error
- **Fixed:** `MAX_FILE_SIZE - Extra inputs are not permitted` validation error
- **Root Cause:** Setup scripts used wrong environment variable name
- **Solution:** 
  - Changed `MAX_FILE_SIZE` to `MAX_UPLOAD_SIZE` in setup scripts
  - Added `extra = "ignore"` to Settings Config class for flexibility
- **Impact:** Backend now starts successfully without validation errors

**Files Changed:**
- `backend/app/core/config.py` - Added `extra = "ignore"` to Config class
- `setup.sh` - Changed `MAX_FILE_SIZE` to `MAX_UPLOAD_SIZE`
- `setup.bat` - Changed `MAX_FILE_SIZE` to `MAX_UPLOAD_SIZE`

**Migration:** 
- Fresh installations: No action needed
- Existing installations: Edit `.env` file or re-run setup script

---

## [1.1.0] - 2026-02-11

### 🎉 Major Additions

#### Cross-Platform Support
- ✅ **Full Windows Support** - Complete compatibility with Windows 10/11
- ✅ **Full macOS Support** - Works on both Intel and Apple Silicon Macs
- ✅ **Full Linux Support** - Tested on Ubuntu, Debian, and Fedora

#### Automated Setup Scripts
- **setup.sh** - Automated setup for macOS/Linux
  - Checks all prerequisites
  - Creates Python virtual environment
  - Installs all dependencies
  - Downloads Ollama models
  - Creates directory structure
  - Generates .env configuration
  
- **setup.bat** - Automated setup for Windows
  - Same functionality as Unix script
  - Windows-specific commands and paths
  - Proper error handling for Windows

#### Convenience Run Scripts
- **run-backend.sh** / **run-backend.bat** - Start backend server
- **run-frontend.sh** / **run-frontend.bat** - Start frontend dev server
- Automatic virtual environment activation
- Ollama connectivity checks
- Helpful startup messages

### 📚 Documentation Enhancements

#### Architecture Guide (Multiple Formats)
- **Architecture_Guide.html** - Beautiful, styled HTML version
  - Professional formatting with syntax highlighting
  - Table of contents with anchor links
  - Responsive design for all devices
  - Print-friendly CSS
  - Color-coded diagrams and code blocks
  
- **Architecture_Guide.pdf** - PDF version for offline reading
  - Generated from HTML for consistency
  - Proper page breaks
  - High-quality rendering

#### Updated README.md
- Platform-specific installation instructions
- Collapsible sections for each OS
- Clear prerequisite verification commands
- Automated vs manual setup options
- Network access instructions
- Troubleshooting by platform

### 🐛 Bug Fixes

#### URL Processing
- **Fixed:** "Constructor parameter should be str" error
- **Added:** URL validation (must start with http:// or https://)
- **Added:** Better error messages for URL failures
- **Added:** Detailed logging for URL processing steps

#### Favicon Error
- **Fixed:** 404 error for /favicon.ico requests
- **Added:** Endpoint that returns 1x1 transparent PNG
- **Improved:** Cleaner backend logs

#### BDD Export (422 Error)
- **Fixed:** "422 Unprocessable Entity" error on BDD export
- **Added:** Simplified BDDExportRequest model
- **Removed:** Unnecessary format validation
- **Improved:** Frontend request body (only sends session_id)

### 🔧 Code Improvements

#### Backend

**New Files:**
- `backend/app/models/schemas.py` - Added BDDExportRequest model
- All setup and run scripts

**Modified Files:**
- `backend/app/main.py`
  - Added URL content validation
  - Added text content validation
  - Added favicon endpoint
  - Updated BDD export endpoint to use BDDExportRequest
  - Added debug session endpoint
  - Better logging throughout

- `backend/app/agents/document_processor.py`
  - Enhanced URL parameter validation
  - Added URL format checking (http:// or https://)
  - Better error messages
  - More detailed logging
  - Network error handling

- `backend/app/agents/orchestrator.py`
  - Added BDD conversion error logging with full stack traces
  - Log BDD feature count on success

- `backend/app/agents/bdd_converter.py`
  - Added detailed logging for each conversion step
  - Log grouped features count
  - Log individual feature file creation

#### Frontend

**Modified Files:**
- `frontend/src/services/api.js`
  - Simplified exportBDDFeatures to only send session_id
  
- `frontend/src/App.js`
  - Enhanced handleExportBDD with detailed console logging
  - Better error messages
  - Helpful toasts for debugging

### 📁 New Files Structure

```
qa-testcase-generator/
├── setup.sh                  # NEW: Mac/Linux setup
├── setup.bat                 # NEW: Windows setup
├── run-backend.sh            # NEW: Mac/Linux backend runner
├── run-backend.bat           # NEW: Windows backend runner
├── run-frontend.sh           # NEW: Mac/Linux frontend runner
├── run-frontend.bat          # NEW: Windows frontend runner
├── Architecture_Guide.html   # NEW: HTML architecture guide
├── Architecture_Guide.pdf    # NEW: PDF architecture guide
├── CHANGELOG.md              # NEW: This file
├── README.md                 # UPDATED: Cross-platform instructions
└── ...
```

### 🎯 Improvements by Category

#### Developer Experience
- One-command setup for all platforms
- Automatic prerequisite checking
- Clear error messages with solutions
- Convenience scripts for common tasks
- Comprehensive documentation

#### User Experience
- No more cryptic errors
- Better validation messages
- Faster BDD export (simplified request)
- Professional architecture documentation
- Platform-specific help

#### Code Quality
- Better error handling
- Comprehensive logging
- Input validation
- Type safety improvements
- Consistent error messages

### 🔄 Breaking Changes
None - All changes are backward compatible

### ⚠️ Migration Guide
No migration needed - simply replace files and run setup script for your platform.

### 📊 Platform-Specific Notes

#### Windows
- Use `setup.bat` instead of `setup.sh`
- Use backslashes `\` in paths
- Virtual environment: `venv\Scripts\activate`
- All scripts have `.bat` extension

#### macOS
- Homebrew recommended for dependencies
- Works on both Intel and Apple Silicon
- May need to allow app in Security settings

#### Linux
- Tested on Ubuntu 20.04+, Debian 11+, Fedora 35+
- May need `sudo` for some installations
- Ensure curl is installed for Ollama

### 🐞 Known Issues
None

### 🔮 Future Enhancements
- Docker Compose for one-command deployment
- Additional export formats (JSON, YAML)
- Web-based configuration UI
- Test case templates library
- Integration with test management tools

---

## [1.0.0] - 2026-02-10

### Initial Release

- Multi-agent system for test case generation
- Support for PDF, DOCX, Images, URLs, Text, Figma
- RAG-powered context analysis using ChromaDB
- Local LLM inference via Ollama
- Excel and CSV export
- BDD/Gherkin export feature
- React-based web interface
- FastAPI backend
- Comprehensive documentation

---

## Version History

- **1.2.0** (2026-02-11) - Enterprise UI overhaul + Fixed module count issue
- **1.1.1** (2026-02-11) - Hotfix: Pydantic validation error
- **1.1.0** (2026-02-11) - Cross-platform support, bug fixes, enhanced documentation
- **1.0.0** (2026-02-10) - Initial release

---

## How to Read This Changelog

- 🎉 **Major Additions** - New features and capabilities
- 🐛 **Bug Fixes** - Issues that were resolved
- 🔧 **Code Improvements** - Refactoring and enhancements
- 📚 **Documentation** - Updates to docs and guides
- ⚠️ **Breaking Changes** - Changes that require migration
- 🔮 **Future** - Planned enhancements

## Contributing

When adding changes to this changelog:
1. Add entries under appropriate version
2. Use semantic versioning (MAJOR.MINOR.PATCH)
3. Group changes by category
4. Include issue/PR references when applicable
5. Keep descriptions clear and concise
