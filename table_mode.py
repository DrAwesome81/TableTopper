#!/usr/bin/env python3
"""
Table Mode for TableTopper
Fullscreen at-table view for active gameplay sessions.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                              QPushButton, QFrame, QGridLayout, QSpacerItem, QSizePolicy)
from PyQt6.QtGui import QPixmap, QFont, QColor
from PyQt6.QtCore import Qt, QTimer, QTime, pyqtSignal
from datetime import datetime


class TableModeWindow(QWidget):
    """
    Fullscreen at-table view for active gameplay.
    Shows game art, timer, quick session logging, and achievements.
    """
    
    exit_requested = pyqtSignal()
    session_log_requested = pyqtSignal()
    
    def __init__(self, game_data, cover_path, parent=None):
        super().__init__(parent)
        self.game_data = game_data
        self.cover_path = cover_path
        self.session_start_time = None
        self.elapsed_time = QTime(0, 0, 0)
        self.timer_running = False
        
        self.setWindowTitle(f"🎲 Table Mode - {game_data[1]}")
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowMaximizeButtonHint)
        
        # Timer for play duration tracking
        self.play_timer = QTimer()
        self.play_timer.timeout.connect(self.update_timer_display)
        
        self.init_ui()
        
        # Apply immersive styling
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a1a;
                color: #ffffff;
            }
        """)
    
    def init_ui(self):
        """Initialize the table mode UI."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(30)
        
        # Top bar with exit button
        top_bar = QHBoxLayout()
        exit_btn = QPushButton("✕ Exit Table Mode")
        exit_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(220, 38, 38, 0.8);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(220, 38, 38, 1.0);
            }
        """)
        exit_btn.clicked.connect(self.exit_requested.emit)
        top_bar.addStretch()
        top_bar.addWidget(exit_btn)
        main_layout.addLayout(top_bar)
        
        # Center content area
        center_layout = QHBoxLayout()
        center_layout.setSpacing(40)
        
        # Left side - Game cover art
        cover_frame = QFrame()
        cover_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.05);
                border: 2px solid rgba(255, 255, 255, 0.2);
                border-radius: 12px;
                padding: 20px;
            }
        """)
        cover_layout = QVBoxLayout(cover_frame)
        
        self.cover_label = QLabel()
        self.cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cover_label.setMinimumSize(300, 400)
        
        if self.cover_path:
            pixmap = QPixmap(self.cover_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaledToHeight(400, Qt.TransformationMode.SmoothTransformation)
                self.cover_label.setPixmap(scaled_pixmap)
        else:
            self.cover_label.setText("🎲\nNo Cover Art")
            self.cover_label.setStyleSheet("font-size: 32px; color: rgba(255, 255, 255, 0.5);")
        
        cover_layout.addWidget(self.cover_label)
        center_layout.addWidget(cover_frame)
        
        # Right side - Game info and controls
        info_frame = QFrame()
        info_frame.setMinimumWidth(500)
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(25)
        
        # Game title
        title_label = QLabel(self.game_data[1])
        title_label.setFont(QFont('Segoe UI', 36, QFont.Weight.Bold))
        title_label.setWordWrap(True)
        title_label.setStyleSheet("color: #ffffff; padding: 10px;")
        info_layout.addWidget(title_label)
        
        # Play timer section
        timer_frame = QFrame()
        timer_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(59, 130, 246, 0.15);
                border: 2px solid rgba(59, 130, 246, 0.4);
                border-radius: 12px;
                padding: 20px;
            }
        """)
        timer_layout = QVBoxLayout(timer_frame)
        
        timer_title = QLabel("⏱️ Play Duration")
        timer_title.setFont(QFont('Segoe UI', 18, QFont.Weight.Bold))
        timer_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        timer_layout.addWidget(timer_title)
        
        self.timer_display = QLabel("00:00:00")
        self.timer_display.setFont(QFont('Courier New', 48, QFont.Weight.Bold))
        self.timer_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.timer_display.setStyleSheet("color: #3b82f6;")
        timer_layout.addWidget(self.timer_display)
        
        timer_controls = QHBoxLayout()
        self.start_timer_btn = QPushButton("▶️ Start")
        self.pause_timer_btn = QPushButton("⏸️ Pause")
        self.reset_timer_btn = QPushButton("🔄 Reset")
        
        for btn in [self.start_timer_btn, self.pause_timer_btn, self.reset_timer_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background-color: rgba(59, 130, 246, 0.3);
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 10px 20px;
                    font-size: 14px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: rgba(59, 130, 246, 0.5);
                }
            """)
        
        self.start_timer_btn.clicked.connect(self.start_timer)
        self.pause_timer_btn.clicked.connect(self.pause_timer)
        self.reset_timer_btn.clicked.connect(self.reset_timer)
        self.pause_timer_btn.setEnabled(False)
        
        timer_controls.addWidget(self.start_timer_btn)
        timer_controls.addWidget(self.pause_timer_btn)
        timer_controls.addWidget(self.reset_timer_btn)
        timer_layout.addLayout(timer_controls)
        
        info_layout.addWidget(timer_frame)
        
        # Quick actions
        actions_frame = QFrame()
        actions_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(16, 185, 129, 0.15);
                border: 2px solid rgba(16, 185, 129, 0.4);
                border-radius: 12px;
                padding: 20px;
            }
        """)
        actions_layout = QVBoxLayout(actions_frame)
        
        log_session_btn = QPushButton("📝 Log Session")
        log_session_btn.setFont(QFont('Segoe UI', 16, QFont.Weight.Bold))
        log_session_btn.setMinimumHeight(60)
        log_session_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(16, 185, 129, 0.8);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 15px;
                font-size: 18px;
            }
            QPushButton:hover {
                background-color: rgba(16, 185, 129, 1.0);
            }
        """)
        log_session_btn.clicked.connect(self.log_session_clicked)
        actions_layout.addWidget(log_session_btn)
        
        info_layout.addWidget(actions_frame)
        
        # Achievements glance
        achievements_frame = QFrame()
        achievements_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(245, 158, 11, 0.15);
                border: 2px solid rgba(245, 158, 11, 0.4);
                border-radius: 12px;
                padding: 20px;
            }
        """)
        achievements_layout = QVBoxLayout(achievements_frame)
        
        ach_title = QLabel("🏆 Achievements")
        ach_title.setFont(QFont('Segoe UI', 16, QFont.Weight.Bold))
        achievements_layout.addWidget(ach_title)
        
        self.achievements_label = QLabel("Loading achievements...")
        self.achievements_label.setWordWrap(True)
        self.achievements_label.setStyleSheet("color: rgba(255, 255, 255, 0.8);")
        achievements_layout.addWidget(self.achievements_label)
        
        info_layout.addWidget(achievements_frame)
        
        info_layout.addStretch()
        center_layout.addWidget(info_frame)
        
        main_layout.addLayout(center_layout, 1)
        
        # Load achievements
        self.load_achievements_summary()
    
    def start_timer(self):
        """Start the play timer."""
        if not self.timer_running:
            self.timer_running = True
            self.session_start_time = datetime.now()
            self.play_timer.start(1000)  # Update every second
            self.start_timer_btn.setEnabled(False)
            self.pause_timer_btn.setEnabled(True)
    
    def pause_timer(self):
        """Pause the play timer."""
        if self.timer_running:
            self.timer_running = False
            self.play_timer.stop()
            self.start_timer_btn.setEnabled(True)
            self.pause_timer_btn.setEnabled(False)
    
    def reset_timer(self):
        """Reset the play timer."""
        self.pause_timer()
        self.elapsed_time = QTime(0, 0, 0)
        self.timer_display.setText("00:00:00")
        self.session_start_time = None
        self.start_timer_btn.setEnabled(True)
    
    def update_timer_display(self):
        """Update the timer display."""
        self.elapsed_time = self.elapsed_time.addSecs(1)
        self.timer_display.setText(self.elapsed_time.toString("HH:mm:ss"))
    
    def get_elapsed_duration(self):
        """Get the elapsed time as a formatted string."""
        hours = self.elapsed_time.hour()
        minutes = self.elapsed_time.minute()
        
        if hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"
    
    def log_session_clicked(self):
        """Handle log session button click."""
        # Pause timer if running
        if self.timer_running:
            self.pause_timer()
        
        self.session_log_requested.emit()
    
    def load_achievements_summary(self):
        """Load and display achievements summary."""
        try:
            import json
            achievements = json.loads(self.game_data[6])
            
            total = len(achievements)
            unlocked = sum(1 for ach in achievements if ach.get('unlocked', False))
            
            if total > 0:
                percentage = (unlocked / total) * 100
                summary = f"{unlocked} of {total} unlocked ({percentage:.0f}%)"
                
                if unlocked == total:
                    summary += "\n🎉 All achievements complete!"
                elif unlocked == 0:
                    summary += "\n🔒 No achievements unlocked yet"
                else:
                    summary += f"\n💪 Keep playing to unlock more!"
            else:
                summary = "No achievements defined for this game"
            
            self.achievements_label.setText(summary)
            
        except (json.JSONDecodeError, TypeError, IndexError):
            self.achievements_label.setText("No achievement data available")
