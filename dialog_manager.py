#!/usr/bin/env python3
"""
Dialog Manager for TableTopper
Handles all dialog creation and management functionality.
"""

from PyQt6.QtWidgets import (QDialog, QFormLayout, QLineEdit, QTextEdit, 
                             QPushButton, QHBoxLayout, QDateEdit, QSpinBox, 
                             QComboBox, QMessageBox, QCheckBox)
from PyQt6.QtCore import QDate
import json


class DialogManager:
    """Manages all dialog creation and interactions for the TableTopper application."""
    
    def __init__(self, parent, conn, button_stylesheet):
        self.parent = parent
        self.conn = conn
        self.button_stylesheet = button_stylesheet

    def show_add_game_dialog(self):
        """Shows the Add New Game dialog."""
        dialog = QDialog(self.parent)
        dialog.setWindowTitle("Add New Game")
        layout = QFormLayout(dialog)
        
        # Game name input
        name_input = QLineEdit()
        layout.addRow("Game Name:", name_input)
        
        # Description input
        desc_input = QTextEdit()
        desc_input.setMaximumHeight(100)
        layout.addWidget(desc_input)
        
        # Cover image URL input
        cover_input = QLineEdit()
        layout.addRow("Cover Image URL:", cover_input)
        
        # Manual URL input
        manual_input = QLineEdit()
        layout.addWidget(manual_input)
        
        # Theme selection
        theme_combo = QComboBox()
        theme_combo.addItems(['default', 'fantasy', 'medical', 'horror', 'survival', 'family'])
        layout.addRow("Theme:", theme_combo)
        
        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(lambda: self.save_game(
            name_input.text(), desc_input.toPlainText(), cover_input.text(), 
            manual_input.text(), theme_combo.currentText(), dialog))
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.close)
        button_layout.addWidget(cancel_btn)
        
        layout.addRow(button_layout)
        dialog.exec()

    def save_game(self, name, description, cover_url, manual_url, theme, dialog):
        """Saves a new game to the database."""
        if not name:
            QMessageBox.warning(dialog, "Error", "Game name is required!")
            return
        
        try:
            cursor = self.conn.cursor()
            
            # Generate slug from name
            slug = name.lower().replace(' ', '-').replace(':', '').replace('(', '').replace(')', '').replace(',', '').replace('–', '-').replace('&', 'and')
            
            # Create default achievements
            achievements = json.dumps([
                {'id': 'first_play', 'name': 'First Play', 'description': 'Play the game for the first time', 'unlocked': False},
                {'id': 'master', 'name': 'Master', 'description': 'Win the game', 'unlocked': False},
                {'id': 'collector', 'name': 'Collector', 'description': 'Add this game to your collection', 'unlocked': True}
            ])
            
            # Insert the game
            cursor.execute("INSERT INTO games (slug, name, description, cover_url, manual_url, theme, achievements, base_game, is_expansion) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                         (slug, name, description, cover_url, manual_url, theme, achievements, name, 0))
            
            self.conn.commit()
            QMessageBox.information(dialog, "Success", f"Game '{name}' added successfully!")
            dialog.close()
            self.parent.load_games()
            
        except Exception as e:
            QMessageBox.critical(dialog, "Error", f"Failed to add game: {str(e)}")

    def show_log_session_dialog(self, current_game):
        """Shows the Log New Session dialog."""
        if not current_game:
            QMessageBox.warning(self.parent, "No Game Selected", "Please select a game first.")
            return
        
        dialog = QDialog(self.parent)
        dialog.setWindowTitle("Log New Session")
        layout = QFormLayout(dialog)
        
        # Date input
        date_input = QDateEdit()
        date_input.setDate(QDate.currentDate())
        layout.addRow("Date:", date_input)
        
        # Players input
        players_input = QLineEdit()
        layout.addRow("Players:", players_input)
        
        # Duration input
        duration_input = QLineEdit()
        duration_input.setPlaceholderText("e.g. 45 minutes, 1.5 hours")
        layout.addRow("Duration:", duration_input)
        
        # Number of plays input
        num_plays_input = QSpinBox()
        num_plays_input.setRange(1, 10)
        num_plays_input.setValue(1)
        layout.addRow("Number of Plays:", num_plays_input)
        
        # Incomplete checkbox
        incomplete_input = QCheckBox()
        layout.addRow("Incomplete:", incomplete_input)
        
        # Comments input
        comments_input = QTextEdit()
        comments_input.setMaximumHeight(100)
        comments_input.setPlaceholderText("Optional comments about the session...")
        layout.addRow("Comments:", comments_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save Session")
        save_btn.clicked.connect(lambda: self.save_session(
            current_game[0], date_input.date().toString("yyyy-MM-dd"), 
            players_input.text(), duration_input.text(), 
            num_plays_input.value(), incomplete_input.isChecked(), 
            comments_input.toPlainText(), dialog))
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.close)
        button_layout.addWidget(cancel_btn)
        
        layout.addRow(button_layout)
        dialog.exec()

    def save_session(self, game_id, date, players, duration, num_plays, incomplete, comments, dialog):
        """Saves a new session to the database."""
        if not players:
            QMessageBox.warning(dialog, "Error", "Players are required!")
            return
        
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO sessions (game_id, date, players, duration, num_plays, incomplete, comments) 
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (game_id, date, players, duration, num_plays, 1 if incomplete else 0, comments))
            
            self.conn.commit()
            QMessageBox.information(dialog, "Success", "Session logged successfully!")
            dialog.close()
            self.parent.update_tabs()
            
        except Exception as e:
            QMessageBox.critical(dialog, "Error", f"Failed to log session: {str(e)}")

    def show_edit_session_dialog(self, current_game, session_id, date, players, duration, num_plays, incomplete, comments):
        """Shows the Edit Session dialog with pre-filled values."""
        if not current_game:
            QMessageBox.warning(self.parent, "No Game Selected", "Please select a game first.")
            return
        
        dialog = QDialog(self.parent)
        dialog.setWindowTitle("Edit Session")
        layout = QFormLayout(dialog)
        
        # Date input (pre-filled)
        date_input = QDateEdit()
        date_input.setDate(QDate.fromString(date, "yyyy-MM-dd"))
        layout.addRow("Date:", date_input)
        
        # Players input (pre-filled)
        players_input = QLineEdit()
        players_input.setText(players)
        layout.addRow("Players:", players_input)
        
        # Duration input (pre-filled)
        duration_input = QLineEdit()
        duration_input.setText(duration)
        duration_input.setPlaceholderText("e.g. 45 minutes, 1.5 hours")
        layout.addRow("Duration:", duration_input)
        
        # Number of plays input (pre-filled)
        num_plays_input = QSpinBox()
        num_plays_input.setRange(1, 10)
        num_plays_input.setValue(num_plays)
        layout.addRow("Number of Plays:", num_plays_input)
        
        # Incomplete checkbox (pre-filled)
        incomplete_input = QCheckBox()
        incomplete_input.setChecked(incomplete)
        layout.addRow("Incomplete:", incomplete_input)
        
        # Comments input (pre-filled)
        comments_input = QTextEdit()
        comments_input.setMaximumHeight(100)
        comments_input.setPlaceholderText("Optional comments about the session...")
        comments_input.setPlainText(comments)
        layout.addRow("Comments:", comments_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Update Session")
        save_btn.clicked.connect(lambda: self.update_session(
            session_id,
            date_input.date().toString("yyyy-MM-dd"), 
            players_input.text(), duration_input.text(), 
            num_plays_input.value(), incomplete_input.isChecked(), 
            comments_input.toPlainText(), dialog))
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.close)
        button_layout.addWidget(cancel_btn)
        
        layout.addRow(button_layout)
        dialog.exec()

    def update_session(self, session_id, new_date, new_players, new_duration, new_num_plays, new_incomplete, new_comments, dialog):
        """Updates an existing session in the database."""
        if not new_players:
            QMessageBox.warning(dialog, "Error", "Players are required!")
            return
        
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                UPDATE sessions 
                SET date = ?, players = ?, duration = ?, num_plays = ?, incomplete = ?, comments = ?
                WHERE id = ?
            """, (new_date, new_players, new_duration, new_num_plays, 1 if new_incomplete else 0, new_comments, session_id))
            
            if cursor.rowcount > 0:
                self.conn.commit()
                QMessageBox.information(dialog, "Success", "Session updated successfully!")
                dialog.close()
                self.parent.update_tabs()
            else:
                QMessageBox.warning(dialog, "Warning", "Session not found in database.")
            
        except Exception as e:
            QMessageBox.critical(dialog, "Error", f"Failed to update session: {str(e)}")

    def show_delete_confirmation(self, game_name):
        """Shows the delete game confirmation dialog."""
        reply = QMessageBox.question(self.parent, "Confirm Deletion", 
                                     f"Are you sure you want to delete '{game_name}'?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, 
                                     QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            cursor = self.conn.cursor()
            # Delete the base game and all its expansions
            cursor.execute("DELETE FROM games WHERE base_game = ?", (game_name,))
            self.conn.commit()
            self.parent.load_games()
            QMessageBox.information(self.parent, "Game Deleted", 
                                    f"'{game_name}' and all its expansions have been deleted.")
