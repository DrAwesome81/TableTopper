#!/usr/bin/env python3
"""
Shelf Mode Widget for TableTopper
Displays game collection as a visual grid of box covers.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QScrollArea, 
                              QLabel, QFrame, QPushButton, QGridLayout, QSizePolicy)
from PyQt6.QtGui import QPixmap, QFont, QPainter, QColor
from PyQt6.QtCore import Qt, pyqtSignal, QSize


class GameCoverWidget(QLabel):
    """
    A clickable game cover thumbnail for the shelf view.
    """
    clicked = pyqtSignal(str)  # Emits game_name when clicked
    
    def __init__(self, game_name, cover_path, expansion_count=0, parent=None):
        super().__init__(parent)
        self.game_name = game_name
        self.cover_path = cover_path
        self.expansion_count = expansion_count
        self.is_hovered = False
        
        self.setFixedSize(150, 210)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("""
            GameCoverWidget {
                background-color: rgba(0, 0, 0, 0.2);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                padding: 5px;
            }
        """)
        
        # Load and scale the cover image
        self.load_cover()
        
        # Enable mouse tracking for hover effects
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
    
    def load_cover(self):
        """Load and display the cover image."""
        if self.cover_path:
            pixmap = QPixmap(self.cover_path)
            if not pixmap.isNull():
                # Scale to fit within widget while maintaining aspect ratio
                scaled_pixmap = pixmap.scaled(
                    140, 190, 
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.setPixmap(scaled_pixmap)
            else:
                self.set_placeholder()
        else:
            self.set_placeholder()
    
    def set_placeholder(self):
        """Show placeholder when no cover is available."""
        self.setText("No cover\n" + self.game_name[:20])
        self.setWordWrap(True)
        self.setStyleSheet("""
            GameCoverWidget {
                background-color: rgba(100, 100, 100, 0.5);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                color: white;
                font-size: 12px;
                padding: 10px;
            }
        """)
    
    def mousePressEvent(self, event):
        """Handle click to select game."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.game_name)
        super().mousePressEvent(event)
    
    def enterEvent(self, event):
        """Handle mouse hover."""
        self.is_hovered = True
        self.setStyleSheet("""
            GameCoverWidget {
                background-color: rgba(255, 255, 255, 0.3);
                border: 3px solid rgba(255, 255, 255, 0.8);
                border-radius: 8px;
                padding: 4px;
            }
        """)
        super().enterEvent(event)
    
    def leaveEvent(self, event):
        """Handle mouse leave."""
        self.is_hovered = False
        self.setStyleSheet("""
            GameCoverWidget {
                background-color: rgba(0, 0, 0, 0.2);
                border: 2px solid rgba(255, 255, 255, 0.3);
                border-radius: 8px;
                padding: 5px;
            }
        """)
        super().leaveEvent(event)
    
    def paintEvent(self, event):
        """Custom paint to add expansion badge."""
        super().paintEvent(event)
        
        if self.expansion_count > 0:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            
            # Draw badge in top-right corner
            badge_size = 30
            x = self.width() - badge_size - 5
            y = 5
            
            # Badge background
            painter.setBrush(QColor(220, 38, 38, 220))  # Red badge
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(x, y, badge_size, badge_size)
            
            # Badge text
            painter.setPen(QColor(255, 255, 255))
            painter.setFont(QFont('Arial', 10, QFont.Weight.Bold))
            painter.drawText(x, y, badge_size, badge_size, 
                           Qt.AlignmentFlag.AlignCenter, f"+{self.expansion_count}")


class ShelfView(QWidget):
    """
    Visual shelf/grid view of game covers.
    """
    game_selected = pyqtSignal(str)  # Emits game_name when a game is selected
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.game_covers = []
        self.init_ui()
    
    def init_ui(self):
        """Initialize the shelf view UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Create scroll area for the shelf
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
        """)
        
        # Create container for the grid
        self.shelf_container = QWidget()
        self.shelf_layout = QGridLayout(self.shelf_container)
        self.shelf_layout.setContentsMargins(10, 10, 10, 10)
        self.shelf_layout.setSpacing(15)
        self.shelf_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        
        self.scroll_area.setWidget(self.shelf_container)
        layout.addWidget(self.scroll_area)
    
    def load_games(self, games_data):
        """
        Load games into the shelf view.
        
        Args:
            games_data: List of tuples (game_name, cover_path, expansion_count)
        """
        # Clear existing covers
        self.clear()
        
        # Calculate how many columns to show (3 covers per row for 500px wide sidebar)
        columns = 3
        
        # Add game covers to the grid
        for idx, (game_name, cover_path, expansion_count) in enumerate(games_data):
            cover_widget = GameCoverWidget(game_name, cover_path, expansion_count)
            cover_widget.clicked.connect(self.game_selected.emit)
            
            row = idx // columns
            col = idx % columns
            self.shelf_layout.addWidget(cover_widget, row, col)
            self.game_covers.append(cover_widget)
        
        # Add stretch to bottom to prevent covers from spreading out
        self.shelf_layout.setRowStretch(len(games_data) // columns + 1, 1)
    
    def clear(self):
        """Clear all game covers from the shelf."""
        for cover in self.game_covers:
            cover.setParent(None)
            cover.deleteLater()
        self.game_covers.clear()
    
    def set_gradient_background(self, primary_color, secondary_color):
        """Apply gradient background to match game theme."""
        self.scroll_area.setStyleSheet(f"""
            QScrollArea {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {primary_color}, stop:1 {secondary_color});
                border: 1px solid rgba(255, 255, 255, 0.3);
            }}
        """)
