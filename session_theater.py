#!/usr/bin/env python3
"""
Session Theater for TableTopper
Beautiful start/end session flows with game cover art and summaries.
"""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                              QPushButton, QFrame, QLineEdit, QTextEdit, QCheckBox)
from PyQt6.QtGui import QPixmap, QFont, QColor
from PyQt6.QtCore import Qt, pyqtSignal
from datetime import datetime


class SessionTheaterDialog(QDialog):
    """
    Beautiful session start/end dialog with game cover art.
    """
    
    session_saved = pyqtSignal(dict)  # Emits session data when saved
    
    def __init__(self, game_data, cover_path, mode='start', session_data=None, parent=None):
        """
        Args:
            game_data: Game database tuple
            cover_path: Path to game cover image
            mode: 'start' or 'end' session mode
            session_data: Dict with session info for 'end' mode
        """
        super().__init__(parent)
        self.game_data = game_data
        self.cover_path = cover_path
        self.mode = mode
        self.session_data = session_data or {}
        
        if mode == 'start':
            self.setWindowTitle(f"🎬 Start Playing - {game_data[1]}")
        else:
            self.setWindowTitle(f"🎬 Session Complete - {game_data[1]}")
        
        self.setModal(True)
        self.setMinimumSize(700, 600)
        
        self.init_ui()
        self.apply_styling()
    
    def init_ui(self):
        """Initialize the theater UI."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Hero section with cover art and game title
        hero_frame = QFrame()
        hero_frame.setObjectName("heroFrame")
        hero_layout = QVBoxLayout(hero_frame)
        hero_layout.setContentsMargins(40, 40, 40, 30)
        hero_layout.setSpacing(20)
        
        # Game title
        title_label = QLabel(self.game_data[1])
        title_label.setFont(QFont('Segoe UI', 32, QFont.Weight.Bold))
        title_label.setWordWrap(True)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero_layout.addWidget(title_label)
        
        # Cover art
        cover_label = QLabel()
        cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        if self.cover_path:
            pixmap = QPixmap(self.cover_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaledToHeight(250, Qt.TransformationMode.SmoothTransformation)
                cover_label.setPixmap(scaled_pixmap)
        else:
            cover_label.setText("🎲")
            cover_label.setFont(QFont('Segoe UI', 80))
        
        hero_layout.addWidget(cover_label)
        
        # Mode-specific message
        if self.mode == 'start':
            message_label = QLabel("🎬 Ready to play!")
            message_label.setFont(QFont('Segoe UI', 20, QFont.Weight.Bold))
        else:
            message_label = QLabel("✅ Session Complete!")
            message_label.setFont(QFont('Segoe UI', 24, QFont.Weight.Bold))
        
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero_layout.addWidget(message_label)
        
        main_layout.addWidget(hero_frame)
        
        # Form section
        form_frame = QFrame()
        form_frame.setObjectName("formFrame")
        form_layout = QVBoxLayout(form_frame)
        form_layout.setContentsMargins(40, 30, 40, 40)
        form_layout.setSpacing(15)
        
        if self.mode == 'start':
            self.create_start_form(form_layout)
        else:
            self.create_end_form(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setMinimumHeight(45)
        cancel_btn.setFont(QFont('Segoe UI', 14))
        cancel_btn.clicked.connect(self.reject)
        
        if self.mode == 'start':
            save_btn = QPushButton("🎬 Start Session")
        else:
            save_btn = QPushButton("💾 Save Session")
        
        save_btn.setMinimumHeight(45)
        save_btn.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        save_btn.clicked.connect(self.save_session)
        
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn, 1)
        form_layout.addLayout(button_layout)
        
        main_layout.addWidget(form_frame)
    
    def create_start_form(self, layout):
        """Create the start session form."""
        # Players
        layout.addWidget(QLabel("👥 Players:"))
        self.players_input = QLineEdit()
        self.players_input.setPlaceholderText("e.g., Alice, Bob, Charlie")
        self.players_input.setMinimumHeight(40)
        layout.addWidget(self.players_input)
        
        # Quick start message
        quick_msg = QLabel("💡 You can add duration and notes after playing!")
        quick_msg.setStyleSheet("color: #6B7280; font-size: 13px; font-style: italic;")
        layout.addWidget(quick_msg)
    
    def create_end_form(self, layout):
        """Create the end session form with summary."""
        # Summary card
        summary_frame = QFrame()
        summary_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(59, 130, 246, 0.1);
                border: 2px solid rgba(59, 130, 246, 0.3);
                border-radius: 8px;
                padding: 15px;
            }
        """)
        summary_layout = QVBoxLayout(summary_frame)
        
        # Date
        date_str = datetime.now().strftime("%B %d, %Y")
        date_label = QLabel(f"📅 {date_str}")
        date_label.setFont(QFont('Segoe UI', 14))
        summary_layout.addWidget(date_label)
        
        # Duration (if available)
        if 'duration' in self.session_data:
            duration_label = QLabel(f"⏱️ Duration: {self.session_data['duration']}")
            duration_label.setFont(QFont('Segoe UI', 14))
            summary_layout.addWidget(duration_label)
        
        # Players (if available)
        if 'players' in self.session_data:
            players_label = QLabel(f"👥 Players: {self.session_data['players']}")
            players_label.setFont(QFont('Segoe UI', 14))
            summary_layout.addWidget(players_label)
        
        layout.addWidget(summary_frame)
        layout.addSpacing(10)
        
        # Additional fields
        layout.addWidget(QLabel("👥 Players (optional):"))
        self.players_input = QLineEdit()
        self.players_input.setPlaceholderText("e.g., Alice, Bob, Charlie")
        self.players_input.setMinimumHeight(40)
        if 'players' in self.session_data:
            self.players_input.setText(self.session_data['players'])
        layout.addWidget(self.players_input)
        
        layout.addWidget(QLabel("⏱️ Duration (optional):"))
        self.duration_input = QLineEdit()
        self.duration_input.setPlaceholderText("e.g., 2h 30m")
        self.duration_input.setMinimumHeight(40)
        if 'duration' in self.session_data:
            self.duration_input.setText(self.session_data['duration'])
        layout.addWidget(self.duration_input)
        
        # Number of plays
        plays_layout = QHBoxLayout()
        plays_layout.addWidget(QLabel("🎲 Number of plays:"))
        self.plays_input = QLineEdit("1")
        self.plays_input.setMaximumWidth(80)
        self.plays_input.setMinimumHeight(40)
        self.plays_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        plays_layout.addWidget(self.plays_input)
        plays_layout.addStretch()
        layout.addLayout(plays_layout)
        
        # Incomplete checkbox
        self.incomplete_checkbox = QCheckBox("⚠️ Incomplete session (didn't finish)")
        layout.addWidget(self.incomplete_checkbox)
        
        layout.addWidget(QLabel("📝 Comments (optional):"))
        self.comments_input = QTextEdit()
        self.comments_input.setPlaceholderText("Winner, memorable moments, notes...")
        self.comments_input.setMaximumHeight(100)
        layout.addWidget(self.comments_input)
    
    def save_session(self):
        """Save the session data."""
        session_data = {
            'date': datetime.now().strftime("%Y-%m-%d"),
            'players': self.players_input.text().strip(),
        }
        
        if self.mode == 'end':
            session_data['duration'] = self.duration_input.text().strip()
            session_data['num_plays'] = int(self.plays_input.text()) if self.plays_input.text().isdigit() else 1
            session_data['incomplete'] = self.incomplete_checkbox.isChecked()
            session_data['comments'] = self.comments_input.toPlainText().strip()
        else:
            session_data['duration'] = ''
            session_data['num_plays'] = 1
            session_data['incomplete'] = False
            session_data['comments'] = ''
        
        self.session_saved.emit(session_data)
        self.accept()
    
    def apply_styling(self):
        """Apply beautiful styling to the dialog."""
        self.setStyleSheet("""
            QDialog {
                background-color: #1a1a1a;
            }
            #heroFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #2563eb, stop:1 #7c3aed);
            }
            #heroFrame QLabel {
                color: white;
            }
            #formFrame {
                background-color: white;
            }
            #formFrame QLabel {
                color: #374151;
                font-size: 14px;
                font-weight: bold;
            }
            QLineEdit, QTextEdit {
                border: 2px solid #E5E7EB;
                border-radius: 6px;
                padding: 8px;
                font-size: 14px;
                background-color: white;
            }
            QLineEdit:focus, QTextEdit:focus {
                border: 2px solid #3b82f6;
            }
            QPushButton {
                background-color: #6B7280;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 12px 24px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #4B5563;
            }
            QPushButton:default {
                background-color: #10b981;
            }
            QPushButton:default:hover {
                background-color: #059669;
            }
            QCheckBox {
                color: #374151;
                font-size: 14px;
            }
        """)
