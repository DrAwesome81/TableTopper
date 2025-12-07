#!/usr/bin/env python3
"""
Style Manager for TableTopper
Handles all game-specific styling including gradients, colors, fonts, shadows, and images.
"""

import os
from PyQt6.QtWidgets import QApplication, QGraphicsDropShadowEffect, QGraphicsTextItem, QLabel, QWidget
from PyQt6.QtGui import QPixmap, QFont, QColor, QFontDatabase, QPen, QBrush, QPainter
from PyQt6.QtCore import Qt, QUrl, QSize, QPoint, QRect, QMargins


class BorderedTextItem(QGraphicsTextItem):
    """Custom QGraphicsTextItem that draws text with borders."""
    
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.border_color = QColor(0, 0, 0, 255)  # Default black border
        self.border_thickness = 2  # Default 2px border
        self.main_color = QColor(255, 255, 255, 255)  # Default white text
        
    def setBorderProperties(self, border_color, main_color, border_thickness):
        """Set the border properties for the text."""
        self.border_color = QColor(border_color) if border_color else QColor(0, 0, 0, 255)
        self.main_color = QColor(main_color) if main_color else QColor(255, 255, 255, 255)
        self.border_thickness = border_thickness if border_thickness else 2
        
    def paint(self, painter, option, widget):
        """Custom paint method to draw text with borders."""
        # Set up the painter
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        
        # Get the text and bounding rectangle
        text = self.toPlainText()
        rect = self.boundingRect()
        
        # Draw border text multiple times based on thickness
        thickness = self.border_thickness
        painter.setPen(QPen(self.border_color))
        
        # Draw border text at all offset positions
        for dx in range(-thickness, thickness + 1):
            for dy in range(-thickness, thickness + 1):
                if dx != 0 or dy != 0:  # Skip center position
                    painter.drawText(rect.adjusted(dx, dy, dx, dy), 
                                   Qt.AlignmentFlag.AlignCenter, text)
        
        # Draw main text on top
        painter.setPen(QPen(self.main_color))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)


