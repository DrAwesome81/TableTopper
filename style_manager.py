#!/usr/bin/env python3
"""
Style Manager for TableTopper
Handles all game-specific styling including gradients, colors, fonts, shadows, and images.
"""

import os
from PyQt6.QtWidgets import QApplication, QGraphicsDropShadowEffect, QGraphicsTextItem, QLabel, QWidget
from PyQt6.QtGui import QPixmap, QFont, QColor, QFontDatabase, QPen, QBrush, QPainter
from PyQt6.QtCore import Qt, QUrl, QSize, QPoint, QRect, QMargins
from text_case_utils import transform_text_case, apply_case_to_widget_text, apply_case_to_widget_placeholder
from contrast_utils import ensure_contrast, ensure_contrast_simple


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
        # Cache loaded fonts to avoid reloading
        self.loaded_fonts = {}
        # Cache game_styles column names to avoid PRAGMA calls
        self.game_styles_columns = None
    
    def get_font_family(self, font_path):
        """Get font family from path, using cache to avoid reloading."""
        if not font_path or not os.path.exists(font_path):
            return None
            
        if font_path in self.loaded_fonts:
            return self.loaded_fonts[font_path]
            
        font_id = QFontDatabase.addApplicationFont(font_path)
        if font_id != -1:
            font_families = QFontDatabase.applicationFontFamilies(font_id)
            if font_families:
                font_family = font_families[0]
                self.loaded_fonts[font_path] = font_family
                return font_family
        return None

    def _get_game_styles_columns(self):
        """
        Lazily fetch and cache the column names for the game_styles table.
        This avoids PRAGMA calls on every style change and centralizes schema use.
        """
        if self.game_styles_columns is not None:
            return self.game_styles_columns
        
        cursor = self.parent.conn.cursor()
        cursor.execute("PRAGMA table_info(game_styles)")
        columns_info = cursor.fetchall()
        self.game_styles_columns = [col[1] for col in columns_info]
        return self.game_styles_columns

    def apply_game_style(self, style_data):
        """Applies game-specific styling to the UI."""
        # Convert tuple to dictionary with column names for clarity
        # Use cached column names to avoid repeated PRAGMA calls
        columns = self._get_game_styles_columns()
        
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
        self.apply_case_transformations(style_dict)
        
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
        game_info_background_color = style_dict.get('game_info_background_color', 'rgba(0, 0, 0, 0.3)')
        
        if not (primary_color and secondary_color):
            return
            
        

        
        # Apply gradient to game list (only if it exists)
        if hasattr(self.parent, 'game_list_scroll'):
            self.parent.game_list_scroll.setStyleSheet(f"""
                QScrollArea {{
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 {primary_color}, stop:1 {secondary_color});
                    border: 1px solid rgba(255, 255, 255, 0.3);
                    border-top: none;
                }}
            """)
        
        if hasattr(self.parent, 'game_list_container'):
            self.parent.game_list_container.setStyleSheet(f"""
                QWidget {{
                    background: transparent;
                }}
            """)
        
        # Apply styling to game list items
        if hasattr(self.parent, 'game_list_items'):
            item_font_color = style_dict.get('game_list_item_font_color') or text_color or '#374151'
            item_font_size = style_dict.get('game_list_item_font_size', 12)
            item_backing_color = style_dict.get('game_list_item_text_backing_color', 'transparent')
            
            # Ensure contrast between item font and its backing or gradient
            bg_for_contrast = item_backing_color if item_backing_color != 'transparent' else primary_color
            item_font_color, suggested_scrim = ensure_contrast(
                item_font_color, 
                bg_for_contrast,
                min_ratio=4.5,
                fallback_bg=primary_color
            )
            
            # If scrim was suggested and no backing color set, use it
            if suggested_scrim and item_backing_color == 'transparent':
                item_backing_color = suggested_scrim
            
            for item in self.parent.game_list_items:
                if hasattr(item, 'setBorderProperties'):
                    item.setBorderProperties(
                        item.border_color,
                        item_font_color,
                        item.border_thickness
                    )
                    item.setBackgroundColor(item_backing_color)
        
        # Apply gradient to game list header (only if UI exists)
        if hasattr(self.parent, 'game_list_header'):
            # Use the stored reference to the game list header
            child = self.parent.game_list_header
            
            # Use specific game list header font color if available, otherwise fall back to text_color
            header_font_color = style_dict.get('game_list_header_font_color') or text_color or '#FFFFFF'
            header_font_size = style_dict.get('game_list_header_font_size', 14)
            header_font_path = style_dict.get('game_list_header_font_path')
            header_backing_color = style_dict.get('game_list_header_text_backing_color', 'transparent')
            
            # Ensure contrast between header font and its backing or gradient
            bg_for_contrast = header_backing_color if header_backing_color != 'transparent' else primary_color
            header_font_color, suggested_scrim = ensure_contrast(
                header_font_color,
                bg_for_contrast,
                min_ratio=4.5,
                fallback_bg=primary_color
            )
            
            # If scrim was suggested and no backing color set, use it
            if suggested_scrim and header_backing_color == 'transparent':
                header_backing_color = suggested_scrim
            
            # Get font family for stylesheet - use content font as fallback
            header_font_family = 'Segoe UI'  # Default fallback
            if hasattr(self.parent, 'content_font') and self.parent.content_font:
                header_font_family = self.parent.content_font.family()
            
            # Only load custom font if it's different from content font
            if header_font_path and header_font_path != style_dict.get('content_font_path'):
                header_font_family = self.get_font_family(header_font_path)
                if header_font_family:
                    header_font = QFont(header_font_family, header_font_size)
                    child.setFont(header_font)
                else:
                    # Fallback to content font
                    if hasattr(self.parent, 'content_font') and self.parent.content_font:
                        header_font = QFont(self.parent.content_font.family(), header_font_size)
                        child.setFont(header_font)
            else:
                # Use content font (already loaded) with specified size
                if hasattr(self.parent, 'content_font') and self.parent.content_font:
                    header_font = QFont(self.parent.content_font.family(), header_font_size)
                    child.setFont(header_font)
            
            # Apply gradient background with font family in stylesheet
            child.setStyleSheet(f"""
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {primary_color}, stop:1 {secondary_color});
                color: {header_font_color};
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-bottom: none;
                font-family: "{header_font_family}";
                font-weight: bold;
                font-size: {header_font_size}px;
                padding: 10px;
            """)
            
            # If it's a BorderedLabel, also set the text color via setBorderProperties
            if hasattr(child, 'setBorderProperties'):
                child.setBorderProperties(
                    child.border_color,
                    header_font_color,
                    child.border_thickness
                )
                child.setBackgroundColor(header_backing_color)
        
        # Get tab-specific styling
        tab_font_color = style_dict.get('tab_font_color') or text_color or '#FFFFFF'
        tab_font_size = style_dict.get('tab_font_size', 12)
        tab_font_path = style_dict.get('tab_font_path')
        tab_text_backing_color = style_dict.get('tab_text_backing_color')
        
        # Ensure contrast between tab font and its backing or gradient
        bg_for_contrast = tab_text_backing_color if tab_text_backing_color else primary_color
        tab_font_color, suggested_scrim = ensure_contrast(
            tab_font_color,
            bg_for_contrast,
            min_ratio=4.5,
            fallback_bg=primary_color
        )
        
        # If scrim was suggested and no backing color set, use it
        if suggested_scrim and not tab_text_backing_color:
            tab_text_backing_color = suggested_scrim
        
        # Get font family for stylesheet - use content font as fallback
        tab_font_family = 'Segoe UI'  # Default fallback
        if hasattr(self.parent, 'content_font') and self.parent.content_font:
            tab_font_family = self.parent.content_font.family()
        
        # Only load custom font if it's different from content font
        if tab_font_path and tab_font_path != style_dict.get('content_font_path'):
            tab_font_family = self.get_font_family(tab_font_path)
            if tab_font_family:
                tab_font = QFont(tab_font_family, tab_font_size)
                self.parent.tabs.setFont(tab_font)
                if self.parent.tabs.tabBar():
                    self.parent.tabs.tabBar().setFont(tab_font)
            else:
                # Fallback to content font
                if hasattr(self.parent, 'content_font') and self.parent.content_font:
                    tab_font = QFont(self.parent.content_font.family(), tab_font_size)
                    self.parent.tabs.setFont(tab_font)
                    if self.parent.tabs.tabBar():
                        self.parent.tabs.tabBar().setFont(tab_font)
        else:
            # Use content font (already loaded) with specified size
            if hasattr(self.parent, 'content_font') and self.parent.content_font:
                tab_font = QFont(self.parent.content_font.family(), tab_font_size)
                self.parent.tabs.setFont(tab_font)
                if self.parent.tabs.tabBar():
                    self.parent.tabs.tabBar().setFont(tab_font)
        
        # Determine background style - use backing color if specified, otherwise gradient
        if tab_text_backing_color:
            tab_background = f"background-color: {tab_text_backing_color};"
        else:
            tab_background = f"background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {primary_color}, stop:1 {secondary_color});"
        
        # Apply styling to tabs
        tab_style = f"""
            QTabBar::tab {{
                {tab_background}
                color: {tab_font_color} !important;
                font-family: "{tab_font_family}";
                font-size: {tab_font_size}pt;
                padding: 10px;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-bottom: none;
            }}
            QTabBar::tab:selected {{
                {tab_background}
                border-bottom: 1px solid rgba(255, 255, 255, 0.5);
                color: {tab_font_color} !important;
                font-family: "{tab_font_family}";
                font-size: {tab_font_size}pt;
            }}
            QTabBar::tab:hover {{
                color: {tab_font_color} !important;
                font-family: "{tab_font_family}";
                font-size: {tab_font_size}pt;
            }}
            QTabWidget::pane {{ background: {game_info_background_color}; }}
            QTabWidget QWidget {{ background: transparent; }}
            QTabWidget QScrollArea {{ background: transparent; }}
            QTabWidget QFrame {{ background: transparent; }}
        """
        self.parent.tabs.setStyleSheet(tab_style)
        
        # Force apply text color and font to tab bar
        if tab_font_color and self.parent.tabs.tabBar():
            self.parent.tabs.tabBar().setStyleSheet(f"""
                QTabBar::tab {{ 
                    color: {tab_font_color} !important; 
                    font-size: {tab_font_size}pt;
                }}
                QTabBar::tab:selected {{ 
                    color: {tab_font_color} !important; 
                    font-size: {tab_font_size}pt;
                }}
                QTabBar::tab:hover {{ 
                    color: {tab_font_color} !important; 
                    font-size: {tab_font_size}pt;
                }}
            """)
        


    def apply_text_colors(self, style_dict):
        """Apply title and text colors to UI elements with optional text backing."""

        title_color = style_dict['title_color']
        text_color = style_dict['text_color']
        text_backing_color = style_dict['text_backing_color']
        game_info_background_color = style_dict.get('game_info_background_color', 'rgba(0, 0, 0, 0.3)')
        primary_color = style_dict.get('primary_color', '#1F2937')
        
        
        if not (title_color or text_color):
            return
            
        # Apply title colors with backing
        if title_color:
            # Ensure contrast for title
            title_bg_for_contrast = text_backing_color if text_backing_color != 'rgba(0, 0, 0, 0.0)' else game_info_background_color
            adjusted_title_color, suggested_title_scrim = ensure_contrast(
                title_color,
                title_bg_for_contrast,
                min_ratio=4.5,
                fallback_bg=primary_color
            )
            
            # Use suggested scrim if no backing color set
            final_title_backing = text_backing_color
            if suggested_title_scrim and text_backing_color == 'rgba(0, 0, 0, 0.0)':
                final_title_backing = suggested_title_scrim
            
            if hasattr(self.parent, 'title_label'):
                
                # Apply shadow styling via BorderedLabel methods
                if hasattr(self.parent.title_label, 'setShadowColor') and style_dict.get('title_shadow_color'):
                    self.parent.title_label.setShadowColor(style_dict['title_shadow_color'])
                    # Set shadow offset directly on the property
                    self.parent.title_label.shadow_offset = 3
                
                self.parent.title_label.setStyleSheet(f"color: {adjusted_title_color}; background-color: {final_title_backing}; padding: 10px; border-radius: 5px;")
                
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
                
                self.parent.main_title.setStyleSheet(f"color: {adjusted_title_color}; background-color: {final_title_backing}; padding: 10px; border-radius: 5px;")
                
                # Reapply shadow after stylesheet to ensure it's not overridden
                if hasattr(self.parent.main_title, 'setShadowColor') and style_dict.get('title_shadow_color'):
                    self.parent.main_title.setShadowColor(style_dict['title_shadow_color'])
                    self.parent.main_title.shadow_offset = 3
        
        # Apply text colors
        if text_color:
            # Ensure contrast for text
            text_bg_for_contrast = text_backing_color if text_backing_color != 'rgba(0, 0, 0, 0.0)' else game_info_background_color
            adjusted_text_color, suggested_text_scrim = ensure_contrast(
                text_color,
                text_bg_for_contrast,
                min_ratio=4.5,
                fallback_bg=primary_color
            )
            
            # Use suggested scrim if no backing color set
            final_text_backing = text_backing_color
            if suggested_text_scrim and text_backing_color == 'rgba(0, 0, 0, 0.0)':
                final_text_backing = suggested_text_scrim
            
            # Game info elements - BorderedLabel widgets need setBorderProperties
            if hasattr(self.parent, 'desc_label') and hasattr(self.parent.desc_label, 'setBorderProperties'):
                # Get current border properties and update only the text color
                self.parent.desc_label.setBorderProperties(
                    self.parent.desc_label.border_color,
                    adjusted_text_color,
                    self.parent.desc_label.border_thickness
                )
                # Also set background color
                self.parent.desc_label.setBackgroundColor(final_text_backing)
            
            if hasattr(self.parent, 'cover_counter_label') and hasattr(self.parent.cover_counter_label, 'setBorderProperties'):
                self.parent.cover_counter_label.setBorderProperties(
                    self.parent.cover_counter_label.border_color,
                    adjusted_text_color,
                    self.parent.cover_counter_label.border_thickness
                )
                self.parent.cover_counter_label.setBackgroundColor(final_text_backing)
            
            # Theme and expansions labels - BorderedLabel widgets
            if hasattr(self.parent, 'theme_label') and hasattr(self.parent.theme_label, 'setBorderProperties'):
                self.parent.theme_label.setBorderProperties(
                    self.parent.theme_label.border_color,
                    adjusted_text_color,
                    self.parent.theme_label.border_thickness
                )
                self.parent.theme_label.setBackgroundColor(final_text_backing)
            
            if hasattr(self.parent, 'expansions_label') and hasattr(self.parent.expansions_label, 'setBorderProperties'):
                self.parent.expansions_label.setBorderProperties(
                    self.parent.expansions_label.border_color,
                    adjusted_text_color,
                    self.parent.expansions_label.border_thickness
                )
                self.parent.expansions_label.setBackgroundColor(final_text_backing)
            
            # Sessions table
            if hasattr(self.parent, 'sessions_table'):

                self.parent.sessions_table.setStyleSheet(f"""
                    QTableWidget {{ 
                        background-color: {final_text_backing}; 
                        gridline-color: {adjusted_text_color}; 
                        color: {adjusted_text_color};
                        border-radius: 5px;
                        padding: 5px;
                    }}
                    QTableWidget::item {{ 
                        background-color: transparent; 
                        color: {adjusted_text_color}; 
                        padding: 8px;
                    }}
                    QTableWidget::item:selected {{ 
                        background-color: rgba(255, 255, 255, 0.2); 
                        color: {adjusted_text_color}; 
                    }}
                    QHeaderView::section {{ 
                        background-color: {final_text_backing}; 
                        color: {adjusted_text_color}; 
                        border: 1px solid {adjusted_text_color}; 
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
                self.parent.chat_display.setStyleSheet(f"background-color: {final_text_backing}; border: 1px solid #E5E7EB; color: {adjusted_text_color}; border-radius: 5px; padding: 10px;")
            if hasattr(self.parent, 'chat_input'):
                self.parent.chat_input.setStyleSheet(f"border: 1px solid #E5E7EB; padding: 8px; color: {adjusted_text_color}; background-color: {final_text_backing}; border-radius: 5px;")
            
            # Rules and References elements
            if hasattr(self.parent, 'references_list'):
                self.parent.references_list.setStyleSheet(f"""
                    QListWidget {{ 
                        background-color: {final_text_backing}; 
                        color: {adjusted_text_color}; 
                        border: 1px solid #E5E7EB;
                        border-radius: 5px;
                        padding: 5px;
                    }}
                    QListWidget::item {{ 
                        background-color: transparent; 
                        color: {adjusted_text_color}; 
                        padding: 8px;
                        border-radius: 3px;
                    }}
                    QListWidget::item:selected {{ 
                        background-color: rgba(255, 255, 255, 0.2); 
                        color: {adjusted_text_color}; 
                    }}
                """)
            
            # Campaign/Progress elements
            if hasattr(self.parent, 'progress_list'):
                self.parent.progress_list.setStyleSheet(f"""
                    QListWidget {{ 
                        background-color: {final_text_backing}; 
                        color: {adjusted_text_color}; 
                        border: 1px solid #E5E7EB;
                        border-radius: 5px;
                        padding: 5px;
                    }}
                    QListWidget::item {{ 
                        background-color: transparent; 
                        color: {adjusted_text_color}; 
                        padding: 8px;
                        border-radius: 3px;
                    }}
                    QListWidget::item:selected {{ 
                        background-color: rgba(255, 255, 255, 0.2); 
                        color: {adjusted_text_color}; 
                    }}
                """)
            if hasattr(self.parent, 'progress_pdf_viewer'):
                self.parent.progress_pdf_viewer.setStyleSheet(f"color: {adjusted_text_color}; background-color: {final_text_backing}; border: 1px solid #E5E7EB; padding: 20px; border-radius: 5px;")
            
            if hasattr(self.parent, 'pdf_viewer'):
                self.parent.pdf_viewer.setStyleSheet(f"color: {adjusted_text_color}; background-color: {final_text_backing}; border: 1px solid #E5E7EB; padding: 20px; border-radius: 5px;")
            
            # Achievements scroll area
            if hasattr(self.parent, 'achievements_tab'):
                # Find the scroll area within the achievements tab
                from PyQt6.QtWidgets import QScrollArea
                scroll_areas = self.parent.achievements_tab.findChildren(QScrollArea)
                if scroll_areas:
                    scroll_areas[0].setStyleSheet(f"""
                        QScrollArea {{ 
                            background-color: {final_text_backing}; 
                            border: 1px solid #E5E7EB;
                            border-radius: 5px;
                            padding: 5px;
                        }}
                        QScrollArea QWidget {{ 
                            background-color: transparent; 
                            color: {adjusted_text_color};
                        }}
                    """)
        


    def apply_text_backing_to_new_elements(self, text_color, text_backing_color):
        """Apply text backing to newly created elements like campaign tab widgets."""
        if not text_color:
            return
        
        # Get style_dict if available for proper contrast checking
        style_dict = getattr(self.parent, 'current_style_dict', {})
        game_info_background_color = style_dict.get('game_info_background_color', 'rgba(0, 0, 0, 0.3)')
        primary_color = style_dict.get('primary_color', '#1F2937')
        
        # Ensure contrast for text
        text_bg_for_contrast = text_backing_color if text_backing_color != 'rgba(0, 0, 0, 0.0)' else game_info_background_color
        adjusted_text_color, suggested_text_scrim = ensure_contrast(
            text_color,
            text_bg_for_contrast,
            min_ratio=4.5,
            fallback_bg=primary_color
        )
        
        # Use suggested scrim if no backing color set
        final_text_backing = text_backing_color
        if suggested_text_scrim and text_backing_color == 'rgba(0, 0, 0, 0.0)':
            final_text_backing = suggested_text_scrim
            
        # Campaign/Progress elements (called after campaign tab is created)
        if hasattr(self.parent, 'progress_list'):
            self.parent.progress_list.setStyleSheet(f"""
                QListWidget {{ 
                    background-color: {final_text_backing}; 
                    color: {adjusted_text_color}; 
                    border: 1px solid #E5E7EB;
                    border-radius: 5px;
                    padding: 5px;
                }}
                QListWidget::item {{ 
                    background-color: transparent; 
                    color: {adjusted_text_color}; 
                    padding: 8px;
                    border-radius: 3px;
                }}
                QListWidget::item:selected {{ 
                    background-color: rgba(255, 255, 255, 0.2); 
                    color: {adjusted_text_color}; 
                }}
            """)

        
        if hasattr(self.parent, 'progress_pdf_viewer'):
            self.parent.progress_pdf_viewer.setStyleSheet(f"color: {adjusted_text_color}; background-color: {final_text_backing}; border: 1px solid #E5E7EB; padding: 20px; border-radius: 5px;")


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
        game_info_background_color = style_dict.get('game_info_background_color', 'rgba(0, 0, 0, 0.3)')
        

        
        # Apply background image
        if background_image_path and os.path.exists(background_image_path):
            pixmap = QPixmap(background_image_path)
            if not pixmap.isNull():
                # Check if image needs scaling
                window_width = 1400
                window_height = 1000
                image_width = pixmap.width()
                image_height = pixmap.height()
                
                # If image is smaller than window, scale it up
                if image_width < window_width or image_height < window_height:
                    # Calculate scale factors needed to meet or exceed window dimensions
                    scale_x = window_width / image_width
                    scale_y = window_height / image_height
                    # Use the larger scale factor to ensure both dimensions are met
                    scale_factor = max(scale_x, scale_y)
                    
                    # Scale the image to fill the window (may crop but no empty space)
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
                
                # Make tab panes transparent while preserving tab bar gradients
                # Get the current tab styling to preserve gradients
                current_tab_style = self.parent.tabs.styleSheet()
                if not current_tab_style or "QTabBar::tab" not in current_tab_style:
                    # If no gradient styling exists, create basic transparent styling
                    tab_style = f"""
                        QTabWidget::pane {{ border: 1px solid rgba(255, 255, 255, 0.3); background: {game_info_background_color}; }}
                        QTabWidget QWidget {{ background: transparent; }}
                        QTabWidget QScrollArea {{ background: transparent; }}
                        QTabWidget QFrame {{ background: transparent; }}
                    """
                else:
                    # Preserve existing tab bar styling and make panes transparent
                    tab_style = current_tab_style + f"""
                        QTabWidget::pane {{ border: 1px solid rgba(255, 255, 255, 0.3); background: {game_info_background_color}; }}
                        QTabWidget QWidget {{ background: transparent; }}
                        QTabWidget QScrollArea {{ background: transparent; }}
                        QTabWidget QFrame {{ background: transparent; }}
                    """
                self.parent.tabs.setStyleSheet(tab_style)
                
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
            # Only set basic pane styling if no gradient styling exists
            current_tab_style = self.parent.tabs.styleSheet()
            if not current_tab_style or "QTabBar::tab" not in current_tab_style:
                self.parent.tabs.setStyleSheet(f"QTabWidget::pane {{ border: 1px solid #E5E7EB; background: {game_info_background_color}; }}")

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

    def apply_case_transformations(self, style_dict):
        """Apply case transformations to all text elements based on style_dict settings."""
        # Apply title case transformations
        title_case = style_dict.get('title_case', 'normal')
        if title_case != 'normal':
            if hasattr(self.parent, 'main_title'):
                apply_case_to_widget_text(self.parent.main_title, title_case)
            if hasattr(self.parent, 'title_label'):
                apply_case_to_widget_text(self.parent.title_label, title_case)
        
        # Apply content case transformations
        content_case = style_dict.get('content_case', 'normal')
        if content_case != 'normal':
            if hasattr(self.parent, 'desc_label'):
                apply_case_to_widget_text(self.parent.desc_label, content_case)
            if hasattr(self.parent, 'theme_label'):
                apply_case_to_widget_text(self.parent.theme_label, content_case)
            if hasattr(self.parent, 'expansions_label'):
                apply_case_to_widget_text(self.parent.expansions_label, content_case)
        
        # Apply game list header case transformations
        game_list_header_case = style_dict.get('game_list_header_case', 'normal')
        if game_list_header_case != 'normal' and hasattr(self.parent, 'game_list_header'):
            apply_case_to_widget_text(self.parent.game_list_header, game_list_header_case)
        
        # Apply game list item case transformations
        game_list_item_case = style_dict.get('game_list_item_case', 'normal')
        if game_list_item_case != 'normal' and hasattr(self.parent, 'game_list_items'):
            for item in self.parent.game_list_items:
                apply_case_to_widget_text(item, game_list_item_case)
        
        # Apply tab case transformations
        tab_case = style_dict.get('tab_case', 'normal')
        if tab_case != 'normal' and hasattr(self.parent, 'tabs'):
            # Note: Tab text case transformation would need to be handled differently
            # as QTabWidget doesn't directly expose individual tab text
            pass
        
        # Apply achievement case transformations
        achievement_name_case = style_dict.get('achievement_name_case', 'normal')
        achievement_description_case = style_dict.get('achievement_description_case', 'normal')
        if (achievement_name_case != 'normal' or achievement_description_case != 'normal') and hasattr(self.parent, 'achievements_list'):
            for i in range(self.parent.achievements_list.count()):
                widget = self.parent.achievements_list.itemAt(i).widget()
                if widget:
                    # Find checkboxes (achievement names) and labels (descriptions)
                    for child in widget.findChildren(QLabel):
                        if child.text() in ["Unlocked!", "Locked"]:
                            # This is a status label, skip
                            continue
                        elif len(child.text()) > 50:  # Likely a description
                            apply_case_to_widget_text(child, achievement_description_case)
                        else:  # Likely an achievement name
                            apply_case_to_widget_text(child, achievement_name_case)
        
        # Apply session case transformations
        session_header_case = style_dict.get('session_header_case', 'normal')
        session_content_case = style_dict.get('session_content_case', 'normal')
        if (session_header_case != 'normal' or session_content_case != 'normal') and hasattr(self.parent, 'sessions_table'):
            # Apply to table headers
            if session_header_case != 'normal':
                header = self.parent.sessions_table.horizontalHeader()
                if header:
                    for i in range(header.count()):
                        header_item = header.model().headerData(i, Qt.Orientation.Horizontal, Qt.ItemDataRole.DisplayRole)
                        if header_item:
                            transformed_text = transform_text_case(header_item, session_header_case)
                            header.model().setHeaderData(i, Qt.Orientation.Horizontal, transformed_text, Qt.ItemDataRole.DisplayRole)
            
            # Apply to table content
            if session_content_case != 'normal':
                for row in range(self.parent.sessions_table.rowCount()):
                    for col in range(self.parent.sessions_table.columnCount()):
                        item = self.parent.sessions_table.item(row, col)
                        if item:
                            apply_case_to_widget_text(item, session_content_case)
        
        # Apply reference case transformations
        reference_case = style_dict.get('reference_case', 'normal')
        if reference_case != 'normal' and hasattr(self.parent, 'references_list'):
            for i in range(self.parent.references_list.count()):
                item = self.parent.references_list.item(i)
                if item:
                    apply_case_to_widget_text(item, reference_case)
        
        # Apply button case transformations
        button_case = style_dict.get('button_case', 'normal')
        if button_case != 'normal':
            # Find all buttons in the application
            buttons = self.parent.findChildren(QWidget)
            for widget in buttons:
                if hasattr(widget, 'text') and hasattr(widget, 'setText'):
                    # Check if it's likely a button by looking for common button text patterns
                    text = widget.text()
                    if any(keyword in text.lower() for keyword in ['add', 'delete', 'edit', 'save', 'cancel', 'ok', 'yes', 'no', 'back', 'next', 'prev', 'send', 'log']):
                        apply_case_to_widget_text(widget, button_case)
        
        # Apply label case transformations
        label_case = style_dict.get('label_case', 'normal')
        if label_case != 'normal':
            # Find all labels that haven't been processed yet
            labels = self.parent.findChildren(QLabel)
            for label in labels:
                # Skip labels that have already been processed
                if (hasattr(self.parent, 'main_title') and label == self.parent.main_title) or \
                   (hasattr(self.parent, 'title_label') and label == self.parent.title_label) or \
                   (hasattr(self.parent, 'desc_label') and label == self.parent.desc_label) or \
                   (hasattr(self.parent, 'theme_label') and label == self.parent.theme_label) or \
                   (hasattr(self.parent, 'expansions_label') and label == self.parent.expansions_label) or \
                   (hasattr(self.parent, 'game_list_header') and label == self.parent.game_list_header):
                    continue
                apply_case_to_widget_text(label, label_case)
