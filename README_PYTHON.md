# 🎮 TableTopper - PyQt6 Desktop Application

A **beautiful, feature-rich** desktop board game session manager with dynamic theming and comprehensive game management.

## ✨ **Why Desktop PyQt6:**

- ✅ **Native desktop experience** - no browser required
- ✅ **Beautiful UI** with game-specific themes and styling
- ✅ **Fast and responsive** - direct system integration
- ✅ **Offline capable** - works without internet
- ✅ **Professional appearance** - custom fonts, gradients, shadows

## 🚀 **Quick Start:**

### **Launch the Application**
```bash
# Activate virtual environment (recommended)
venv_312\Scripts\activate

# Start the application
python tabletopper_pyqt.py
```

## 📋 **Requirements:**
- **Python 3.12** (virtual environment in `venv_312/`)
- **PyQt6** - Modern Qt framework for Python
- **PyQt6-WebEngine** - For PDF viewing within the app

## 🎯 **Features:**

### **🎨 Dynamic Game Theming:**
- **Game-specific fonts** - Custom typography for each game
- **Cover art galleries** - Navigate through base game and expansion covers
- **Background images** - Immersive thematic backgrounds
- **Color palettes** - Custom gradients and text colors per game
- **Drop shadows** - Professional text effects that adapt to theme

### **📊 Session Management:**
- **Session logging** - Track players, winners, scores, duration, notes
- **Session history** - View all past sessions for each game
- **Game statistics** - Comprehensive session tracking

### **🏆 Achievement System:**
- **Game-specific achievements** - Unlock progress milestones
- **Visual indicators** - Clear locked/unlocked status
- **Persistent tracking** - Achievements saved between sessions

### **🤖 AI-Powered Rules Chat:**
- **Grok 4 API integration** - Ask rule questions in natural language
- **Game-aware context** - AI knows which game you're asking about
- **Instant answers** - Get rule clarifications without leaving the app

### **📚 Rules and References:**
- **In-app PDF viewing** - View game manuals directly in the application
- **Smart navigation** - Previous/Next document navigation
- **Organized library** - Auto-sorted by game and document type
- **No external apps** - Everything within TableTopper

### **🎮 Game Collection:**
- **BoardGameGeek integration** - Import your collection via CSV
- **Expansion tracking** - Base games with expansion counts
- **Context menus** - Right-click to manage games
- **Smart organization** - Automatic categorization and theming

## 🗂️ **Project Structure:**
```
TableTopper/
├── tabletopper_pyqt.py     # Main PyQt6 application (895 lines)
├── style_manager.py        # Game theming and styling (336 lines)
├── dialog_manager.py       # All dialogs and forms (184 lines)
├── game_data_loader.py     # CSV import and data processing (118 lines)
├── tabletopper.db          # SQLite database
├── .env                    # Environment variables (API keys)
├── venv_312/              # Python virtual environment
└── assets/                # Game assets and resources
    ├── fonts/             # Custom game fonts
    │   ├── BirminghamBold.ttf
    │   └── ArnoPro-Bold.otf
    ├── cover_images/      # Game cover art
    │   ├── AHTCG1.webp   # Base game cover
    │   ├── AHTCG2.webp   # Expansion covers
    │   └── AHTCG3.webp
    ├── background_images/ # Game background images
    │   └── AHTCG_background.png
    └── References/        # Game reference documents
        ├── AHTCG1_Learn to Play.pdf
        ├── AHTCG2_Rules Reference.pdf
        ├── AHTCG3_The Path to Carcosa - Investigator Rules.pdf
        └── AHTCG4_The Path to Carcosa - Campaign Rules.pdf
```

## 🔧 **Setup & Configuration:**

### **Environment Setup:**
```bash
# The virtual environment is pre-configured
venv_312\Scripts\activate

# Required packages are already installed:
# - PyQt6 (GUI framework)
# - PyQt6-WebEngine (PDF viewing)
# - requests (API calls)
# - python-dotenv (environment variables)
```

### **Environment Variables (.env):**
```bash
# Grok API for AI-powered rules chat
GROK_API_KEY=xai-your_api_key_here
```

### **Database:**
- **SQLite** database (`tabletopper.db`) - no setup required
- **Game data** - Stores games, sessions, achievements
- **Styling data** - Game-specific themes, fonts, colors, images
- **Auto-initialized** - Creates tables on first run

## 🎮 **Featured Game: Arkham Horror: The Card Game**
Complete theming package included:
- **Custom fonts** - Birmingham Bold (titles) + Arno Pro Bold (content)
- **Cover art** - Base game + 2 expansion covers with navigation
- **Background** - Atmospheric game-themed background
- **Color scheme** - Dark gradient with light gray text (`#DCE1E2`)
- **References** - 4 PDF documents with in-app viewing

## 🎨 **Theming System:**
- **Database-driven** - All styling stored in SQLite
- **Per-game customization** - Fonts, colors, images, backgrounds
- **Asset management** - Organized folder structure for all game assets
- **Dynamic application** - Themes apply instantly when game selected
- **Automatic contrast adjustment** - Text colors are automatically adjusted at runtime to meet WCAG AA accessibility standards (4.5:1 contrast ratio), preserving brand colors and game aesthetics by:
  - First attempting to add semi-transparent scrims behind text
  - Adjusting color lightness/darkness while preserving the original hue
  - Only falling back to black/white as a last resort for very low contrast situations

## 📁 **Asset Organization:**
```
assets/
├── fonts/                 # Game-specific fonts (.ttf, .otf)
├── cover_images/          # Game covers (GAMEID1.webp, GAMEID2.webp, ...)
├── background_images/     # Background images (GAMEID_background.png)
└── References/           # PDF reference documents (GAMEID1_Title.pdf, ...)
```

## 🏗️ **Architecture:**
- **Modular design** - Separated concerns across 4 focused classes
- **StyleManager** - Handles all theming, fonts, colors, images
- **DialogManager** - Manages all forms and user dialogs  
- **GameDataLoader** - Handles CSV import and data processing
- **Main App** - Core UI and game logic (895 lines, down from 1389!)

## 🚨 **Troubleshooting:**

### **"QWebEngineSettings not available"**
- PDF viewing requires PyQt6-WebEngine package
- Run: `venv_312\Scripts\pip install PyQt6-WebEngine`

### **Missing fonts or images**
- Check `assets/` folder structure matches the examples above
- Font files must be `.ttf` or `.otf` format
- Images can be `.webp`, `.png`, `.jpg`, etc.

### **Text colors look different from database values**
- This is expected! TableTopper automatically adjusts text colors at runtime to ensure readability
- Brand colors and game aesthetics are preserved as much as possible
- Colors are adjusted to meet WCAG AA accessibility standards (4.5:1 contrast ratio)
- No need to manually fix colors in the database - the app handles this automatically

### **Database issues**
- Delete `tabletopper.db` and restart - will recreate with sample data
- Check console output for specific SQLite errors

## 🎯 **Getting Started:**
1. **Launch**: `python tabletopper_pyqt.py`
2. **Select a game** from the left panel
3. **Explore tabs** - Sessions, Rules Chat, Achievements, References
4. **Add sessions** using the "Log New Session" button
5. **Ask rules questions** in the Rules Chat tab
6. **View PDFs** in the Rules and References tab

---

**🎮 TableTopper - Professional Board Game Session Management! 🎯**