class StyleManager:
    """Manages all styling operations for the TableTopper application."""
    
    def __init__(self, parent):
        self.parent = parent

    def apply_game_style(self, style_data):
        """Applies game-specific styling to the UI."""
        # Convert tuple to dictionary with column names for clarity
        # Get column names from the database cursor description
        cursor = self.parent.conn.cursor()
        cursor.execute("PRAGMA table_info(game_styles)")
        columns_info = cursor.fetchall()
        columns = [col[1] for col in columns_info]
        
        # Create dictionary with defaults for missing columns
        style_dict = dict(zip(columns, style_data))
        style_dict.setdefault('text_backing_color', "rgba(0, 0, 0, 0.0)")
        style_dict.setdefault('campaign_layout', None)
        style_dict.setdefault('campaign_data', None)
        style_dict.setdefault('title_shadow_color', None)
        style_dict.setdefault('content_shadow_color', None)
        style_dict.setdefault('title_border_color', None)
        style_dict.setdefault('content_border_color', None)
        style_dict.setdefault('title_border_thickness', 2)
        style_dict.setdefault('content_border_thickness', 1)
        
        # Store the complete style dict for title creation
        self.parent.current_style_dict = style_dict
        
        # Apply styling in focused steps
        self.apply_gradients_and_colors(style_dict)
        self.apply_fonts(style_dict)
        self.apply_text_colors(style_dict)
        self.apply_text_effects(style_dict)
        
        self.apply_images(style_dict)
        
        # Handle campaign tab if layout data exists
        if style_dict['campaign_layout']:
            self.parent.create_or_update_campaign_tab(style_dict['campaign_layout'], style_dict['campaign_data'])
        else:
            self.parent.remove_campaign_tab_if_exists()

    def apply_gradients_and_colors(self, style_dict):
        """Apply gradient backgrounds and colors to main UI elements."""
        primary_color = style_dict['primary_color']
        secondary_color = style_dict['secondary_color']
        text_color = style_dict['text_color']
        
        if not (primary_color and secondary_color):
            return
            
        

        
        # Apply gradient to game list (only if it exists)
        if hasattr(self.parent, 'game_list'):
            self.parent.game_list.setStyleSheet(f"""
                QListWidget {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 {primary_color}, stop:1 {secondary_color});
                    color: {text_color or '#FFFFFF'};
                    border: none;
                    selection-background-color: rgba(255, 255, 255, 0.2);
                }}
            """)
        
        # Apply gradient to game list header (only if UI exists)
        if hasattr(self.parent, 'findChildren'):
            from PyQt6.QtWidgets import QLabel
            for child in self.parent.findChildren(QLabel):
                if child.text() == "Game List":
                    child.setStyleSheet(f"""
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                            stop:0 {primary_color}, stop:1 {secondary_color});
                        color: {text_color or '#FFFFFF'};
                        border: 1px solid rgba(255, 255, 255, 0.3);
                        border-bottom: none;
                        font-weight: bold;
                        font-size: 14px;
                        padding: 10px;
                    """)
                    break
        
        # Apply gradient to tabs
        tab_style = f"""
            QTabBar::tab {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {primary_color}, stop:1 {secondary_color});
                color: {text_color or '#FFFFFF'} !important;
                padding: 10px;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-bottom: none;
            }}
            QTabBar::tab:selected {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {secondary_color}, stop:1 {primary_color});
                border-bottom: 1px solid rgba(255, 255, 255, 0.5);
                color: {text_color or '#FFFFFF'} !important;
            }}
            QTabBar::tab:hover {{
                color: {text_color or '#FFFFFF'} !important;
            }}
            QTabWidget::pane {{ background: transparent; }}
            QTabWidget QWidget {{ background: transparent; }}
            QTabWidget QScrollArea {{ background: transparent; }}
            QTabWidget QFrame {{ background: transparent; }}
        """
        self.parent.tabs.setStyleSheet(tab_style)
        
        # Force apply text color to tab bar
        if text_color and self.parent.tabs.tabBar():
            self.parent.tabs.tabBar().setStyleSheet(f"""
                QTabBar::tab {{ color: {text_color} !important; }}
                QTabBar::tab:selected {{ color: {text_color} !important; }}
                QTabBar::tab:hover {{ color: {text_color} !important; }}
            """)


    def apply_text_colors(self, style_dict):
        """Apply title and text colors to UI elements with optional text backing."""

        title_color = style_dict['title_color']
        text_color = style_dict['text_color']
        text_backing_color = style_dict['text_backing_color']
        

        
        if not (title_color or text_color):
            return
            
        # Apply title colors with backing
        if title_color:
            if hasattr(self.parent, 'title_label'):
                
                # Apply shadow styling via BorderedLabel methods
                if hasattr(self.parent.title_label, 'setShadowColor') and style_dict.get('title_shadow_color'):
                    self.parent.title_label.setShadowColor(style_dict['title_shadow_color'])
                    # Set shadow offset directly on the property
                    self.parent.title_label.shadow_offset = 3
                
                self.parent.title_label.setStyleSheet(f"color: {title_color}; background-color: {text_backing_color}; padding: 10px; border-radius: 5px;")
                
                # Reapply shadow after stylesheet to ensure it's not overridden
                if hasattr(self.parent.title_label, 'setShadowColor') and style_dict.get('title_shadow_color'):
                    self.parent.title_label.setShadowColor(style_dict['title_shadow_color'])
                    self.parent.title_label.shadow_offset = 3
            if hasattr(self.parent, 'main_title'):
                # Apply shadow styling via BorderedLabel methods
                if hasattr(self.parent.main_title, 'setShadowColor') and style_dict.get('title_shadow_color'):
                    self.parent.main_title.setShadowColor(style_dict['title_shadow_color'])
                    # Set shadow offset directly on the property
                    self.parent.main_title.shadow_offset = 3
                
                self.parent.main_title.setStyleSheet(f"color: {title_color}; background-color: {text_backing_color}; padding: 10px; border-radius: 5px;")
                
                # Reapply shadow after stylesheet to ensure it's not overridden
                if hasattr(self.parent.main_title, 'setShadowColor') and style_dict.get('title_shadow_color'):
                    self.parent.main_title.setShadowColor(style_dict['title_shadow_color'])
                    self.parent.main_title.shadow_offset = 3
        
        # Apply text colors
        if text_color:
            # Game info elements
            if hasattr(self.parent, 'desc_label'):
                stylesheet = f"color: {text_color}; background-color: {text_backing_color}; padding: 10px; border-radius: 5px;"
                self.parent.desc_label.setStyleSheet(stylesheet)
            if hasattr(self.parent, 'cover_counter_label'):
                self.parent.cover_counter_label.setStyleSheet(f"color: {text_color}; background-color: {text_backing_color}; padding: 5px; border-radius: 3px;")
            
            # Theme and expansions labels
            if hasattr(self.parent, 'theme_label'):
                self.parent.theme_label.setStyleSheet(f"color: {text_color}; background-color: {text_backing_color}; padding: 8px; border-radius: 5px;")
            if hasattr(self.parent, 'expansions_label'):
                self.parent.expansions_label.setStyleSheet(f"color: {text_color}; background-color: {text_backing_color}; padding: 8px; border-radius: 5px;")
            
            # Sessions table
            if hasattr(self.parent, 'sessions_table'):

                self.parent.sessions_table.setStyleSheet(f"""
                    QTableWidget {{ 
                        background-color: {text_backing_color}; 
                        gridline-color: {text_color}; 
                        color: {text_color};
                        border-radius: 5px;
                        padding: 5px;
                    }}
                    QTableWidget::item {{ 
                        background-color: transparent; 
                        color: {text_color}; 
                        padding: 8px;
                    }}
                    QTableWidget::item:selected {{ 
                        background-color: rgba(255, 255, 255, 0.2); 
                        color: {text_color}; 
                    }}
                    QHeaderView::section {{ 
                        background-color: {text_backing_color}; 
                        color: {text_color}; 
                        border: 1px solid {text_color}; 
                        padding: 8px;
                    }}
                """)

                
                # Reapply word wrap and other table properties that might be lost
                self.parent.sessions_table.setWordWrap(True)
                self.parent.sessions_table.setTextElideMode(Qt.TextElideMode.ElideRight)
                self.parent.sessions_table.setFont(self.parent.content_font if hasattr(self.parent, 'content_font') else QFont('Segoe UI', 12))
                # Don't resize rows here - let the main update_tabs function handle it after layout settles
                # self.parent.sessions_table.resizeRowsToContents()
            
            # Rules Chat elements
            if hasattr(self.parent, 'chat_display'):
                self.parent.chat_display.setStyleSheet(f"background-color: {text_backing_color}; border: 1px solid #E5E7EB; color: {text_color}; border-radius: 5px; padding: 10px;")
            if hasattr(self.parent, 'chat_input'):
                self.parent.chat_input.setStyleSheet(f"border: 1px solid #E5E7EB; padding: 8px; color: {text_color}; background-color: {text_backing_color}; border-radius: 5px;")
            
            # Rules and References elements
            if hasattr(self.parent, 'references_list'):
                self.parent.references_list.setStyleSheet(f"""
                    QListWidget {{ 
                        background-color: {text_backing_color}; 
                        color: {text_color}; 
                        border: 1px solid #E5E7EB;
                        border-radius: 5px;
                        padding: 5px;
                    }}
                    QListWidget::item {{ 
                        background-color: transparent; 
                        color: {text_color}; 
                        padding: 8px;
                        border-radius: 3px;
                    }}
                    QListWidget::item:selected {{ 
                        background-color: rgba(255, 255, 255, 0.2); 
                        color: {text_color}; 
                    }}
                """)
            
            # Campaign/Progress elements
            if hasattr(self.parent, 'progress_list'):
                self.parent.progress_list.setStyleSheet(f"""
                    QListWidget {{ 
                        background-color: {text_backing_color}; 
                        color: {text_color}; 
                        border: 1px solid #E5E7EB;
                        border-radius: 5px;
                        padding: 5px;
                    }}
                    QListWidget::item {{ 
                        background-color: transparent; 
                        color: {text_color}; 
                        padding: 8px;
                        border-radius: 3px;
                    }}
                    QListWidget::item:selected {{ 
                        background-color: rgba(255, 255, 255, 0.2); 
                        color: {text_color}; 
                    }}
                """)
            if hasattr(self.parent, 'progress_pdf_viewer'):
                self.parent.progress_pdf_viewer.setStyleSheet(f"color: {text_color}; background-color: {text_backing_color}; border: 1px solid #E5E7EB; padding: 20px; border-radius: 5px;")
            
            if hasattr(self.parent, 'pdf_viewer'):
                self.parent.pdf_viewer.setStyleSheet(f"color: {text_color}; background-color: {text_backing_color}; border: 1px solid #E5E7EB; padding: 20px; border-radius: 5px;")
            
            # Achievements scroll area
            if hasattr(self.parent, 'achievements_tab'):
                # Find the scroll area within the achievements tab
                from PyQt6.QtWidgets import QScrollArea
                scroll_areas = self.parent.achievements_tab.findChildren(QScrollArea)
                if scroll_areas:
                    scroll_areas[0].setStyleSheet(f"""
                        QScrollArea {{ 
                            background-color: {text_backing_color}; 
                            border: 1px solid #E5E7EB;
                            border-radius: 5px;
                            padding: 5px;
                        }}
                        QScrollArea QWidget {{ 
                            background-color: transparent; 
                            color: {text_color};
                        }}
                    """)
        


    def apply_text_backing_to_new_elements(self, text_color, text_backing_color):
        """Apply text backing to newly created elements like campaign tab widgets."""
        if not text_color:
            return
            
        # Campaign/Progress elements (called after campaign tab is created)
        if hasattr(self.parent, 'progress_list'):
            self.parent.progress_list.setStyleSheet(f"""
                QListWidget {{ 
                    background-color: {text_backing_color}; 
                    color: {text_color}; 
                    border: 1px solid #E5E7EB;
                    border-radius: 5px;
                    padding: 5px;
                }}
                QListWidget::item {{ 
                    background-color: transparent; 
                    color: {text_color}; 
                    padding: 8px;
                    border-radius: 3px;
                }}
                QListWidget::item:selected {{ 
                    background-color: rgba(255, 255, 255, 0.2); 
                    color: {text_color}; 
                }}
            """)

        
        if hasattr(self.parent, 'progress_pdf_viewer'):
            self.parent.progress_pdf_viewer.setStyleSheet(f"color: {text_color}; background-color: {text_backing_color}; border: 1px solid #E5E7EB; padding: 20px; border-radius: 5px;")


    def apply_text_effects(self, style_dict):
        """Apply text effects - only shadows now, borders handled in main app."""
        
        # Always apply drop shadows (this will clear existing shadows and apply new ones if specified)
        self.apply_drop_shadows(style_dict.get('title_shadow_color'), style_dict.get('content_shadow_color'), style_dict['title_color'], style_dict['text_color'])






    


    def apply_drop_shadows(self, title_shadow_color, content_shadow_color, title_color, text_color):
        """Apply drop shadows to text elements using BorderedLabel setShadowColor method."""
        
        # Always clear existing shadows first to prevent persistence
        self.clear_all_shadow_effects()
        
        # Only apply shadows if explicitly specified in database
        if not title_shadow_color and not content_shadow_color:
            return
        
        # Apply shadows via BorderedLabel setShadowColor method
        if title_shadow_color:
            self.apply_title_shadows_borderedlabel(title_shadow_color)
        
        if content_shadow_color:
            self.apply_content_shadows_borderedlabel(content_shadow_color)

    def apply_title_shadows_borderedlabel(self, shadow_color):
        """Apply title shadows using BorderedLabel setShadowColor method."""
        if hasattr(self.parent, 'main_title') and hasattr(self.parent.main_title, 'setShadowColor'):
            self.parent.main_title.setShadowColor(shadow_color)
            self.parent.main_title.shadow_offset = 3
        
        if hasattr(self.parent, 'title_label') and hasattr(self.parent.title_label, 'setShadowColor'):
            self.parent.title_label.setShadowColor(shadow_color)
            self.parent.title_label.shadow_offset = 3

    def apply_content_shadows_borderedlabel(self, shadow_color):
        """Apply content shadows using BorderedLabel setShadowColor method."""
        # Apply shadows to content labels that are now BorderedLabel widgets
        content_labels = ['desc_label', 'theme_label', 'expansions_label', 'cover_counter_label']
        
        for widget_name in content_labels:
            widget = getattr(self.parent, widget_name, None)
            if widget and hasattr(widget, 'setShadowColor'):
                widget.setShadowColor(shadow_color)
                widget.shadow_offset = 2
        
        # Note: sessions_table, chat_display, chat_input remain as regular widgets
        # They won't get shadows, but that's fine for now

    def clear_all_shadow_effects(self):
        """Clear all existing shadow effects from BorderedLabel widgets."""
        
        # Clear shadows from title BorderedLabel widgets
        if hasattr(self.parent, 'main_title') and hasattr(self.parent.main_title, 'setShadowColor'):
            self.parent.main_title.setShadowColor(None)
            self.parent.main_title.shadow_offset = 0
        
        if hasattr(self.parent, 'title_label') and hasattr(self.parent.title_label, 'setShadowColor'):
            self.parent.title_label.setShadowColor(None)
            self.parent.title_label.shadow_offset = 0
        
        # Clear shadows from content BorderedLabel widgets
        content_labels = ['desc_label', 'theme_label', 'expansions_label', 'cover_counter_label']
        for widget_name in content_labels:
            widget = getattr(self.parent, widget_name, None)
            if widget and hasattr(widget, 'setShadowColor'):
                widget.setShadowColor(None)
                widget.shadow_offset = 0

    def parse_color_to_qcolor(self, color_string):
        """Parse color string to QColor object."""
        if not color_string:
            return QColor(0, 0, 0, 150)  # Default black shadow
        
        # Ensure color_string is a string
        if not isinstance(color_string, str):
            return QColor(0, 0, 0, 150)  # Default black shadow
        
        if color_string.startswith('#'):
            hex_color = color_string[1:]
            if len(hex_color) == 6:
                r = int(hex_color[0:2], 16)
                g = int(hex_color[2:4], 16)
                b = int(hex_color[4:6], 16)
                return QColor(r, g, b, 150)  # 150 alpha for shadow
            elif len(hex_color) == 8:  # RGBA
                r = int(hex_color[0:2], 16)
                g = int(hex_color[2:4], 16)
                b = int(hex_color[4:6], 16)
                a = int(hex_color[6:8], 16)
                return QColor(r, g, b, a)
        
        # Fallback to default black shadow
        return QColor(0, 0, 0, 150)

    def calculate_fallback_shadow_color(self, text_color):
        """Calculate fallback shadow color based on text brightness (legacy method)."""
        if not text_color or not text_color.startswith('#'):
            return QColor(0, 0, 0, 150)
        
        hex_color = text_color[1:]
        if len(hex_color) == 6:
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)
            b = int(hex_color[4:6], 16)
            brightness = (r * 299 + g * 587 + b * 114) / 1000
            return QColor(0, 0, 0, 150) if brightness > 128 else QColor(255, 255, 255, 150)
        
        return QColor(0, 0, 0, 150)

    def apply_fonts(self, style_dict):
        """Apply custom fonts to UI elements."""
        title_font_path = style_dict['title_font_path']
        content_font_path = style_dict['content_font_path']
        font_size = style_dict['font_size']
        
        if not (title_font_path or content_font_path):
            return
            
        try:
            # Apply title font
            if title_font_path and os.path.exists(title_font_path):
                title_font_id = QFontDatabase.addApplicationFont(title_font_path)
                if title_font_id != -1:
                    font_family = QFontDatabase.applicationFontFamilies(title_font_id)[0]
                    title_font = QFont(font_family, font_size or 12)
                    title_font.setStyleName('Regular')
                    
                    # Apply to title elements with enhanced reliability
                    if hasattr(self.parent, 'main_title'):
                        self.parent.main_title.setFont(title_font)
                        # Add stylesheet to ensure font is applied
                        self.parent.main_title.setStyleSheet(
                            f"font-family: '{font_family}' !important; font-size: {font_size or 12}pt !important; "
                            f"font-weight: normal !important; font-style: normal !important;"
                        )
                        self.parent.main_title.update()
                    
                    if hasattr(self.parent, 'title_label'):
                        self.parent.title_label.setFont(title_font)
                        # Add stylesheet to ensure font is applied
                        self.parent.title_label.setStyleSheet(
                            f"font-family: '{font_family}' !important; font-size: {font_size or 12}pt !important; "
                            f"font-weight: normal !important; font-style: normal !important;"
                        )
                        self.parent.title_label.update()
            
            # Apply content font
            if content_font_path and os.path.exists(content_font_path):
                content_font_id = QFontDatabase.addApplicationFont(content_font_path)
                if content_font_id != -1:
                    font_family = QFontDatabase.applicationFontFamilies(content_font_id)[0]
                    # Use content_font_size from database or fallback to 11
                    content_font_size = style_dict.get('content_font_size', 11)

                    content_font = QFont(font_family, content_font_size)
                    content_font.setStyleName('Regular')
                    
                    self.parent.content_font = content_font
                    
                    # Apply to all UI elements with enhanced reliability
                    from PyQt6.QtWidgets import QPushButton, QTextEdit, QLineEdit, QComboBox, QCheckBox, QListWidget, QTableWidget, QApplication, QLabel
                    
                    # Use QApplication.allWidgets() for more reliable widget finding
                    all_widgets = QApplication.allWidgets()
                    all_labels = [w for w in all_widgets if isinstance(w, QLabel)]
                    
                    for label in all_labels:
                        if label != self.parent.main_title and label != self.parent.title_label:
                            label.setFont(self.parent.content_font)
                            label.update()
                    
                    # Apply to other widget types (excluding game_list)
                    for widget_type in [QPushButton, QTextEdit, QLineEdit, QComboBox, QCheckBox]:
                        for widget in self.parent.findChildren(widget_type):
                            widget.setFont(self.parent.content_font)
                            widget.update()
                    
                    # Handle game_list separately to preserve its background styling
                    if hasattr(self.parent, 'game_list'):
                        # Only apply font, don't override the background stylesheet
                        self.parent.game_list.setFont(self.parent.content_font)
                        self.parent.game_list.update()
                    
                    # Explicitly apply font to progress list if it exists
                    if hasattr(self.parent, 'progress_list'):
                        self.parent.progress_list.setFont(self.parent.content_font)
                        self.parent.progress_list.update()
                    
                    # Apply to table widgets
                    for table_widget in self.parent.findChildren(QTableWidget):
                        table_widget.setFont(self.parent.content_font)
                        table_widget.update()
                        if table_widget.horizontalHeader():
                            table_widget.horizontalHeader().setFont(self.parent.content_font)
                            table_widget.horizontalHeader().update()
                    
                    # Apply to tabs
                    self.parent.tabs.setFont(self.parent.content_font)
                    self.parent.tabs.update()
                    if self.parent.tabs.tabBar():
                        self.parent.tabs.tabBar().setFont(self.parent.content_font)
                        self.parent.tabs.tabBar().update()
                    
        except Exception as e:
            # Font loading failed - use fallback
            self.parent.content_font = QFont('Segoe UI', style_dict.get('content_font_size', 11))
            QApplication.setFont(self.parent.content_font)

    def apply_images(self, style_dict):
        """Apply cover and background images."""
        cover_image_path = style_dict['cover_image_path']
        background_image_path = style_dict['background_image_path']
        

        
        # Apply background image
        if background_image_path and os.path.exists(background_image_path):
            pixmap = QPixmap(background_image_path)
            if not pixmap.isNull():
                # Check if image needs scaling
                window_width = 1400
                window_height = 900
                image_width = pixmap.width()
                image_height = pixmap.height()
                
                # If image is smaller than window, scale it up
                if image_width < window_width or image_height < window_height:
                    # Calculate scale factors needed to meet or exceed window dimensions
                    scale_x = window_width / image_width
                    scale_y = window_height / image_height
                    # Use the larger scale factor to ensure both dimensions are met
                    scale_factor = max(scale_x, scale_y)
                    
                    # Scale the image
                    new_width = int(image_width * scale_factor)
                    new_height = int(image_height * scale_factor)
                    scaled_pixmap = pixmap.scaled(new_width, new_height, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    
                    # Save the scaled image temporarily
                    temp_path = "temp_scaled_background.png"
                    scaled_pixmap.save(temp_path)
                    background_url = temp_path.replace('\\', '/')
                    
                else:
                    # Image is already large enough, use as-is
                    background_url = background_image_path.replace('\\', '/')
                
                # Make tab panes transparent
                self.parent.tabs.setStyleSheet("""
                    QTabWidget::pane { border: 1px solid rgba(255, 255, 255, 0.3); background: transparent; }
                    QTabWidget QWidget { background: transparent; }
                    QTabWidget QScrollArea { background: transparent; }
                    QTabWidget QFrame { background: transparent; }
                """)
                
                # Apply background to main window
                main_window_style = f"""
                    QMainWindow {{
                        background-image: url('{background_url}');
                        background-position: center;
                        background-repeat: no-repeat;
                        background-attachment: fixed;
                    }}
                    QLabel#main_title {{ background: transparent; }}
                """
                self.parent.setStyleSheet(main_window_style)

        else:
            self.parent.tabs.setStyleSheet("QTabWidget::pane { border: 1px solid #E5E7EB; background: white; }")

    def apply_default_style(self):
        """Applies default styling when no game-specific style is found."""
        # Load default style from database and use existing game styling system
        cursor = self.parent.conn.cursor()
        cursor.execute("SELECT * FROM game_styles WHERE game_id = ?", ('default',))
        default_style_data = cursor.fetchone()

        if default_style_data:
            # Use the existing game styling system
            self.apply_game_style(default_style_data)
        else:
            # Fallback to basic styling
            self.parent.setStyleSheet("")
            QApplication.setFont(QFont('Segoe UI', 12))
            if hasattr(self.parent, 'background_label'):
                self.parent.background_label.setPixmap(QPixmap())
