# 🎮 TableTopper - Visually Stunning Board Game Manager

A **beautiful, visually stunning** desktop board game session manager with immersive theming, shelf mode, table mode, and comprehensive game management.

## ✨ **New Visual Features:**

### 🖼️ **Shelf Mode**
- **Visual game library** - Browse your collection as beautiful box art covers in a grid
- **Expansion badges** - See at a glance which games have expansions
- **Toggle view** - Switch between visual shelf and compact list modes
- **Clickable covers** - Select games by clicking on their cover art
- **Immersive presentation** - Game art takes center stage

### 🎲 **Table Mode**
- **Fullscreen at-table view** - Distraction-free mode for active gameplay
- **Play timer** - Track session duration with start/pause/reset controls
- **Quick session logging** - Log sessions without leaving the game
- **Achievements glance** - See your progress at a glance
- **Large cover art** - Immersive game presentation
- **Easy exit** - Return to main app with one click

### 🎬 **Session Theater**
- **Beautiful session dialogs** - Start and end sessions with cover art and style
- **Quick start** - Begin playing with minimal friction
- **Satisfying summaries** - End sessions with a visual summary card
- **Auto-filled duration** - Duration from Table Mode timer pre-filled
- **Cover art integration** - Game artwork in every session flow

### 🎨 **Art Pipeline**
- **Auto-download covers** - Fetch BoardGameGeek cover images
- **Generate backgrounds** - Create beautiful blurred/darkened backgrounds from covers
- **Asset management** - Organized folder structure for all game assets
- **Fill missing art** - Utility script to ensure all games have artwork
- **Preserve theme colors** - Respects official box art color schemes

## 🚀 **Quick Start:**

### **Launch the Application**
```bash
# Activate virtual environment (recommended)
venv_312\Scripts\activate

# Start the application
python tabletopper_pyqt.py
```

### **Fill Missing Art (One-Time Setup)**
```bash
# Run the art pipeline to download covers and generate backgrounds
python art_pipeline.py

# Or for a specific game
python art_pipeline.py --game GAME_SLUG COVER_URL
```

## 📋 **Requirements:**
- **Python 3.12** (virtual environment in `venv_312/`)
- **PyQt6** - Modern Qt framework for Python
- **PyQt6-WebEngine** - For PDF viewing within the app
- **Pillow** - Image processing for art pipeline (backgrounds)
- **requests** - Cover art downloading

## 🎯 **Core Features:**

### **🎨 Dynamic Game Theming:**
- **Game-specific fonts** - Custom typography for each game
- **Cover art galleries** - Navigate through base game and expansion covers
- **Background images** - Immersive thematic backgrounds (auto-generated from covers)
- **Color palettes** - Custom gradients and text colors per game
- **Drop shadows** - Professional text effects that adapt to theme

### **📚 Shelf Mode (NEW):**
- **Visual grid library** - See your collection as beautiful box art
- **Smart layout** - Responsive grid adjusts to available space
- **Expansion indicators** - Red badges show expansion count
- **Quick toggle** - Switch between shelf and list views
- **Hover effects** - Interactive cover highlighting

### **🎲 Table Mode (NEW):**
- **Fullscreen gameplay view** - Maximized distraction-free experience
- **Built-in timer** - Track play duration with precision
- **Quick actions** - Log sessions without leaving the game
- **Achievement summary** - View unlock progress
- **Large cover display** - Immersive game presentation

### **🎬 Session Theater (NEW):**
- **Beautiful dialogs** - Session logging with game cover art
- **Quick start** - Begin sessions with minimal input
- **Rich summaries** - Session complete cards with all details
- **Timer integration** - Auto-fill duration from Table Mode
- **Visual feedback** - Satisfying session save confirmations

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
├── tabletopper_pyqt.py     # Main PyQt6 application
├── style_manager.py        # Game theming and styling
├── dialog_manager.py       # Dialog management
├── game_data_loader.py     # CSV import and data processing
├── art_pipeline.py         # Cover downloads & background generation (NEW)
├── shelf_widget.py         # Visual shelf/grid view (NEW)
├── table_mode.py           # Fullscreen at-table mode (NEW)
├── session_theater.py      # Beautiful session dialogs (NEW)
├── tabletopper.db          # SQLite database
├── .env                    # Environment variables (API keys)
├── venv_312/              # Python virtual environment
└── assets/                # Game assets and resources
    ├── fonts/             # Custom game fonts
    ├── cover_images/      # Game cover art (auto-downloaded)
    ├── background_images/ # Background images (auto-generated)
    └── References/        # Game reference documents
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

### **Database issues**
- Delete `tabletopper.db` and restart - will recreate with sample data
- Check console output for specific SQLite errors

## 🎯 **Getting Started:**

### **First Launch:**
1. **Launch**: `python tabletopper_pyqt.py`
2. **Fill missing art** (optional): Run `python art_pipeline.py` to download covers and generate backgrounds
3. **Select a game** from the shelf (or toggle to list view with the ☰ button)
4. **Explore the immersive theme** that applies when you select a game

### **Playing a Game:**
1. **Enter Table Mode** - Click the "🎲 Enter Table Mode" button in the header
2. **Start the timer** - Track your play duration
3. **Log the session** - Use "📝 Log Session" button when done
4. **Exit Table Mode** - Return to main app to see your session logged

### **Managing Your Collection:**
1. **Shelf view** - Browse covers visually (default)
2. **List view** - Toggle to compact list with the ☰ button
3. **Add games** - Use "Add New Game" dialog or import from BoardGameGeek CSV
4. **Session tracking** - View all logged sessions in the Sessions tab
5. **Achievements** - Track and unlock game-specific achievements
6. **Rules Chat** - Ask rules questions with AI (requires Grok API key)
7. **References** - View PDFs in-app (Rules and References tab)

## 🎨 **Art Pipeline Usage:**

### **Fill Missing Art for All Games:**
```bash
python art_pipeline.py
```
This will:
- Download missing cover images from BoardGameGeek
- Generate beautiful blurred/darkened backgrounds from covers
- Update database with asset paths
- Show progress for each game

### **Process a Single Game:**
```bash
python art_pipeline.py --game gloomhaven "https://cf.geekdo-images.com/cover.jpg"
```

### **Art Pipeline Features:**
- ✅ Auto-downloads BoardGameGeek cover images
- ✅ Generates backgrounds with Gaussian blur and darkening
- ✅ Preserves theme colors (no blanket color scrim)
- ✅ Skips existing assets (idempotent)
- ✅ Updates database automatically
- ✅ Supports .webp, .jpg, .png formats

---

## 🆕 **What's New in Visual Stunning Update:**

### **Shelf Mode**
Browse your collection as a visual grid of game covers instead of a plain list. Toggle between shelf and list views with one click.

### **Table Mode**
Fullscreen at-table view for active gameplay with timer, quick session logging, and achievements glance.

### **Session Theater**
Beautiful session start/end flows with game cover art and satisfying summary cards.

### **Art Pipeline**
Automated cover downloads and background generation to ensure every game looks stunning.

---

**🎮 TableTopper - Professional Board Game Session Management! 🎯**
