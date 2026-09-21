#!/usr/bin/env python3
"""
Art Pipeline for TableTopper
Handles cover art downloads, background generation, and asset management.
"""
import os
import sqlite3
import requests
from PIL import Image, ImageFilter, ImageEnhance
from pathlib import Path


class ArtPipeline:
    """Manages game art assets: covers and backgrounds."""
    
    def __init__(self, db_path='tabletopper.db'):
        self.db_path = db_path
        self.assets_dir = Path('assets')
        self.cover_dir = self.assets_dir / 'cover_images'
        self.background_dir = self.assets_dir / 'background_images'
        
        self.cover_dir.mkdir(parents=True, exist_ok=True)
        self.background_dir.mkdir(parents=True, exist_ok=True)
    
    def _resolve_style_path(self, rel_path):
        """Turn a DB-relative asset path into an existing local file."""
        if not rel_path:
            return None
        cand = Path(rel_path)
        if not cand.is_absolute():
            cand = Path(rel_path.replace('/', '\\'))
            if not cand.exists():
                cand = Path(rel_path)
        if cand.is_file():
            return str(cand)
        if cand.is_dir():
            for ext in ('*.webp', '*.png', '*.jpg', '*.jpeg'):
                hits = sorted(cand.glob(ext), key=lambda f: f.stat().st_size, reverse=True)
                if hits:
                    return str(hits[0])
        return None

    def _style_paths_for(self, game_slug):
        try:
            conn = sqlite3.connect(self.db_path)
            cur = conn.cursor()
            cur.execute(
                'SELECT cover_image_path, background_image_path FROM game_styles WHERE game_id = ?',
                (game_slug,),
            )
            row = cur.fetchone()
            conn.close()
            if row:
                return row[0], row[1]
        except Exception:
            pass
        return None, None

    def get_game_cover_path(self, game_slug, cover_number=1):
        """Resolve the local path for a game's cover art.
        Prefers game_styles.cover_image_path (short-code files like AHTCG1.webp),
        then falls back to slug-named files.
        """
        cover_rel, _ = self._style_paths_for(game_slug)
        resolved = self._resolve_style_path(cover_rel)
        if resolved:
            return resolved
        for ext in ['.webp', '.jpg', '.jpeg', '.png']:
            path = self.cover_dir / f"{game_slug}{cover_number}{ext}"
            if path.exists():
                return str(path)
        return None
    
    def get_game_background_path(self, game_slug):
        """Resolve the local path for a game's background image."""
        _, bg_rel = self._style_paths_for(game_slug)
        resolved = self._resolve_style_path(bg_rel)
        if resolved:
            return resolved
        for ext in ['.png', '.jpg', '.jpeg', '.webp']:
            path = self.background_dir / f"{game_slug}_background{ext}"
            if path.exists():
                return str(path)
        return None
    
    def download_bgg_cover(self, game_slug, cover_url):
        """Download a cover image from BoardGameGeek."""
        if not cover_url:
            return None
        
        try:
            # Determine file extension from URL or default to .jpg
            ext = '.jpg'
            if '.webp' in cover_url.lower():
                ext = '.webp'
            elif '.png' in cover_url.lower():
                ext = '.png'
            
            output_path = self.cover_dir / f"{game_slug}1{ext}"
            
            # Skip if already exists
            if output_path.exists():
                return str(output_path)
            
            # Download with user agent
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(cover_url, headers=headers, timeout=30)
            response.raise_for_status()
            
            # Save the image
            output_path.write_bytes(response.content)
            print(f"✓ Downloaded cover for {game_slug}")
            return str(output_path)
            
        except Exception as e:
            print(f"✗ Failed to download cover for {game_slug}: {e}")
            return None
    
    def create_background_from_cover(self, cover_path, game_slug, blur_radius=40, darken_factor=0.4):
        """
        Create a blurred and darkened background from a cover image.
        
        Args:
            cover_path: Path to the source cover image
            game_slug: Game identifier for output filename
            blur_radius: Gaussian blur radius (higher = more blur)
            darken_factor: How much to darken (0.0-1.0, higher = darker)
        """
        if not cover_path or not os.path.exists(cover_path):
            return None
        
        try:
            output_path = self.background_dir / f"{game_slug}_background.png"
            
            # Skip if already exists
            if output_path.exists():
                return str(output_path)
            
            # Open and process the image
            img = Image.open(cover_path)
            
            # Convert to RGB if needed
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (0, 0, 0))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                img = background
            
            # Scale up slightly for full-bleed coverage
            target_size = (1920, 1080)
            img = img.resize(target_size, Image.Resampling.LANCZOS)
            
            # Apply Gaussian blur
            img = img.filter(ImageFilter.GaussianBlur(radius=blur_radius))
            
            # Darken the image
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.0 - darken_factor)
            
            # Save the result
            img.save(output_path, 'PNG', optimize=True)
            print(f"✓ Created background for {game_slug}")
            return str(output_path)
            
        except Exception as e:
            print(f"✗ Failed to create background for {game_slug}: {e}")
            return None
    
    def ensure_game_has_art(self, game_slug, cover_url=None):
        """
        Ensure a game has both cover and background art.
        Downloads cover if needed, generates background from cover.
        
        Returns: (cover_path, background_path)
        """
        # Check for existing cover
        cover_path = self.get_game_cover_path(game_slug)
        
        # Download cover if missing and URL provided
        if not cover_path and cover_url:
            cover_path = self.download_bgg_cover(game_slug, cover_url)
        
        # Check for existing background
        background_path = self.get_game_background_path(game_slug)
        
        # Generate background if missing and we have a cover
        if not background_path and cover_path:
            background_path = self.create_background_from_cover(cover_path, game_slug)
        
        return (cover_path, background_path)
    
    def fill_missing_art_for_all_games(self):
        """
        Scan database and fill missing art for all games.
        This is the main utility function to run locally.
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all base games (not expansions)
        cursor.execute("""
            SELECT slug, name, cover_url
            FROM games
            WHERE is_expansion = 0
            ORDER BY name
        """)
        
        games = cursor.fetchall()
        total = len(games)
        
        print(f"\n{'='*60}")
        print(f"TableTopper Art Pipeline - Processing {total} games")
        print(f"{'='*60}\n")
        
        processed = {'covers_downloaded': 0, 'backgrounds_created': 0, 'already_complete': 0}
        
        for slug, name, cover_url in games:
            print(f"Processing: {name} ({slug})")
            
            cover_before = self.get_game_cover_path(slug)
            background_before = self.get_game_background_path(slug)
            
            cover_path, background_path = self.ensure_game_has_art(slug, cover_url)
            
            # Track what was created
            if not cover_before and cover_path:
                processed['covers_downloaded'] += 1
            if not background_before and background_path:
                processed['backgrounds_created'] += 1
            if cover_before and background_before:
                processed['already_complete'] += 1
            
            # Update database with paths
            if cover_path or background_path:
                self.update_game_style_paths(slug, cover_path, background_path)
            
            print()
        
        conn.close()
        
        print(f"\n{'='*60}")
        print("Summary:")
        print(f"  Already complete: {processed['already_complete']}")
        print(f"  Covers downloaded: {processed['covers_downloaded']}")
        print(f"  Backgrounds created: {processed['backgrounds_created']}")
        print(f"{'='*60}\n")
    
    def update_game_style_paths(self, game_slug, cover_path=None, background_path=None):
        """Update database with art asset paths."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if game_styles entry exists
        cursor.execute("SELECT id FROM game_styles WHERE game_id = ?", (game_slug,))
        exists = cursor.fetchone()
        
        if exists:
            # Update existing entry
            updates = []
            values = []
            if cover_path:
                updates.append("cover_image_path = ?")
                values.append(cover_path)
            if background_path:
                updates.append("background_image_path = ?")
                values.append(background_path)
            
            if updates:
                values.append(game_slug)
                query = f"UPDATE game_styles SET {', '.join(updates)} WHERE game_id = ?"
                cursor.execute(query, values)
        else:
            # Create new entry
            cursor.execute("""
                INSERT INTO game_styles (game_id, cover_image_path, background_image_path)
                VALUES (?, ?, ?)
            """, (game_slug, cover_path, background_path))
        
        conn.commit()
        conn.close()


def main():
    """Run the art pipeline as a standalone script."""
    import sys
    
    pipeline = ArtPipeline()
    
    if len(sys.argv) > 1 and sys.argv[1] == '--game':
        # Process single game
        if len(sys.argv) < 3:
            print("Usage: python art_pipeline.py --game GAME_SLUG [COVER_URL]")
            sys.exit(1)
        
        game_slug = sys.argv[2]
        cover_url = sys.argv[3] if len(sys.argv) > 3 else None
        
        print(f"Processing {game_slug}...")
        cover, background = pipeline.ensure_game_has_art(game_slug, cover_url)
        print(f"Cover: {cover}")
        print(f"Background: {background}")
    else:
        # Process all games
        pipeline.fill_missing_art_for_all_games()


if __name__ == '__main__':
    main()
