#!/usr/bin/env python3
"""
TableTopper - PyQt6 Desktop Application
A fresh, reliable board game session manager with modern UI and all requested features.
"""
import sys
import os
import sqlite3
import json
import requests
import webbrowser

from dotenv import load_dotenv
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QTabWidget, QLabel, QLineEdit, QTextEdit, QPushButton, QTableWidget, QTableWidgetItem, QCheckBox, QScrollArea, QListWidgetItem, QMenu, QMessageBox, QHeaderView, QSizePolicy)
from PyQt6.QtGui import QPixmap, QFont, QColor, QIcon, QAction, QFontDatabase, QPainter, QPen, QFontMetrics
from PyQt6.QtCore import QUrl, Qt, QPoint, QSize

from PyQt6.QtWebEngineWidgets import QWebEngineView
from dialog_manager import DialogManager
from game_data_loader import GameDataLoader
from style_manager import StyleManager
from shelf_widget import ShelfView
from art_pipeline import ArtPipeline
from table_mode import TableModeWindow

try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    try:
        from PyQt6.QtWebEngineCore import QWebEngineSettings
        WEBENGINE_SETTINGS_AVAILABLE = True

    except ImportError:
        try:
            from PyQt6.QtWebEngineWidgets import QWebEngineSettings
            WEBENGINE_SETTINGS_AVAILABLE = True

        except ImportError:
            WEBENGINE_SETTINGS_AVAILABLE = False

    WEBENGINE_AVAILABLE = True

except ImportError as e:

    WEBENGINE_AVAILABLE = False
    WEBENGINE_SETTINGS_AVAILABLE = False

load_dotenv()

class DraggableTextBox(QLineEdit):
    """A draggable and resizable text box for PDF overlays."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.drag_position = QPoint()
        self.is_dragging = False
        self.resize_margin = 15  # Pixels from edge to enable resize
        self.is_resizing = False
        self.resize_start_pos = QPoint()
        self.resize_start_geometry = None
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.textChanged.connect(self.on_text_changed)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            pos = event.pos()
            rect = self.rect()
            if (pos.x() > rect.width() - self.resize_margin or
                pos.y() > rect.height() - self.resize_margin):
                self.is_resizing = True
                self.resize_start_pos = event.globalPosition().toPoint()
                self.resize_start_geometry = self.geometry()
                self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            else:
                self.is_dragging = True
                self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            if self.is_resizing:
                diff = event.globalPosition().toPoint() - self.resize_start_pos
                new_geometry = self.resize_start_geometry
                new_width = max(50, new_geometry.width() + diff.x())
                new_height = max(20, new_geometry.height() + diff.y())
                self.resize(new_width, new_height)
            elif self.is_dragging:
                self.move(event.globalPosition().toPoint() - self.drag_position)
        else:
            self.update_cursor_for_position(event.pos())
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.is_dragging or self.is_resizing:
                parent_app = self.get_parent_app()
                if parent_app and hasattr(parent_app, 'save_text_boxes'):
                    parent_app.save_text_boxes()
            self.is_dragging = False
            self.is_resizing = False
            self.setCursor(Qt.CursorShape.ArrowCursor)
        super().mouseReleaseEvent(event)

    def update_cursor_for_position(self, pos):
        rect = self.rect()
        if (pos.x() > rect.width() - self.resize_margin or
            pos.y() > rect.height() - self.resize_margin):
            self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        else:
            self.setCursor(Qt.CursorShape.OpenHandCursor)

    def enterEvent(self, event):
        if not (self.is_dragging or self.is_resizing):
            self.setCursor(Qt.CursorShape.OpenHandCursor)
        super().enterEvent(event)

    def leaveEvent(self, event):
        if not (self.is_dragging or self.is_resizing):
            self.setCursor(Qt.CursorShape.ArrowCursor)
        super().leaveEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Delete:
            self.delete_textbox()
        else:
            super().keyPressEvent(event)

    def show_context_menu(self, position):
        context_menu = QMenu(self)
        delete_action = QAction("Delete Text Box", self)
        delete_action.triggered.connect(self.delete_textbox)
        context_menu.addAction(delete_action)
        context_menu.exec(self.mapToGlobal(position))

    def delete_textbox(self):
        parent_app = self.parent()
        while parent_app and not hasattr(parent_app, 'progress_text_boxes'):
            parent_app = parent_app.parent()
        if parent_app and hasattr(parent_app, 'progress_text_boxes'):
            if self in parent_app.progress_text_boxes:
                parent_app.progress_text_boxes.remove(self)

                if hasattr(parent_app, 'save_text_boxes'):
                    parent_app.save_text_boxes()
        self.hide()
        self.deleteLater()

    def get_parent_app(self):
        parent_app = self.parent()
        while parent_app and not hasattr(parent_app, 'progress_text_boxes'):
            parent_app = parent_app.parent()
        return parent_app

    def on_text_changed(self):
        parent_app = self.get_parent_app()
        if parent_app and hasattr(parent_app, 'save_text_boxes'):
            parent_app.save_text_boxes()

class BorderedLabel(QLabel):
    """Custom QLabel that draws text with borders, background, and shadows."""
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.border_color = QColor(0, 0, 0, 0)  # Default transparent border (no border)
        self.border_thickness = 0  # Default 0px border (no border)
        self.main_color = QColor(255, 255, 255, 255)  # Default white text
        self.background_color = QColor(0, 0, 0, 0)  # Default transparent background
        self.shadow_color = QColor(0, 0, 0, 0)  # Default transparent shadow
        self.shadow_offset = 2  # Default 2px shadow offset
        self.padding = 10  # Default 10px padding
        self.border_radius = 5  # Default 5px border radius

    def setBorderProperties(self, border_color, main_color, border_thickness):
        self.border_color = QColor(border_color) if border_color else QColor(0, 0, 0, 0)  # Transparent if no border
        self.main_color = QColor(main_color) if main_color else QColor(255, 255, 255, 255)
        self.border_thickness = border_thickness if border_thickness else 0  # No border if not specified
        self.update()  # Trigger a repaint

    def setBackgroundColor(self, background_color):
        """Set the background color for the label."""
        if background_color and background_color.startswith('rgba('):
            # Parse rgba string manually since QColor doesn't handle alpha properly
            try:
                # Extract values from rgba(r, g, b, a)
                values = background_color.replace('rgba(', '').replace(')', '').split(',')
                r = int(float(values[0].strip()))
                g = int(float(values[1].strip()))
                b = int(float(values[2].strip()))
                a = int(float(values[3].strip()) * 255)  # Convert 0.0-1.0 to 0-255
                self.background_color = QColor(r, g, b, a)
            except (ValueError, IndexError):
                self.background_color = QColor(0, 0, 0, 0)
        else:
            self.background_color = QColor(background_color) if background_color else QColor(0, 0, 0, 0)
        self.update()  # Trigger a repaint

    def setShadowColor(self, shadow_color):
        """Set the shadow color for the label."""
        self.shadow_color = QColor(shadow_color) if shadow_color else QColor(0, 0, 0, 0)
        self.update()  # Trigger a repaint

    def setPadding(self, padding):
        """Set the padding for the label."""
        self.padding = padding if padding else 10
        self.update()  # Trigger a repaint

    def setBorderRadius(self, border_radius):
        """Set the border radius for the label."""
        self.border_radius = border_radius if border_radius else 5
        self.update()  # Trigger a repaint

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        text = self.text()
        if not text:
            return
        rect = self.rect()
        
        # Set the widget's font to the painter
        widget_font = self.font()
        painter.setFont(widget_font)
        
        # Draw background if specified (with padding and border radius)
        if self.background_color.alpha() > 0:
            # Draw background to fill the full widget area (like QLabel with stylesheet)
            painter.setPen(Qt.PenStyle.NoPen)  # No border on background
            painter.setBrush(self.background_color)
            painter.drawRoundedRect(rect, self.border_radius, self.border_radius)
            painter.setBrush(Qt.BrushStyle.NoBrush)  # Reset brush
        
        font_metrics = painter.fontMetrics()
        text_rect = font_metrics.boundingRect(text)
        
        # Get alignment flags
        alignment = self.alignment()
        
        # Create a text rectangle for drawing with padding
        text_draw_rect = rect.adjusted(self.padding, self.padding, -self.padding, -self.padding)
        
        # Determine text flags based on word wrap setting
        text_flags = alignment
        if self.wordWrap():
            text_flags |= Qt.TextFlag.TextWordWrap
        
        # Draw shadow effect if specified
        if self.shadow_color.alpha() > 0:
            painter.setPen(QPen(self.shadow_color))
            # Draw shadow with offset
            shadow_rect = text_draw_rect.translated(self.shadow_offset, self.shadow_offset)
            painter.drawText(shadow_rect, text_flags, text)
        
        # Draw border effect
        if self.border_thickness > 0:
            thickness = self.border_thickness
            painter.setPen(QPen(self.border_color))
            for dx in range(-thickness, thickness + 1):
                for dy in range(-thickness, thickness + 1):
                    if dx != 0 or dy != 0:
                        border_rect = text_draw_rect.translated(dx, dy)
                        painter.drawText(border_rect, text_flags, text)
        
        # Draw main text
        painter.setPen(QPen(self.main_color))
        painter.drawText(text_draw_rect, text_flags, text)
    
    def sizeHint(self):
        """Override sizeHint to properly calculate size based on text content."""
        if not self.text():
            return super().sizeHint()
        
        # Get the font metrics for the current font
        font_metrics = QFontMetrics(self.font())
        
        # For word-wrapped text, use the current widget width if available
        if self.wordWrap() and self.width() > 0:
            text_width = self.width() - (self.padding * 2)
            # Use a more accurate method for wrapped text height
            text_rect = font_metrics.boundingRect(0, 0, text_width, 0, Qt.TextFlag.TextWordWrap, self.text())
            # Add line spacing for multi-line text
            line_count = text_rect.height() // font_metrics.lineSpacing()
            if line_count > 1:
                # Add extra space for line spacing and prevent cutting off
                height = (line_count * font_metrics.lineSpacing()) + (self.padding * 2) + (self.shadow_offset * 2) + 5
            else:
                height = text_rect.height() + (self.padding * 2) + (self.shadow_offset * 2)
        else:
            text_rect = font_metrics.boundingRect(self.text())
            height = text_rect.height() + (self.padding * 2) + (self.shadow_offset * 2)
        
        # Calculate the required width
        width = text_rect.width() + (self.padding * 2) + (self.shadow_offset * 2)
        
        return QSize(width, height)
    
    def minimumSizeHint(self):
        """Override minimumSizeHint to ensure minimum size is respected."""
        return self.sizeHint()

class GameListItem(BorderedLabel):
    """A BorderedLabel that represents a game in the game list."""
    def __init__(self, game_name, expansion_count=0, parent=None):
        if expansion_count > 0:
            display_text = f"{game_name} (+{expansion_count} expansions)"
        else:
            display_text = game_name
        super().__init__(display_text, parent)
        self.game_name = game_name
        self.expansion_count = expansion_count
        self.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.setWordWrap(True)
        self.setFixedWidth(250)  # Set fixed width for word wrapping
        self.setMinimumHeight(40)  # Minimum height
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        self.setStyleSheet("""
            background-color: transparent;
            border: none;
            padding: 8px;
        """)
        # Set default text properties
        self.setBorderProperties(
            QColor(0, 0, 0, 0),  # No border by default
            QColor(55, 65, 81),  # Default text color #374151
            0  # No border thickness
        )
        self.setPadding(8)
        self.setBorderRadius(0)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
    
    def show_context_menu(self, position):
        """Show context menu for this game item."""
        menu = QMenu(self)
        delete_action = QAction("Delete Game", self)
        delete_action.triggered.connect(lambda: self.delete_game())
        menu.addAction(delete_action)
        menu.exec(self.mapToGlobal(position))
    
    def delete_game(self):
        """Delete this game."""
        parent_app = self.parent()
        while parent_app and not hasattr(parent_app, 'dialog_manager'):
            parent_app = parent_app.parent()
        if parent_app and hasattr(parent_app, 'dialog_manager'):
            parent_app.dialog_manager.show_delete_confirmation(self.game_name)
    
    def mousePressEvent(self, event):
        """Handle mouse click to select this game."""
        if event.button() == Qt.MouseButton.LeftButton:
            # Find the parent app and call select_game_by_name
            parent_app = self.parent()
            while parent_app and not hasattr(parent_app, 'select_game_by_name'):
                parent_app = parent_app.parent()
            if parent_app and hasattr(parent_app, 'select_game_by_name'):
                parent_app.select_game_by_name(self.game_name)
        super().mousePressEvent(event)
    
    def enterEvent(self, event):
        """Handle mouse hover."""
        self.setStyleSheet("""
            background-color: rgba(0, 0, 0, 0.1);
            border: none;
            padding: 8px;
        """)
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Handle mouse leave."""
        self.setStyleSheet("""
            background-color: transparent;
            border: none;
            padding: 8px;
        """)
        super().leaveEvent(event)

class TableTopperApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🎮 TableTopper")
        self.setGeometry(100, 100, 1400, 1000)
        self.setMinimumSize(1200, 800)
        self.conn = sqlite3.connect('tabletopper.db')
        self.init_game_styles_table()
        self.init_sessions_table()
        self.init_stylesheets()
        self.dialog_manager = DialogManager(self, self.conn, self.button_stylesheet)
        self.data_loader = GameDataLoader(self.conn)
        self.style_manager = StyleManager(self)
        self.art_pipeline = ArtPipeline(db_path='tabletopper.db')
        self.shelf_mode = True  # Default to shelf view
        self.table_mode_window = None  # Reference to table mode window
        self.init_ui()
        
        # Pre-initialize WebEngine to prevent minimize/restore cycle on first PDF load
        if WEBENGINE_AVAILABLE:
            try:
                # Create a temporary WebEngine view to trigger initialization
                temp_webengine = QWebEngineView()
                temp_webengine.setHtml("<html><body>Initializing...</body></html>")
                temp_webengine.loadFinished.connect(lambda: self._on_webengine_initialized(temp_webengine))
            except Exception as e:
                pass
        
        self.current_game = None
        self.current_cover_index = 0
        self.cover_art_paths = []
        self.load_games()
        # Apply default styling when app starts
        self.style_manager.apply_default_style()

    def init_stylesheets(self):
        self.button_stylesheet = """
            QPushButton {
                background-color: #6B7280;
                color: #FFFFFF;
                border: none;
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #4B5563;
            }
        """
        self.arrow_button_stylesheet = """
            QPushButton {
                background-color: #6B7280;
                color: #FFFFFF;
                border: none;
                border-radius: 20px;
                font-size: 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4B5563;
            }
            QPushButton:disabled {
                background-color: #9CA3AF;
                color: #6B7280;
            }
        """

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        self.create_header(main_layout)
        content_layout = QHBoxLayout()
        main_layout.addLayout(content_layout)
        self.create_sidebar(content_layout)
        self.create_tabs(content_layout)
        self.create_background_label(central_widget)

    def create_header(self, main_layout):
        header = QHBoxLayout()
        # Create main title with database styling if available, otherwise use defaults
        if hasattr(self, 'current_style_dict') and self.current_style_dict and self.current_style_dict.get('title_border_color'):
            self.main_title = self.create_title_with_borders(
                "TableTopper - Board Game Manager",
                self.current_style_dict,
                24  # Default font size fallback
            )
        else:
            self.main_title = self.create_title_with_borders(
                "TableTopper - Board Game Manager",
                {},  # Empty dict - will get styled later by StyleManager
                24   # Default font size fallback
            )
        self.main_title.setObjectName("main_title")
        # Set main title to be left-aligned horizontally, middle-aligned vertically
        self.main_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.addWidget(self.main_title, 1)
        
        # Add Table Mode button
        self.table_mode_btn = QPushButton("🎲 Enter Table Mode")
        self.table_mode_btn.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        self.table_mode_btn.setStyleSheet("""
            QPushButton {
                background-color: #10b981;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
            QPushButton:disabled {
                background-color: #6B7280;
                color: #9CA3AF;
            }
        """)
        self.table_mode_btn.clicked.connect(self.enter_table_mode)
        self.table_mode_btn.setEnabled(False)  # Disabled until game selected
        header.addWidget(self.table_mode_btn)
        
        main_layout.addLayout(header)


    def create_sidebar(self, content_layout):
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setSpacing(0)
        
        # Header with title and toggle button
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        game_list_header = BorderedLabel("Game Shelf")
        game_list_header.setFixedHeight(40)
        game_list_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        game_list_header.setStyleSheet("""
            background-color: #F3F4F6;
            border: 1px solid #E5E7EB;
            border-bottom: none;
        """)
        game_list_header.setBorderProperties(
            QColor(0, 0, 0, 0),
            QColor(55, 65, 81),
            0
        )
        game_list_header.setPadding(10)
        game_list_header.setBorderRadius(0)
        header_layout.addWidget(game_list_header, 1)
        
        # Toggle button for shelf/list view
        self.view_toggle_btn = QPushButton("☰")
        self.view_toggle_btn.setFixedSize(40, 40)
        self.view_toggle_btn.setToolTip("Toggle between Shelf and List view")
        self.view_toggle_btn.setStyleSheet("""
            QPushButton {
                background-color: #6B7280;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4B5563;
            }
        """)
        self.view_toggle_btn.clicked.connect(self.toggle_view_mode)
        header_layout.addWidget(self.view_toggle_btn)
        
        sidebar_layout.addLayout(header_layout)
        self.game_list_header = game_list_header
        
        # Create shelf view (visual grid)
        self.shelf_view = ShelfView()
        self.shelf_view.setMaximumWidth(500)
        self.shelf_view.setMinimumWidth(500)
        self.shelf_view.game_selected.connect(self.select_game_by_name)
        
        # Create traditional list view scroll area
        self.game_list_scroll = QScrollArea()
        self.game_list_scroll.setMaximumWidth(250)
        self.game_list_scroll.setStyleSheet("background-color: #F3F4F6; border: 1px solid #E5E7EB; border-top: none;")
        self.game_list_scroll.setWidgetResizable(True)
        self.game_list_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.game_list_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        self.game_list_container = QWidget()
        self.game_list_layout = QVBoxLayout(self.game_list_container)
        self.game_list_layout.setContentsMargins(0, 0, 0, 0)
        self.game_list_layout.setSpacing(0)
        self.game_list_layout.addStretch()
        
        self.game_list_scroll.setWidget(self.game_list_container)
        
        # Add both views to sidebar
        sidebar_layout.addWidget(self.shelf_view)
        sidebar_layout.addWidget(self.game_list_scroll)
        
        # Initially show shelf view
        self.game_list_scroll.hide()
        
        self.game_list_items = []
        content_layout.addLayout(sidebar_layout)

    def create_tabs(self, content_layout):
        self.tabs = QTabWidget()
        # Allow the tab widget to expand vertically
        self.tabs.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #E5E7EB;
                background: white;
            }
            QTabBar::tab {
                background: #F3F4F6;
                padding: 10px;
            }
            QTabBar::tab:selected {
                background: white;
            }
        """)
        content_layout.addWidget(self.tabs)
        self.tabs.currentChanged.connect(self.on_tab_changed)
        self.create_game_info_tab()
        self.create_sessions_tab()
        self.create_achievements_tab()
        self.create_rules_refs_tab()
        self.create_chat_tab()

    def create_game_info_tab(self):
        self.info_tab = QWidget()
        # Allow the tab widget to expand vertically
        self.info_tab.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        info_layout = QVBoxLayout(self.info_tab)
        info_layout.setSpacing(10)
        # Allow the layout to expand vertically
        info_layout.setSizeConstraint(QVBoxLayout.SizeConstraint.SetNoConstraint)
        self.create_game_details_section(info_layout)
        self.create_cover_art_section(info_layout)
        self.add_remaining_game_details(info_layout)
        # Removed addStretch() to allow labels to expand
        info_layout.setContentsMargins(20, 20, 20, 20)
        info_layout.setSpacing(15)
        
        # Force the labels to update their size hints
        self.desc_label.updateGeometry()
        self.theme_label.updateGeometry()
        self.expansions_label.updateGeometry()
        
        self.tabs.addTab(self.info_tab, "Game Info")

    def create_cover_art_section(self, info_layout):
        self.cover_label = QLabel("Select a game")
        self.cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cover_label.setFixedHeight(450)
        # Set size policy to allow horizontal expansion
        self.cover_label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        # Disable scaled contents since we're manually scaling the pixmap
        self.cover_label.setScaledContents(False)
        cover_nav_layout = QHBoxLayout()
        cover_nav_layout.setContentsMargins(20, 0, 0, 0)
        cover_nav_layout.addWidget(self.cover_label)
        cover_nav_layout.addStretch()
        nav_layout = QHBoxLayout()
        nav_layout.setContentsMargins(20, 0, 0, 0)
        self.nav_container = QWidget()
        self.nav_container.setStyleSheet("background-color: transparent;")
        nav_container_layout = QHBoxLayout(self.nav_container)
        nav_container_layout.setContentsMargins(0, 0, 0, 0)
        nav_container_layout.addStretch()
        self.nav_prev_btn = QPushButton("←")
        self.nav_prev_btn.setFixedSize(40, 40)
        self.nav_prev_btn.setStyleSheet(self.arrow_button_stylesheet)
        self.nav_prev_btn.clicked.connect(self.show_previous_cover)
        self.nav_prev_btn.setEnabled(False)
        self.cover_counter_label = BorderedLabel("0 / 0")
        self.cover_counter_label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.cover_counter_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cover_counter_label.setStyleSheet("color: #6B7280; font-size: 14px;")
        self.nav_next_btn = QPushButton("→")
        self.nav_next_btn.setFixedSize(40, 40)
        self.nav_next_btn.setStyleSheet(self.arrow_button_stylesheet)
        self.nav_next_btn.clicked.connect(self.show_next_cover)
        self.nav_next_btn.setEnabled(False)
        nav_container_layout.addWidget(self.nav_prev_btn)
        nav_container_layout.addSpacing(20)
        nav_container_layout.addWidget(self.cover_counter_label)
        nav_container_layout.addSpacing(20)
        nav_container_layout.addWidget(self.nav_next_btn)
        nav_container_layout.addStretch()
        nav_layout.addWidget(self.nav_container)
        nav_layout.addStretch()
        info_layout.addLayout(cover_nav_layout)
        info_layout.addLayout(nav_layout)

    def create_game_details_section(self, info_layout):
        if hasattr(self, 'current_style_dict') and self.current_style_dict and self.current_style_dict.get('title_border_color'):
            title_label = self.create_title_with_borders(
                "Select a game",
                self.current_style_dict,
                28
            )
        else:
            title_label = BorderedLabel("Select a game")
        # Let database styling take over - no hardcoded styling
        info_layout.addWidget(title_label)
        self.title_label = title_label
        self.desc_label = BorderedLabel()
        self.desc_label.setWordWrap(True)
        self.desc_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.theme_label = BorderedLabel()
        self.theme_label.setWordWrap(True)
        self.theme_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.expansions_label = BorderedLabel()
        self.expansions_label.setWordWrap(True)
        self.expansions_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)

    def add_remaining_game_details(self, info_layout):
        info_layout.addWidget(self.desc_label, 1)  # Stretch factor 1 to allow expansion
        info_layout.addWidget(self.theme_label, 1)  # Stretch factor 1 to allow expansion
        info_layout.addWidget(self.expansions_label, 1)  # Stretch factor 1 to allow expansion

    def create_sessions_tab(self):
        """Create the Sessions tab with table and controls."""
        self.sessions_tab = QWidget()
        self.sessions_tab.setStyleSheet("QWidget { background-color: transparent; }")
        sessions_layout = QVBoxLayout(self.sessions_tab)
        self.sessions_table = QTableWidget(0, 6)
        self.sessions_table.setHorizontalHeaderLabels(['Date', 'Players', 'Duration', 'Plays', 'Incomplete', 'Comments'])
        self.sessions_table.setFont(QFont('Segoe UI', 12))  # Set default font
        self.sessions_table.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.sessions_table.setWordWrap(True)
        header = self.sessions_table.horizontalHeader()
        for i in range(5):
            header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.sessions_table.verticalHeader().setDefaultSectionSize(-1)
        self.sessions_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        #self.sessions_table.verticalHeader().setMaximumSectionSize(50)  # Cap row height
        self.sessions_table.setStyleSheet("""
            QTableWidget {
                background-color: transparent;
                gridline-color: #333333;
                color: #333333;
                border-radius: 5px;
                padding: 5px;
            }
            QTableWidget::item {
                background-color: transparent;
                color: #333333;
                padding: 0px;
                margin: 0px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: rgba(51, 51, 51, 0.1);
                color: #333333;
            }
            QHeaderView::section {
                background-color: transparent;
                color: #333333;
                border: 1px solid #333333;
                padding: 8px;
            }
        """)
        self.sessions_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.sessions_table.customContextMenuRequested.connect(self.show_sessions_context_menu)
        sessions_layout.addWidget(self.sessions_table)
        add_session_btn = QPushButton("Log New Session")
        add_session_btn.setStyleSheet(self.button_stylesheet)
        add_session_btn.clicked.connect(self.log_session)
        sessions_layout.addWidget(add_session_btn)
        self.tabs.addTab(self.sessions_tab, "Sessions")

    def show_sessions_context_menu(self, position):
        if self.sessions_table.itemAt(position):
            context_menu = QMenu(self)
            edit_action = QAction("Edit Session", self)
            edit_action.triggered.connect(self.edit_selected_session)
            context_menu.addAction(edit_action)
            delete_action = QAction("Delete Session", self)
            delete_action.triggered.connect(self.delete_selected_session)
            context_menu.addAction(delete_action)
            context_menu.exec(self.sessions_table.mapToGlobal(position))

    def delete_selected_session(self):
        current_row = self.sessions_table.currentRow()
        if current_row < 0:
            return
        date_item = self.sessions_table.item(current_row, 0)
        if not date_item:
            return
        session_id = date_item.data(Qt.ItemDataRole.UserRole)
        if not session_id:
            QMessageBox.critical(self, "Error", "Could not identify session to delete.")
            return
        reply = QMessageBox.question(self, "Delete Session",
                                    f"Are you sure you want to delete the session from {date_item.text()}?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                    QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                cursor = self.conn.cursor()
                cursor.execute("DELETE FROM sessions WHERE id = ?", (session_id,))
                if cursor.rowcount > 0:
                    self.conn.commit()
                    self.sessions_table.removeRow(current_row)
                    QMessageBox.information(self, "Session Deleted", "Session deleted successfully!")
                else:
                    QMessageBox.warning(self, "Warning", "Session not found in database.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete session: {str(e)}")

    def edit_selected_session(self):
        current_row = self.sessions_table.currentRow()
        if current_row < 0:
            return
        date_item = self.sessions_table.item(current_row, 0)
        players_item = self.sessions_table.item(current_row, 1)
        duration_item = self.sessions_table.item(current_row, 2)
        plays_item = self.sessions_table.item(current_row, 3)
        incomplete_item = self.sessions_table.item(current_row, 4)
        comments_item = self.sessions_table.item(current_row, 5)
        if not date_item:
            return
        session_id = date_item.data(Qt.ItemDataRole.UserRole)
        if not session_id:
            QMessageBox.critical(self, "Error", "Could not identify session to edit.")
            return
        self.dialog_manager.show_edit_session_dialog(
            self.current_game,
            session_id,
            date_item.text(),
            players_item.text() if players_item else "",
            duration_item.text() if duration_item else "",
            int(plays_item.text()) if plays_item and plays_item.text().isdigit() else 1,
            incomplete_item.text() == "Y" if incomplete_item else False,
            comments_item.text() if comments_item else ""
        )

    def create_achievements_tab(self):
        self.achievements_tab = QWidget()
        self.achievements_tab.setStyleSheet("QWidget { background-color: transparent; }")
        achievements_layout = QVBoxLayout(self.achievements_tab)
        self.achievements_list = QVBoxLayout()
        self.achievements_list.setSpacing(5)
        achievements_widget = QWidget()
        achievements_widget.setStyleSheet("QWidget { background-color: transparent; }")
        achievements_widget.setLayout(self.achievements_list)
        scroll = QScrollArea()
        scroll.setWidget(achievements_widget)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background-color: transparent; border: none; }")
        achievements_layout.addWidget(scroll)
        self.tabs.addTab(self.achievements_tab, "Achievements")

    def create_chat_tab(self):
        self.chat_tab = QWidget()
        chat_layout = QVBoxLayout(self.chat_tab)
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet("background-color: transparent; border: 1px solid #E5E7EB; color: #333333;")
        chat_layout.addWidget(self.chat_display)
        self.chat_input = QLineEdit()
        self.chat_input.setStyleSheet("border: 1px solid #E5E7EB; padding: 8px; color: #333333; background-color: transparent;")
        self.chat_input.returnPressed.connect(self.send_chat)
        chat_layout.addWidget(self.chat_input)
        send_btn = QPushButton("Send")
        send_btn.clicked.connect(self.send_chat)
        send_btn.setStyleSheet(self.button_stylesheet)
        chat_layout.addWidget(send_btn)
        self.tabs.addTab(self.chat_tab, "Rules Chat")

    def create_rules_refs_tab(self):
        self.rules_refs_tab = QWidget()
        rules_refs_layout = QVBoxLayout(self.rules_refs_tab)
        self.references_list = QListWidget()
        self.references_list.setStyleSheet("""
            QListWidget {
                background-color: transparent;
                color: #333333;
                border: 1px solid #E5E7EB;
            }
            QListWidget::item {
                background-color: transparent;
                color: #333333;
                padding: 8px;
            }
            QListWidget::item:selected {
                background-color: rgba(51, 51, 51, 0.1);
                color: #333333;
            }
        """)
        self.references_list.itemClicked.connect(self.load_reference_pdf)  # Connect signal once
        rules_refs_layout.addWidget(self.references_list)
        pdf_nav_layout = QHBoxLayout()
        pdf_nav_layout.setContentsMargins(20, 10, 20, 10)
        self.pdf_prev_btn = QPushButton("←")
        self.pdf_prev_btn.setFixedSize(40, 40)
        self.pdf_prev_btn.setStyleSheet(self.arrow_button_stylesheet)
        self.pdf_prev_btn.clicked.connect(self.show_previous_reference)
        self.pdf_prev_btn.setVisible(False)
        self.back_to_list_btn = QPushButton("Back to List")
        self.back_to_list_btn.setStyleSheet(self.button_stylesheet)
        self.back_to_list_btn.clicked.connect(self.show_references_list)
        self.back_to_list_btn.setVisible(False)
        self.pdf_next_btn = QPushButton("→")
        self.pdf_next_btn.setFixedSize(40, 40)
        self.pdf_next_btn.setStyleSheet(self.arrow_button_stylesheet)
        self.pdf_next_btn.clicked.connect(self.show_next_reference)
        self.pdf_next_btn.setVisible(False)
        pdf_nav_layout.addWidget(self.pdf_prev_btn)
        pdf_nav_layout.addStretch()
        pdf_nav_layout.addWidget(self.back_to_list_btn)
        pdf_nav_layout.addStretch()
        pdf_nav_layout.addWidget(self.pdf_next_btn)
        rules_refs_layout.addLayout(pdf_nav_layout)
        # Create WebEngine view upfront but keep it hidden
        if WEBENGINE_AVAILABLE:
            self.pdf_viewer = QWebEngineView()
            self.pdf_viewer.setStyleSheet("background-color: transparent; border: 1px solid #E5E7EB;")
            
            if WEBENGINE_SETTINGS_AVAILABLE:
                try:
                    from PyQt6.QtWebEngineCore import QWebEngineSettings
                except ImportError:
                    from PyQt6.QtWebEngineWidgets import QWebEngineSettings
                settings = self.pdf_viewer.settings()
                settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, True)
                settings.setAttribute(QWebEngineSettings.WebAttribute.PdfViewerEnabled, True)
                settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
                settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
                settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
            
            # Add to layout but keep hidden initially
            rules_refs_layout.addWidget(self.pdf_viewer)
            # Prime WebEngine with about:blank to prevent minimize/restore cycle
            self.pdf_viewer.setUrl(QUrl("about:blank"))
            self.pdf_viewer.hide()
            self.pdf_viewer_created = True
        else:
            # Fallback placeholder
            self.pdf_viewer = QLabel("Select a reference from the list above to view")
            self.pdf_viewer.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.pdf_viewer.setStyleSheet("color: #333333; background-color: transparent; border: 1px solid #E5E7EB; padding: 20px;")
            rules_refs_layout.addWidget(self.pdf_viewer)
            self.pdf_viewer_created = False
        self.current_reference_index = -1
        self.reference_items = []
        self.tabs.addTab(self.rules_refs_tab, "Rules and References")



    def create_background_label(self, central_widget):
        self.background_label = QLabel(central_widget)
        self.background_label.setGeometry(0, 0, 1400, 900)
        self.background_label.setScaledContents(True)
        self.background_label.lower()

    def init_game_styles_table(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS game_styles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                game_id TEXT NOT NULL,
                primary_color TEXT,
                secondary_color TEXT,
                accent_color TEXT,
                background_color TEXT,
                text_color TEXT,
                font_family TEXT,
                font_size INTEGER DEFAULT 12,
                layout_type TEXT DEFAULT 'standard',
                custom_tabs TEXT,
                cover_image_path TEXT,
                background_image_path TEXT,
                title_font_path TEXT,
                content_font_path TEXT,
                -- Game List Header Text Styling
                game_list_header_font_path TEXT,
                game_list_header_font_size INTEGER DEFAULT 14,
                game_list_header_font_color TEXT,
                game_list_header_shadow_color TEXT,
                game_list_header_shadow_thickness INTEGER DEFAULT 0,
                game_list_header_border_color TEXT,
                game_list_header_border_thickness INTEGER DEFAULT 0,
                game_list_header_text_backing_color TEXT,
                -- Game List Item Text Styling
                game_list_item_font_path TEXT,
                game_list_item_font_size INTEGER DEFAULT 12,
                game_list_item_font_color TEXT,
                game_list_item_shadow_color TEXT,
                game_list_item_shadow_thickness INTEGER DEFAULT 0,
                game_list_item_border_color TEXT,
                game_list_item_border_thickness INTEGER DEFAULT 0,
                game_list_item_text_backing_color TEXT,
                -- Tab Text Styling
                tab_font_path TEXT,
                tab_font_size INTEGER DEFAULT 12,
                tab_font_color TEXT,
                tab_shadow_color TEXT,
                tab_shadow_thickness INTEGER DEFAULT 0,
                tab_border_color TEXT,
                tab_border_thickness INTEGER DEFAULT 0,
                tab_text_backing_color TEXT,
                -- Title Case Control
                title_case TEXT DEFAULT 'normal',
                FOREIGN KEY (game_id) REFERENCES games (slug)
            )
        """)
        self.conn.commit()
        
        # Add new columns for existing databases (migration)
        self.migrate_game_styles_table()
        
        os.makedirs('assets', exist_ok=True)
        os.makedirs('assets/cover_images', exist_ok=True)
        os.makedirs('assets/background_images', exist_ok=True)
        os.makedirs('assets/fonts', exist_ok=True)

    def migrate_game_styles_table(self):
        """Add new text styling columns to existing game_styles table."""
        cursor = self.conn.cursor()
        
        # List of new columns to add
        new_columns = [
            ('game_list_header_font_path', 'TEXT'),
            ('game_list_header_font_size', 'INTEGER DEFAULT 14'),
            ('game_list_header_font_color', 'TEXT'),
            ('game_list_header_shadow_color', 'TEXT'),
            ('game_list_header_shadow_thickness', 'INTEGER DEFAULT 0'),
            ('game_list_header_border_color', 'TEXT'),
            ('game_list_header_border_thickness', 'INTEGER DEFAULT 0'),
            ('game_list_header_text_backing_color', 'TEXT'),
            ('game_list_item_font_path', 'TEXT'),
            ('game_list_item_font_size', 'INTEGER DEFAULT 12'),
            ('game_list_item_font_color', 'TEXT'),
            ('game_list_item_shadow_color', 'TEXT'),
            ('game_list_item_shadow_thickness', 'INTEGER DEFAULT 0'),
            ('game_list_item_border_color', 'TEXT'),
            ('game_list_item_border_thickness', 'INTEGER DEFAULT 0'),
            ('game_list_item_text_backing_color', 'TEXT'),
            ('tab_font_path', 'TEXT'),
            ('tab_font_size', 'INTEGER DEFAULT 12'),
            ('tab_font_color', 'TEXT'),
            ('tab_shadow_color', 'TEXT'),
            ('tab_shadow_thickness', 'INTEGER DEFAULT 0'),
            ('tab_border_color', 'TEXT'),
            ('tab_border_thickness', 'INTEGER DEFAULT 0'),
            ('tab_text_backing_color', 'TEXT'),
            ('title_case', 'TEXT DEFAULT \'normal\'')
        ]
        
        # Get existing columns
        cursor.execute("PRAGMA table_info(game_styles)")
        existing_columns = [col[1] for col in cursor.fetchall()]
        
        # Add missing columns
        for column_name, column_type in new_columns:
            if column_name not in existing_columns:
                try:
                    cursor.execute(f"ALTER TABLE game_styles ADD COLUMN {column_name} {column_type}")
                except Exception as e:
                    # Column might already exist, ignore error
                    pass
        
        self.conn.commit()

    def init_sessions_table(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sessions'")
        table_exists = cursor.fetchone()
        if not table_exists:
            cursor.execute("""
                CREATE TABLE sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    game_id TEXT NOT NULL,
                    date TEXT NOT NULL,
                    players TEXT,
                    duration TEXT,
                    num_plays INTEGER DEFAULT 1,
                    incomplete INTEGER DEFAULT 0,
                    comments TEXT,
                    FOREIGN KEY (game_id) REFERENCES games (slug)
                )
            """)
        else:
            cursor.execute("PRAGMA table_info(sessions)")
            columns = [column[1] for column in cursor.fetchall()]
            if 'num_plays' not in columns:
                cursor.execute("ALTER TABLE sessions ADD COLUMN num_plays INTEGER DEFAULT 1")
            if 'incomplete' not in columns:
                cursor.execute("ALTER TABLE sessions ADD COLUMN incomplete INTEGER DEFAULT 0")
            if 'notes' in columns and 'comments' not in columns:
                cursor.execute("ALTER TABLE sessions ADD COLUMN comments TEXT")
                cursor.execute("UPDATE sessions SET comments = notes")
        self.conn.commit()

    def show_previous_cover(self):
        if self.current_cover_index > 0:
            self.current_cover_index -= 1
            self.display_current_cover()
            self.update_cover_navigation()

    def show_next_cover(self):
        if self.current_cover_index < len(self.cover_art_paths) - 1:
            self.current_cover_index += 1
            self.display_current_cover()
            self.update_cover_navigation()

    def display_current_cover(self):
        if self.cover_art_paths and 0 <= self.current_cover_index < len(self.cover_art_paths):
            cover_path = self.cover_art_paths[self.current_cover_index]
            if os.path.exists(cover_path):
                pixmap = QPixmap(cover_path)
                if not pixmap.isNull():
                    # Scale to 450px height while maintaining aspect ratio
                    scaled_pixmap = pixmap.scaledToHeight(450, Qt.TransformationMode.SmoothTransformation)
                    self.cover_label.setPixmap(scaled_pixmap)
                    # Set width to match the scaled image width
                    self.cover_label.setFixedWidth(scaled_pixmap.width())
                    self.cover_label.setStyleSheet("border: 1px solid gray;")
                    
                    # Force the widget to update its geometry
                    self.cover_label.updateGeometry()
                    
                    # Force the parent layout to recalculate
                    if hasattr(self, 'info_tab'):
                        self.info_tab.updateGeometry()
                    
                    if self.current_cover_index == 0 and hasattr(self, 'nav_container'):
                        nav_width = scaled_pixmap.width()
                        self.nav_container.setFixedWidth(nav_width)
                else:
                    self.cover_label.setText("Error loading image")
            else:
                self.cover_label.setText("Image not found")
        else:
            self.cover_label.setText("No cover art available")

    def update_cover_navigation(self):
        total_covers = len(self.cover_art_paths)
        if total_covers > 0:
            self.cover_counter_label.setText(f"{self.current_cover_index + 1} / {total_covers}")
            if hasattr(self, 'nav_prev_btn'):
                self.nav_prev_btn.setEnabled(self.current_cover_index > 0)
            if hasattr(self, 'nav_next_btn'):
                self.nav_next_btn.setEnabled(self.current_cover_index < total_covers - 1)
        else:
            self.cover_counter_label.setText("0 / 0")
            if hasattr(self, 'nav_prev_btn'):
                self.nav_prev_btn.setEnabled(False)
            if hasattr(self, 'nav_next_btn'):
                self.nav_next_btn.setEnabled(False)

    def load_game_covers(self, game_slug):
        self.cover_art_paths = []
        self.current_cover_index = 0
        cursor = self.conn.cursor()
        cursor.execute("SELECT cover_image_path FROM game_styles WHERE game_id = ?", (game_slug,))
        style_data = cursor.fetchone()
        if style_data and style_data[0]:
            base_path = style_data[0]
            cover_number = 1
            while True:
                cover_path = None
                for ext in ['.webp', '.jpg', '.jpeg', '.png']:
                    test_path = f"{base_path}{cover_number}{ext}"
                    if os.path.exists(test_path):
                        cover_path = test_path
                        break
                if not cover_path:
                    break
                self.cover_art_paths.append(cover_path)
                cover_number += 1
        if self.cover_art_paths:
            self.display_current_cover()
        else:
            self.cover_label.setText("No cover art available")
        self.update_cover_navigation()

    def load_games(self):
        # Clear existing game list items
        for item in self.game_list_items:
            item.setParent(None)
            item.deleteLater()
        self.game_list_items.clear()
        
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT
                g1.slug,
                g1.name,
                (SELECT COUNT(*) FROM games g2 WHERE g2.base_game = g1.name AND g2.is_expansion = 1) as expansion_count
            FROM games g1
            WHERE g1.is_expansion = 0
            ORDER BY name
        """)
        games = cursor.fetchall()
        
        # Load for list view
        for slug, name, expansion_count in games:
            game_item = GameListItem(name, expansion_count, self.game_list_container)
            self.game_list_items.append(game_item)
            self.game_list_layout.insertWidget(self.game_list_layout.count() - 1, game_item)
        
        # Load for shelf view
        shelf_games_data = []
        for slug, name, expansion_count in games:
            # Get cover path from game_styles or art_pipeline
            cover_path = self.art_pipeline.get_game_cover_path(slug)
            shelf_games_data.append((name, cover_path, expansion_count))
        
        self.shelf_view.load_games(shelf_games_data)
    
    def toggle_view_mode(self):
        """Toggle between shelf and list view modes."""
        self.shelf_mode = not self.shelf_mode
        
        if self.shelf_mode:
            # Show shelf, hide list
            self.game_list_header.setText("Game Shelf")
            self.shelf_view.show()
            self.game_list_scroll.hide()
            self.view_toggle_btn.setText("☰")
            self.view_toggle_btn.setToolTip("Switch to List view")
        else:
            # Show list, hide shelf
            self.game_list_header.setText("Game List")
            self.shelf_view.hide()
            self.game_list_scroll.show()
            self.view_toggle_btn.setText("📚")
            self.view_toggle_btn.setToolTip("Switch to Shelf view")
    
    def enter_table_mode(self):
        """Enter fullscreen table mode for active gameplay."""
        if not self.current_game:
            return
        
        # Get cover path
        cover_path = self.art_pipeline.get_game_cover_path(self.current_game[0])
        
        # Create and show table mode window
        self.table_mode_window = TableModeWindow(self.current_game, cover_path, self)
        self.table_mode_window.exit_requested.connect(self.exit_table_mode)
        self.table_mode_window.session_log_requested.connect(self.log_session_from_table_mode)
        
        # Show maximized
        self.table_mode_window.showMaximized()
    
    def exit_table_mode(self):
        """Exit table mode and return to main window."""
        if self.table_mode_window:
            self.table_mode_window.close()
            self.table_mode_window = None
    
    def log_session_from_table_mode(self):
        """Log a session from table mode with pre-filled duration."""
        if self.table_mode_window and self.current_game:
            # Get elapsed time from table mode
            duration = self.table_mode_window.get_elapsed_duration()
            
            # Show log session dialog with pre-filled duration
            self.dialog_manager.show_log_session_dialog(self.current_game, prefill_duration=duration)

    def select_game_by_name(self, game_name):
        """Select a game by name (called by GameListItem)."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM games WHERE name = ?", (game_name,))
        self.current_game = cursor.fetchone()
        if self.current_game:
            cursor = self.conn.cursor()
            cursor.execute("SELECT * FROM game_styles WHERE game_id = ?", (self.current_game[0],))
            style_data = cursor.fetchone()
            if style_data:
                self.style_manager.apply_game_style(style_data)
                # current_style_dict is already set by apply_game_style
            else:
                self.style_manager.apply_default_style()
            self.update_tabs()
            self.load_game_covers(self.current_game[0])
            
            # Enable table mode button
            if hasattr(self, 'table_mode_btn'):
                self.table_mode_btn.setEnabled(True)

    def select_game(self, item):
        """Legacy method for QListWidget compatibility - now calls select_game_by_name."""
        game_name = item.data(Qt.ItemDataRole.UserRole)
        self.select_game_by_name(game_name)

    def update_tabs(self):
        if not self.current_game:
            self.title_label.setText("Select a game to view details")
            self.desc_label.setText("")
            self.theme_label.setText("")
            self.expansions_label.setText("")
            self.cover_label.setPixmap(QPixmap())
            self.sessions_table.setRowCount(0)
            for i in reversed(range(self.achievements_list.count())):
                self.achievements_list.itemAt(i).widget().setParent(None)
            if WEBENGINE_AVAILABLE:
                try:
                    self.manual_tab.load(QUrl("about:blank"))
                except Exception as e:
                    # Continue without crashing
                    pass

            # Also update main title to default style when no game is selected
            if hasattr(self, 'main_title') and hasattr(self, 'current_style_dict') and self.current_style_dict:
                # Instead of replacing, just update the existing title's styling
                title_color = self.current_style_dict.get('title_color', '#1F2937')
                title_border_color = self.current_style_dict.get('title_border_color')
                title_border_thickness = self.current_style_dict.get('title_border_thickness', 2)

                # Update font size from database
                db_font_size = self.current_style_dict.get('font_size', 24)
                current_font = self.main_title.font()
                new_font = QFont(current_font.family(), db_font_size, QFont.Weight.Bold)
                self.main_title.setFont(new_font)

                # If it's already a BorderedLabel, just update its properties
                if hasattr(self.main_title, 'setBorderProperties'):
                    if title_border_color:
                        self.main_title.setBorderProperties(
                            title_border_color,
                            title_color,
                            title_border_thickness
                        )
                    else:
                        # No border, set transparent
                        self.main_title.setBorderProperties(
                            QColor(0, 0, 0, 0),  # Transparent border
                            title_color,
                            0
                        )

            return
        # Always create a new title label with current game styling
        # Use database font size or default to 28pt for game info titles
        db_font_size = self.current_style_dict.get('font_size', 28) if hasattr(self, 'current_style_dict') else 28
        title_label = self.create_title_with_borders(
            self.current_game[1],
            self.current_style_dict if hasattr(self, 'current_style_dict') else {},
            db_font_size
        )

        # Apply the same stylesheet styling that the main title gets
        if hasattr(self, 'current_style_dict') and self.current_style_dict:
            title_color = self.current_style_dict.get('title_color', '#1F2937')
            text_backing_color = self.current_style_dict.get('text_backing_color', 'transparent')
            title_shadow_color = self.current_style_dict.get('title_shadow_color')
            title_label.setStyleSheet(f"color: {title_color}; background-color: {text_backing_color}; padding: 10px; border-radius: 5px;")
            
            # Apply the title color to main_color for BorderedLabel rendering
            if hasattr(title_label, 'setBorderProperties'):
                title_border_color = self.current_style_dict.get('title_border_color')
                title_border_thickness = self.current_style_dict.get('title_border_thickness', 2)
                if title_border_color:
                    title_color_to_use = title_color if title_color else '#1F2937'
                    title_label.setBorderProperties(
                        title_border_color,
                        QColor(title_color_to_use),  # Use database title color or default
                        title_border_thickness
                    )
                else:
                    # Use title_color if available, otherwise use a default
                    title_color_to_use = title_color if title_color else '#1F2937'
                    title_label.setBorderProperties(
                        QColor(0, 0, 0, 0),  # Transparent border
                        QColor(title_color_to_use),  # Use database title color or default
                        0  # No border thickness
                    )
            
            # Apply shadow color if specified
            if hasattr(title_label, 'setShadowColor') and title_shadow_color:
                title_label.setShadowColor(title_shadow_color)
                title_label.shadow_offset = 3

        # Replace the old title with the new one
        old_title = self.title_label
        info_tab = self.tabs.widget(0)
        info_layout = info_tab.layout()
        for i in range(info_layout.count()):
            if info_layout.itemAt(i).widget() == old_title:
                info_layout.removeWidget(old_title)
                info_layout.insertWidget(i, title_label)
                break
        self.title_label = title_label
        old_title.deleteLater()

        # Also update the main title with the same styling
        if hasattr(self, 'main_title') and hasattr(self, 'current_style_dict') and self.current_style_dict:
            # Instead of replacing, just update the existing title's styling
            title_color = self.current_style_dict.get('title_color', '#1F2937')
            title_border_color = self.current_style_dict.get('title_border_color')
            title_border_thickness = self.current_style_dict.get('title_border_thickness', 2)

            # Update font size from database
            db_font_size = self.current_style_dict.get('font_size', 24)
            current_font = self.main_title.font()
            new_font = QFont(current_font.family(), db_font_size, QFont.Weight.Bold)
            self.main_title.setFont(new_font)

            # If it's already a BorderedLabel, just update its properties
            if hasattr(self.main_title, 'setBorderProperties'):
                if title_border_color:
                    self.main_title.setBorderProperties(
                        title_border_color,
                        title_color,
                        title_border_thickness
                    )
                else:
                    # No border, set transparent
                    self.main_title.setBorderProperties(
                        QColor(0, 0, 0, 0),  # Transparent border
                        title_color,
                        0
                    )
        # Apply content case transformation if specified
        content_case = self.current_style_dict.get('content_case', 'normal') if hasattr(self, 'current_style_dict') else 'normal'
        if content_case != 'normal':
            from text_case_utils import transform_text_case
            desc_text = transform_text_case(self.current_game[2], content_case)
            theme_text = transform_text_case(f"Theme: {self.current_game[5].capitalize()}", content_case)
        else:
            desc_text = self.current_game[2]
            theme_text = f"Theme: {self.current_game[5].capitalize()}"
        
        self.desc_label.setText(desc_text)
        self.theme_label.setText(theme_text)
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM games WHERE base_game = ? AND is_expansion = 1 ORDER BY name", (self.current_game[1],))
        expansions = cursor.fetchall()
        if expansions:
            expansion_names = [exp[0] for exp in expansions]
            expansions_text = f"Expansions: {', '.join(expansion_names)}"
        else:
            expansions_text = "No expansions"
        
        # Apply content case transformation to expansions text
        if content_case != 'normal':
            expansions_text = transform_text_case(expansions_text, content_case)
        
        self.expansions_label.setText(expansions_text)
        
        # Refresh game list styling
        self.refresh_game_list_styling()
        self.sessions_table.setRowCount(0)
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT id, date, players, duration, num_plays, incomplete, comments
            FROM sessions WHERE game_id = ? ORDER BY date DESC
        """, (self.current_game[0],))
        for i, row in enumerate(cursor.fetchall()):
            self.sessions_table.insertRow(i)
            session_id = row[0]
            date_item = QTableWidgetItem(row[1] if row[1] else "")
            date_item.setData(Qt.ItemDataRole.UserRole, session_id)
            self.sessions_table.setItem(i, 0, date_item)
            self.sessions_table.setItem(i, 1, QTableWidgetItem(row[2] if row[2] else ""))
            self.sessions_table.setItem(i, 2, QTableWidgetItem(row[3] if row[3] else ""))
            self.sessions_table.setItem(i, 3, QTableWidgetItem(str(row[4]) if row[4] else "1"))
            incomplete_text = "Y" if row[5] else "N"
            self.sessions_table.setItem(i, 4, QTableWidgetItem(incomplete_text))
            self.sessions_table.setItem(i, 5, QTableWidgetItem(row[6] if row[6] else ""))
        # Row resizing will happen when Sessions tab is selected
        if hasattr(self, 'content_font'):
            self.sessions_table.setFont(self.content_font)
            header = self.sessions_table.horizontalHeader()
            if header:
                header.setFont(self.content_font)
            self.sessions_table.viewport().update()
            # Apply content font to references list
            self.references_list.setFont(self.content_font)
            # Don't resize rows here - wait until table layout is fully settled
        else:
            # If no content font, still don't resize rows here
            pass
        for i in reversed(range(self.achievements_list.count())):
            self.achievements_list.itemAt(i).widget().setParent(None)
        try:
            achievements = json.loads(self.current_game[6])
            for ach in achievements:
                widget = QWidget()
                layout = QHBoxLayout(widget)
                layout.setContentsMargins(5, 8, 5, 8)
                layout.setSpacing(15)
                checkbox = QCheckBox(ach.get('name', 'Unnamed Achievement'))
                checkbox.setChecked(ach.get('unlocked', False))
                checkbox.setFixedWidth(250)
                text_color = self.current_style_dict.get('text_color', '#333333') if hasattr(self, 'current_style_dict') else '#333333'
                checkbox.setStyleSheet(f"""
                    QCheckBox {{
                        color: {text_color};
                        background-color: transparent;
                    }}
                    QCheckBox::indicator {{
                        background-color: transparent;
                        border: 2px solid {text_color};
                    }}
                    QCheckBox::indicator:checked {{
                        background-color: {text_color};
                        border: 2px solid {text_color};
                    }}
                """)
                layout.addWidget(checkbox)
                desc = QLabel(ach.get('description', 'No description available'))
                desc.setWordWrap(True)
                desc.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
                desc.setFixedWidth(400)
                desc.setStyleSheet(f"color: {text_color}; background-color: transparent;")
                layout.addWidget(desc)
                status = QLabel("Unlocked!" if ach.get('unlocked', False) else "Locked")
                status.setAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignTop)
                status.setFixedWidth(80)
                status.setStyleSheet("color: " + ("#10B981" if ach.get('unlocked', False) else "#9CA3AF") + "; font-weight: bold; background-color: transparent;")
                layout.addWidget(status)
                checkbox.stateChanged.connect(lambda state, a=ach, cb=checkbox, st=status: self.toggle_achievement(a, state, cb, st))
                widget.setToolTip(ach.get('description', 'No desc'))
                self.achievements_list.addWidget(widget)
                if hasattr(self, 'content_font'):
                    checkbox.setFont(self.content_font)
                    desc.setFont(self.content_font)
                    status.setFont(self.content_font)
        except (json.JSONDecodeError, TypeError):
            error_label = QLabel("Error loading achievements")
            text_color = self.current_style_dict.get('text_color', '#333333') if hasattr(self, 'current_style_dict') else '#333333'
            error_label.setStyleSheet(f"color: {text_color}; background-color: transparent;")
            self.achievements_list.addWidget(error_label)
            if hasattr(self, 'content_font'):
                error_label.setFont(self.content_font)
        self.references_list.clear()
        if self.current_game:
            self.load_game_references(self.current_game[0])
        if hasattr(self, 'progress_list') and self.current_game:
            self.load_progress_sheets()
        
        # Now resize rows after everything is loaded and table layout has settled
        # Don't resize rows here - wait until the Sessions tab is actually shown and sized

    def load_game_references(self, game_slug):
        references_dir = "assets/References"
        if not os.path.exists(references_dir):
            return
        if not self.current_game or len(self.current_game) < 10:
            return
        pattern_prefix = self.current_game[9]
        if not pattern_prefix:
            return
        reference_files = []
        for filename in os.listdir(references_dir):
            if filename.startswith(pattern_prefix) and filename.endswith('.pdf'):
                try:
                    name_part = filename[:-4]
                    if '_' in name_part:
                        prefix_and_number = name_part.split('_')[0]
                        number = int(prefix_and_number[len(pattern_prefix):])
                        title = '_'.join(name_part.split('_')[1:])
                        reference_files.append((number, title, filename))
                except (ValueError, IndexError):
                    continue
        reference_files.sort(key=lambda x: x[0])
        self.reference_items = []
        for number, title, filename in reference_files:
            item = QListWidgetItem(title)
            full_path = os.path.join(references_dir, filename)
            item.setData(Qt.ItemDataRole.UserRole, full_path)
            self.references_list.addItem(item)
            self.reference_items.append((title, full_path))


    def load_reference_pdf(self, item):
        pdf_path = item.data(Qt.ItemDataRole.UserRole)
        pdf_title = item.text()
        for i, (title, path) in enumerate(self.reference_items):
            if path == pdf_path:
                self.current_reference_index = i
                break
        self.references_list.setVisible(False)
        self.pdf_prev_btn.setVisible(True)
        self.back_to_list_btn.setVisible(True)
        self.pdf_next_btn.setVisible(True)
        
        self.display_current_reference()
        self.update_reference_navigation()


    def display_current_reference(self):
        if 0 <= self.current_reference_index < len(self.reference_items):
            title, path = self.reference_items[self.current_reference_index]
            
            # WebEngine view is already created, just show it
            if WEBENGINE_AVAILABLE and self.pdf_viewer_created:
                self.pdf_viewer.show()
            
            if WEBENGINE_AVAILABLE and self.pdf_viewer_created and hasattr(self.pdf_viewer, 'load'):
                abs_path = os.path.abspath(path)
                pdf_url = QUrl.fromLocalFile(abs_path)
                self.pdf_viewer.load(pdf_url)
                def on_load_finished(success):
                    # PDF load completed
                    pass
                try:
                    self.pdf_viewer.loadFinished.disconnect()
                except:
                    pass
                self.pdf_viewer.loadFinished.connect(on_load_finished)
            else:
                if hasattr(self.pdf_viewer, 'setText'):
                    self.pdf_viewer.setText(f"Viewing: {title}\n\nPath: {path}\n\n(PDF viewer not available)")
                else:
                    self.pdf_viewer.load(QUrl("about:blank"))

        else:
            if hasattr(self.pdf_viewer, 'setText'):
                self.pdf_viewer.setText("Error loading reference")
            else:
                self.pdf_viewer.load(QUrl("about:blank"))

    def update_reference_navigation(self):
        total_refs = len(self.reference_items)
        if total_refs > 0:
            prev_enabled = self.current_reference_index > 0
            next_enabled = self.current_reference_index < total_refs - 1
            self.pdf_prev_btn.setEnabled(prev_enabled)
            self.pdf_next_btn.setEnabled(next_enabled)
        else:
            self.pdf_prev_btn.setEnabled(False)
            self.pdf_next_btn.setEnabled(False)

    def show_previous_reference(self):
        if self.current_reference_index > 0:
            self.current_reference_index -= 1
            self.display_current_reference()
            self.update_reference_navigation()

    def show_next_reference(self):
        if self.current_reference_index < len(self.reference_items) - 1:
            self.current_reference_index += 1
            self.display_current_reference()
            self.update_reference_navigation()

    def show_references_list(self):
        self.pdf_prev_btn.setVisible(False)
        self.back_to_list_btn.setVisible(False)
        self.pdf_next_btn.setVisible(False)
        self.references_list.setVisible(True)
        # Hide the PDF viewer when showing the list
        self.pdf_viewer.hide()
        if WEBENGINE_AVAILABLE and hasattr(self.pdf_viewer, 'load'):
            self.pdf_viewer.load(QUrl("about:blank"))
        elif hasattr(self.pdf_viewer, 'setText'):
            self.pdf_viewer.setText("Select a reference from the list above to view")
        self.current_reference_index = -1


    def create_or_update_campaign_tab(self, campaign_layout, campaign_data):
        self.remove_campaign_tab_if_exists()
        if not campaign_layout:
            return
        self.campaign_tab = QWidget()
        self.campaign_tab.setStyleSheet("QWidget { background-color: transparent; }")
        main_layout = QVBoxLayout(self.campaign_tab)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        self.create_progress_interface(main_layout)
        chat_tab_index = self.tabs.count() - 1
        self.tabs.insertTab(chat_tab_index, self.campaign_tab, "Campaign/Progress")
        if hasattr(self, 'current_style_dict'):
            self.style_manager.apply_text_backing_to_new_elements(
                self.current_style_dict.get('text_color', '#333333'),
                self.current_style_dict.get('text_backing_color', 'rgba(0, 0, 0, 0.0)')
            )


    def remove_campaign_tab_if_exists(self):
        for i in range(self.tabs.count()):
            if self.tabs.tabText(i) == "Campaign/Progress":
                self.tabs.removeTab(i)
                if hasattr(self, 'campaign_tab'):
                    delattr(self, 'campaign_tab')

                break

    def create_progress_interface(self, layout):
        content_layout = QHBoxLayout()
        list_widget = QWidget()
        list_widget.setFixedWidth(350)
        list_layout = QVBoxLayout(list_widget)
        list_layout.setContentsMargins(0, 0, 0, 0)
        self.progress_list = QListWidget()
        self.progress_list.setStyleSheet("""
            QListWidget {
                background-color: transparent;
                color: #333333;
                border: 1px solid #E5E7EB;
            }
            QListWidget::item {
                background-color: transparent;
                color: #333333;
                padding: 8px;
            }
            QListWidget::item:selected {
                background-color: rgba(51, 51, 51, 0.1);
                color: #333333;
            }
        """)
        self.progress_list.itemClicked.connect(self.load_progress_pdf)
        list_layout.addWidget(self.progress_list)
        viewer_widget = QWidget()
        viewer_layout = QVBoxLayout(viewer_widget)
        viewer_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout = QHBoxLayout()
        self.progress_back_btn = QPushButton("← Back to List")
        self.progress_back_btn.setStyleSheet(self.button_stylesheet)
        self.progress_back_btn.clicked.connect(self.show_progress_list)
        self.progress_back_btn.hide()
        self.add_textbox_btn = QPushButton("+ Add Text Box")
        self.add_textbox_btn.setStyleSheet(self.button_stylesheet)
        self.add_textbox_btn.clicked.connect(self.add_text_box)
        self.add_textbox_btn.hide()
        nav_layout.addWidget(self.progress_back_btn)
        nav_layout.addStretch()
        nav_layout.addWidget(self.add_textbox_btn)
        viewer_layout.addLayout(nav_layout)
        # Create WebEngine view upfront but keep it hidden
        if WEBENGINE_AVAILABLE:
            self.progress_pdf_viewer = QWebEngineView()
            self.progress_pdf_viewer.setStyleSheet("background-color: transparent; border: 1px solid #E5E7EB;")
            
            if WEBENGINE_SETTINGS_AVAILABLE:
                try:
                    from PyQt6.QtWebEngineCore import QWebEngineSettings
                except ImportError:
                    from PyQt6.QtWebEngineWidgets import QWebEngineSettings
                settings = self.progress_pdf_viewer.settings()
                settings.setAttribute(QWebEngineSettings.WebAttribute.PluginsEnabled, True)
                settings.setAttribute(QWebEngineSettings.WebAttribute.PdfViewerEnabled, True)
                settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
                settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
                settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
            
            # Add to layout but keep hidden
            viewer_layout.addWidget(self.progress_pdf_viewer)
            # Prime WebEngine with about:blank to prevent minimize/restore cycle
            self.progress_pdf_viewer.setUrl(QUrl("about:blank"))
            self.progress_pdf_viewer.hide()
            self.progress_pdf_viewer_created = True
        else:
            # Fallback placeholder
            self.progress_pdf_viewer_placeholder = QLabel("Progress sheets will be loaded when needed")
            self.progress_pdf_viewer_placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.progress_pdf_viewer_placeholder.setStyleSheet("color: #666; background-color: #f9f9f9; border: 1px solid #ddd; padding: 20px;")
            viewer_layout.addWidget(self.progress_pdf_viewer_placeholder)
            self.progress_pdf_viewer_created = False
        content_layout.addWidget(list_widget)
        content_layout.addWidget(viewer_widget)
        layout.addLayout(content_layout)
        self.load_progress_sheets()
        self.progress_text_boxes = []
        self.load_scartoon_font()
        if hasattr(self, 'content_font'):
            self.progress_list.setFont(self.content_font)
        if hasattr(self, 'current_style_dict'):
            text_color = self.current_style_dict.get('text_color', '#333333')
            self.progress_list.setStyleSheet(f"""
                QListWidget {{
                    background-color: transparent;
                    color: {text_color};
                    border: 1px solid #E5E7EB;
                }}
                QListWidget::item {{
                    background-color: transparent;
                    color: {text_color};
                    padding: 8px;
                }}
                QListWidget::item:selected {{
                    background-color: rgba(255, 255, 255, 0.2);
                    color: {text_color};
                }}
            """)

    def load_progress_sheets(self):
        references_path = os.path.join(os.path.dirname(__file__), "assets", "References")
        self.progress_sheets = []
        self.progress_list.clear()
        if not os.path.exists(references_path):

            return
        if not self.current_game or len(self.current_game) < 10:
            return
        reference_key = self.current_game[9]
        if not reference_key:
            return
        for filename in os.listdir(references_path):
            if filename.startswith(reference_key) and filename.endswith("Progress.pdf"):
                if " - Progress" in filename:
                    title = filename.split(" - Progress")[0]
                else:
                    title = filename.replace("Progress.pdf", "").strip()
                full_path = os.path.join(references_path, filename)
                self.progress_sheets.append((title, full_path))
                self.progress_list.addItem(title)


    def load_progress_pdf(self, item):
        selected_title = item.text()
        pdf_path = None
        for title, path in self.progress_sheets:
            if title == selected_title:
                pdf_path = path
                break
        if pdf_path and os.path.exists(pdf_path):
            if hasattr(self, 'current_progress_sheet') and self.current_progress_sheet:
                self.save_text_boxes()
                for textbox in self.progress_text_boxes:
                    textbox.hide()
                    textbox.deleteLater()
                self.progress_text_boxes.clear()
            self.current_progress_sheet = selected_title
            
            # WebEngine view is already created, just show it
            if WEBENGINE_AVAILABLE and self.progress_pdf_viewer_created:
                # Hide placeholder if it exists
                if hasattr(self, 'progress_pdf_viewer_placeholder'):
                    self.progress_pdf_viewer_placeholder.hide()
                # Show the WebEngine view
                self.progress_pdf_viewer.show()
            
            if WEBENGINE_AVAILABLE and self.progress_pdf_viewer_created and hasattr(self.progress_pdf_viewer, 'setUrl'):
                pdf_url = QUrl.fromLocalFile(os.path.abspath(pdf_path))
                self.progress_pdf_viewer.setUrl(pdf_url)
                self.progress_list.parent().hide()
                self.progress_pdf_viewer.show()
                self.progress_back_btn.show()
                self.add_textbox_btn.show()
                self.load_text_boxes()
            else:
                # WebEngine not available, show error message
                QMessageBox.warning(self, "Error", "PDF viewer not available")

        else:
            return

    def show_progress_list(self):
        self.save_text_boxes()
        if hasattr(self, 'progress_pdf_viewer') and self.progress_pdf_viewer_created:
            self.progress_pdf_viewer.hide()
        # Show placeholder if it exists
        if hasattr(self, 'progress_pdf_viewer_placeholder'):
            self.progress_pdf_viewer_placeholder.show()
        self.progress_back_btn.hide()
        self.add_textbox_btn.hide()
        self.progress_list.parent().show()
        for textbox in self.progress_text_boxes:
            textbox.hide()
            textbox.deleteLater()
        self.progress_text_boxes.clear()
        self.current_progress_sheet = None

    def load_scartoon_font(self):
        font_path = os.path.join(os.path.dirname(__file__), "assets", "fonts", "Scartoon.otf")
        if os.path.exists(font_path):
            font_id = QFontDatabase.addApplicationFont(font_path)
            if font_id != -1:
                font_families = QFontDatabase.applicationFontFamilies(font_id)
                if font_families:
                    self.scartoon_font_family = font_families[0]
                else:
                    self.scartoon_font_family = "Arial"
            else:
                self.scartoon_font_family = "Arial"
        else:
            self.scartoon_font_family = "Arial"

    def add_text_box(self):
        if not hasattr(self, 'scartoon_font_family'):
            self.load_scartoon_font()
        textbox = DraggableTextBox(self.progress_pdf_viewer)
        textbox.setStyleSheet("""
            QLineEdit {
                background-color: transparent;
                border: none;
                border-radius: 3px;
                padding: 2px;
                font-size: 12px;
                color: black;
            }
            QLineEdit:hover {
                border: 1px solid rgba(0, 122, 204, 100);
            }
            QLineEdit:focus {
                background-color: rgba(255, 255, 255, 50);
                border: 2px solid #007ACC;
            }
        """)
        font = QFont(self.scartoon_font_family, 12)
        textbox.setFont(font)
        viewer_rect = self.progress_pdf_viewer.geometry()
        start_x = max(10, viewer_rect.width() // 2 - 75)
        start_y = max(10, viewer_rect.height() // 2 - 15)
        textbox.setGeometry(start_x, start_y, 200, 40)
        textbox.show()
        textbox.setPlaceholderText("Click to edit...")
        textbox.setFocus()
        self.progress_text_boxes.append(textbox)

        self.save_text_boxes()

    def save_text_boxes(self):
        if not hasattr(self, 'current_game') or not self.current_game:
            return
        if not hasattr(self, 'current_progress_sheet') or not self.current_progress_sheet:
            return
        textbox_data = []
        for textbox in self.progress_text_boxes:
            data = {
                'x': textbox.x(),
                'y': textbox.y(),
                'width': textbox.width(),
                'height': textbox.height(),
                'text': textbox.text()
            }
            textbox_data.append(data)
        cursor = self.conn.cursor()
        cursor.execute("SELECT campaign_data FROM game_styles WHERE game_id = ?", (self.current_game[0],))
        result = cursor.fetchone()
        try:
            if result and result[0]:
                campaign_data = json.loads(result[0])
            else:
                campaign_data = {}
        except json.JSONDecodeError:
            campaign_data = {}
        if 'progress_sheets' not in campaign_data:
            campaign_data['progress_sheets'] = {}
        campaign_data['progress_sheets'][self.current_progress_sheet] = textbox_data
        cursor.execute("""
            UPDATE game_styles
            SET campaign_data = ?
            WHERE game_id = ?
        """, (json.dumps(campaign_data), self.current_game[0]))
        self.conn.commit()


    def load_text_boxes(self):
        if not hasattr(self, 'current_game') or not self.current_game:
            return
        if not hasattr(self, 'current_progress_sheet') or not self.current_progress_sheet:
            return
        for textbox in self.progress_text_boxes:
            textbox.hide()
            textbox.deleteLater()
        self.progress_text_boxes.clear()
        cursor = self.conn.cursor()
        cursor.execute("SELECT campaign_data FROM game_styles WHERE game_id = ?", (self.current_game[0],))
        result = cursor.fetchone()
        if not result or not result[0]:
            return
        try:
            campaign_data = json.loads(result[0])
            textbox_data = None
            if 'progress_sheets' in campaign_data and self.current_progress_sheet in campaign_data['progress_sheets']:
                textbox_data = campaign_data['progress_sheets'][self.current_progress_sheet]
            elif (campaign_data.get('progress_sheet') == self.current_progress_sheet and
                  'text_boxes' in campaign_data):
                textbox_data = campaign_data['text_boxes']
            if textbox_data:
                for data in textbox_data:
                    textbox = DraggableTextBox(self.progress_pdf_viewer)
                    textbox.setStyleSheet("""
                        QLineEdit {
                            background-color: transparent;
                            border: none;
                            border-radius: 3px;
                            padding: 2px;
                            font-size: 12px;
                            color: black;
                        }
                        QLineEdit:hover {
                            border: 1px solid rgba(0, 122, 204, 100);
                        }
                        QLineEdit:focus {
                            background-color: rgba(255, 255, 255, 50);
                            border: 2px solid #007ACC;
                        }
                    """)
                    if hasattr(self, 'scartoon_font_family'):
                        font = QFont(self.scartoon_font_family, 12)
                        textbox.setFont(font)
                    textbox.setGeometry(data['x'], data['y'], data['width'], data['height'])
                    textbox.setText(data['text'])
                    textbox.show()
                    self.progress_text_boxes.append(textbox)

        except (json.JSONDecodeError, KeyError) as e:
            # Text box loading failed silently
            pass

    def closeEvent(self, event):
        if hasattr(self, 'current_progress_sheet') and self.current_progress_sheet:
            self.save_text_boxes()
        if hasattr(self, 'conn'):
            self.conn.close()
        event.accept()

    def on_tab_changed(self, index):
        # Resize rows when Sessions tab is selected (table is fully sized and visible)
        if index == 1:  # Sessions tab
            self.sessions_table.resizeRowsToContents()

    def load_image(self, label, path):
        if not path or not os.path.exists(path):
            label.setText("No image available")
            return
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            pixmap = pixmap.scaled(300, 450, Qt.AspectRatioMode.KeepAspectRatio)
            label.setPixmap(pixmap)

    def add_game(self):
        self.dialog_manager.show_add_game_dialog()

    def log_session(self):
        self.dialog_manager.show_log_session_dialog(self.current_game)

    def toggle_achievement(self, achievement, state, checkbox, status_label):
        is_unlocked = (state == 2)
        achievement['unlocked'] = is_unlocked
        status_label.setText("Unlocked!" if is_unlocked else "Locked")
        status_label.setStyleSheet("color: " + ("#10B981" if is_unlocked else "#9CA3AF") + "; font-weight: bold;")
        try:
            cursor = self.conn.cursor()
            cursor.execute("UPDATE games SET achievements = ? WHERE slug = ?",
                          (json.dumps(self.get_all_achievements()), self.current_game[0]))
            self.conn.commit()
        except Exception as e:
            # Achievement save failed - log but don't interrupt UX
            print(f"[TableTopper] Failed to save achievements for {self.current_game[0]}: {e}")

    def get_all_achievements(self):
        achievements = []
        for i in range(self.achievements_list.count()):
            widget = self.achievements_list.itemAt(i).widget()
            if widget:
                checkbox = widget.findChild(QCheckBox)
                if checkbox:
                    for ach in json.loads(self.current_game[6]):
                        if ach.get('name') == checkbox.text():
                            ach['unlocked'] = checkbox.isChecked()
                            achievements.append(ach)
                            break
        return achievements

    def send_chat(self):
        message = self.chat_input.text().strip()
        if not message:
            return
        self.chat_display.append(f"<b>You:</b> {message}")
        self.chat_input.clear()
        api_key = os.getenv('GROK_API_KEY')
        if not api_key:
            self.chat_display.append("<b>Grok:</b> API key not found. Please set GROK_API_KEY environment variable.")
            return
        try:
            url = "https://api.x.ai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            game_context = f"Context: You are helping with rules questions for the board game '{self.current_game[1] if self.current_game else 'Unknown'}'. "
            full_prompt = game_context + message
            data = {
                "model": "grok-4-latest",
                "messages": [
                    {"role": "user", "content": full_prompt}
                ],
                "max_tokens": 500,
                "temperature": 0.7
            }
            response = requests.post(url, headers=headers, json=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    reply = result['choices'][0]['message']['content']
                    self.chat_display.append(f"<b>Grok:</b> {reply}")
                else:
                    self.chat_display.append("<b>Grok:</b> Unexpected response format from API.")
            else:
                self.chat_display.append(f"<b>Grok:</b> API Error {response.status_code}: {response.text}")

        except requests.exceptions.RequestException as e:
            self.chat_display.append(f"<b>Grok:</b> Network error: {str(e)}")
        except Exception as e:
            self.chat_display.append(f"<b>Grok:</b> Error: {str(e)}")

    def view_manual(self):
        if not self.current_game or not self.current_game[4]:
            QMessageBox.information(self, "No Manual", "No manual URL available for this game.")
            return
        manual_url = self.current_game[4]
        if WEBENGINE_AVAILABLE:
            try:
                self.tabs.setCurrentIndex(4)
                self.manual_tab.load(QUrl(manual_url))
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to load manual: {str(e)}")
        else:
            webbrowser.open(manual_url)

    def get_local_image(self, url, filename):
        if not url:
            return None
        os.makedirs('images', exist_ok=True)
        local_path = os.path.join('images', filename)
        if os.path.exists(local_path):
            return local_path
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            with open(local_path, 'wb') as f:
                f.write(response.content)

        except Exception as e:

            return None
        return local_path



    def delete_game(self, game_name):
        self.dialog_manager.show_delete_confirmation(game_name)

    def load_collection_from_csv(self):
        self.data_loader.load_collection_from_csv()





    def _on_webengine_initialized(self, temp_webengine):
        """Callback for WebEngine pre-initialization completion"""
        temp_webengine.deleteLater()

    def create_title_with_borders(self, text, style_dict, font_size=24):
        """Create a title widget using BorderedLabel for all cases, with styling from database."""
        # Apply title case transformation if specified
        title_case = style_dict.get('title_case', 'normal') if style_dict else 'normal'
        if title_case != 'normal':
            from text_case_utils import transform_text_case
            text = transform_text_case(text, title_case)
        
        # Always create a BorderedLabel, but conditionally apply borders
        label = BorderedLabel(text)
        
        # Get font properties from database
        font_path = style_dict.get('title_font_path') if style_dict else None
        title_color = style_dict.get('title_color', '#1F2937') if style_dict else '#1F2937'
        
        # Set font - either from database path or default
        if font_path and os.path.exists(font_path):
            font_id = QFontDatabase.addApplicationFont(font_path)
            if font_id != -1:
                font_family = QFontDatabase.applicationFontFamilies(font_id)[0]
                font = QFont(font_family, font_size, QFont.Weight.Bold)
            else:
                font = QFont('Segoe UI', font_size, QFont.Weight.Bold)
        else:
            font = QFont('Segoe UI', font_size, QFont.Weight.Bold)
        
        label.setFont(font)
        
        # Apply border properties if border color exists in database
        if style_dict and style_dict.get('title_border_color'):
            label.setBorderProperties(
                style_dict['title_border_color'],
                title_color,
                style_dict.get('title_border_thickness', 2)
            )
        else:
            # Set visible text color for immediate display, will be overridden by StyleManager
            label.setBorderProperties(
                QColor(0, 0, 0, 0),  # Transparent border
                QColor(255, 255, 255, 255),  # White text color for visibility
                0  # No border thickness
            )
        
        # Let the title inherit its background naturally (like the main title does)
        
        # Apply shadow color if available
        if style_dict and style_dict.get('title_shadow_color'):
            label.setShadowColor(style_dict['title_shadow_color'])

        # Set padding and border radius (default values from original QLabel styling)
        label.setPadding(10)  # 10px padding like the original
        label.setBorderRadius(5)  # 5px border radius like the original

        # Set alignment to left horizontally, middle vertically for better text positioning
        label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        return label

    def refresh_game_list_styling(self):
        """Refresh the styling of game list header and items based on current game's style settings."""
        if not hasattr(self, 'current_style_dict') or not self.current_style_dict:
            return
        
        # Refresh game list header styling
        if hasattr(self, 'game_list_header'):
            from text_case_utils import transform_text_case
            
            # Apply case transformation to header text
            game_list_header_case = self.current_style_dict.get('game_list_header_case', 'normal')
            if game_list_header_case != 'normal':
                original_text = "Game List"
                transformed_text = transform_text_case(original_text, game_list_header_case)
                self.game_list_header.setText(transformed_text)
            
            # Apply text backing color
            header_backing_color = self.current_style_dict.get('game_list_header_text_backing_color')
            if header_backing_color and hasattr(self.game_list_header, 'setBackgroundColor'):
                self.game_list_header.setBackgroundColor(header_backing_color)
        
        # Refresh game list items styling
        if hasattr(self, 'game_list_items'):
            from text_case_utils import transform_text_case
            
            game_list_item_case = self.current_style_dict.get('game_list_item_case', 'normal')
            if game_list_item_case != 'normal':
                for item in self.game_list_items:
                    # Get the original game name (without expansion count)
                    original_name = item.game_name
                    if item.expansion_count > 0:
                        original_display = f"{original_name} (+{item.expansion_count} expansions)"
                    else:
                        original_display = original_name
                    
                    # Apply case transformation
                    transformed_display = transform_text_case(original_display, game_list_item_case)
                    item.setText(transformed_display)
            
            # Apply text backing color to items
            item_backing_color = self.current_style_dict.get('game_list_item_text_backing_color')
            if item_backing_color:
                for item in self.game_list_items:
                    if hasattr(item, 'setBackgroundColor'):
                        item.setBackgroundColor(item_backing_color)

def main():
    app = QApplication(sys.argv)
    window = TableTopperApp()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
