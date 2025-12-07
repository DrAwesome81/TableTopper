#!/usr/bin/env python3
"""
Game Data Loader for TableTopper
Handles loading game data from CSV files and other sources.
"""

import os
import csv
import json


class GameDataLoader:
    """Handles loading and processing game data from various sources."""
    
    def __init__(self, conn):
        self.conn = conn

    def load_collection_from_csv(self, csv_path="collection.csv"):
        """Automatically loads games from the collection.csv file."""
        try:
            if not os.path.exists(csv_path):
                return
            
            # Clear existing games first
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM games")
            
            games_added = 0
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    try:
                        # Only add games you own (own = "1")
                        if row.get('own') != '1':
                            continue
                            
                        game_name = row.get('objectname', '').strip('"')
                        if not game_name:
                            continue
                        
                        # Generate slug from name
                        slug = self._generate_slug(game_name)
                        
                        # Get additional info from CSV
                        year = row.get('yearpublished', '')
                        min_players = row.get('minplayers', '')
                        max_players = row.get('maxplayers', '')
                        playing_time = row.get('playingtime', '')
                        weight = row.get('avgweight', '')
                        
                        # Create description
                        desc = self._create_description(game_name, year, min_players, max_players, playing_time, weight)
                        
                        # Determine theme based on game name/keywords
                        theme = self._determine_theme(game_name)
                        
                        # Create default achievements
                        achievements = self._create_default_achievements()
                        
                        # Insert the game
                        cursor.execute("INSERT INTO games VALUES (?, ?, ?, ?, ?, ?, ?)", 
                                     (slug, game_name, desc, '', '', theme, achievements))
                        games_added += 1
                        
                    except Exception as e:
                        continue
            
            self.conn.commit()
            
        except Exception as e:
            pass

    def _generate_slug(self, game_name):
        """Generate a URL-friendly slug from game name."""
        return game_name.lower().replace(' ', '-').replace(':', '').replace('(', '').replace(')', '').replace(',', '').replace('–', '-').replace('&', 'and')

    def _create_description(self, game_name, year, min_players, max_players, playing_time, weight):
        """Create a description string from game metadata."""
        desc_parts = [f"Board game: {game_name}"]
        if year and year != '-200':
            desc_parts.append(f"Published: {year}")
        if min_players and max_players:
            desc_parts.append(f"Players: {min_players}-{max_players}")
        if playing_time:
            desc_parts.append(f"Play time: {playing_time} minutes")
        if weight:
            desc_parts.append(f"Complexity: {weight}/5")
        
        return ". ".join(desc_parts)

    def _determine_theme(self, game_name):
        """Determine game theme based on name/keywords."""
        game_lower = game_name.lower()
        
        if any(word in game_lower for word in ['horror', 'arkham', 'final girl', 'gloomhaven']):
            return 'horror'
        elif any(word in game_lower for word in ['pandemic', 'robinson', 'survival']):
            return 'survival'
        elif any(word in game_lower for word in ['dungeon', 'adventure', 'fantasy']):
            return 'fantasy'
        elif any(word in game_lower for word in ['cherry', 'chutes', 'ladders', 'cootie']):
            return 'family'
        else:
            return 'default'

    def _create_default_achievements(self):
        """Create default achievements for a game."""
        return json.dumps([
            {'id': 'first_play', 'name': 'First Play', 'description': 'Play the game for the first time', 'unlocked': False},
            {'id': 'master', 'name': 'Master', 'description': 'Win the game', 'unlocked': False},
            {'id': 'collector', 'name': 'Collector', 'description': 'Add this game to your collection', 'unlocked': True}
        ])
