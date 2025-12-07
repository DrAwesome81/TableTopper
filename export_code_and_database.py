#!/usr/bin/env python3
"""
Export all code and database files to a single .txt file.
Excludes: Backups folder, venv_312 folder, assets folder, and __pycache__ folders.
"""

import os
from pathlib import Path
import sqlite3
from datetime import datetime

# File extensions to include
CODE_EXTENSIONS = {'.py', '.txt', '.md', '.csv', '.bat', '.ps1', '.cfg', '.ini', '.env'}
DATABASE_EXTENSIONS = {'.db', '.sqlite', '.sqlite3'}

# Folders to exclude
EXCLUDED_FOLDERS = {'Backups', 'venv_312', 'assets', '__pycache__', '.git'}

def should_include_file(file_path):
    """Check if a file should be included in the export."""
    # Check if file is in an excluded folder
    parts = Path(file_path).parts
    for excluded in EXCLUDED_FOLDERS:
        if excluded in parts:
            return False
    
    # Check file extension
    ext = Path(file_path).suffix.lower()
    return ext in CODE_EXTENSIONS or ext in DATABASE_EXTENSIONS

def export_database(db_path, output_file):
    """Export database schema and data to the output file."""
    if not os.path.exists(db_path):
        return
    
    output_file.write(f"\n{'='*80}\n")
    output_file.write(f"DATABASE EXPORT: {db_path}\n")
    output_file.write(f"{'='*80}\n\n")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all table names
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = cursor.fetchall()
        
        for (table_name,) in tables:
            output_file.write(f"\n{'-'*80}\n")
            output_file.write(f"TABLE: {table_name}\n")
            output_file.write(f"{'-'*80}\n\n")
            
            # Get table schema
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            output_file.write("SCHEMA:\n")
            for col in columns:
                col_id, col_name, col_type, not_null, default_val, pk = col
                pk_str = " PRIMARY KEY" if pk else ""
                not_null_str = " NOT NULL" if not_null else ""
                default_str = f" DEFAULT {default_val}" if default_val else ""
                output_file.write(f"  {col_name} ({col_type}{pk_str}{not_null_str}{default_str})\n")
            output_file.write("\n")
            
            # Get all data
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
            
            output_file.write(f"DATA ({len(rows)} rows):\n")
            if rows:
                # Get column names
                col_names = [desc[0] for desc in cursor.description]
                output_file.write(f"Columns: {', '.join(col_names)}\n\n")
                
                # Write rows (limit to first 1000 rows per table to avoid huge files)
                max_rows = 1000
                for i, row in enumerate(rows[:max_rows]):
                    output_file.write(f"Row {i+1}:\n")
                    for col_name, value in zip(col_names, row):
                        # Truncate very long values
                        if value and isinstance(value, str) and len(value) > 500:
                            value = value[:500] + "... [truncated]"
                        output_file.write(f"  {col_name}: {value}\n")
                    output_file.write("\n")
                
                if len(rows) > max_rows:
                    output_file.write(f"... ({len(rows) - max_rows} more rows not shown)\n\n")
            else:
                output_file.write("(No data)\n\n")
        
        conn.close()
        
    except Exception as e:
        output_file.write(f"ERROR exporting database: {e}\n\n")

def main():
    """Main export function."""
    # Get the project root directory
    project_root = Path(__file__).parent
    
    # Create output filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"tabletopper_export_{timestamp}.txt"
    
    print(f"Exporting code and database to {output_filename}...")
    
    with open(output_filename, 'w', encoding='utf-8') as output_file:
        # Write header
        output_file.write("="*80 + "\n")
        output_file.write("TABLETOPPER PROJECT EXPORT\n")
        output_file.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        output_file.write("="*80 + "\n\n")
        
        # Collect all files to export
        code_files = []
        database_files = []
        
        for root, dirs, files in os.walk(project_root):
            # Remove excluded directories from dirs list to prevent walking into them
            dirs[:] = [d for d in dirs if d not in EXCLUDED_FOLDERS]
            
            for file in files:
                file_path = Path(root) / file
                rel_path = file_path.relative_to(project_root)
                
                if should_include_file(file_path):
                    ext = file_path.suffix.lower()
                    if ext in DATABASE_EXTENSIONS:
                        database_files.append(file_path)
                    else:
                        code_files.append(file_path)
        
        # Export code files
        output_file.write(f"\n{'='*80}\n")
        output_file.write("CODE FILES\n")
        output_file.write(f"{'='*80}\n\n")
        
        for file_path in sorted(code_files):
            rel_path = file_path.relative_to(project_root)
            output_file.write(f"\n{'='*80}\n")
            output_file.write(f"FILE: {rel_path}\n")
            output_file.write(f"{'='*80}\n\n")
            
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    output_file.write(content)
                    if not content.endswith('\n'):
                        output_file.write('\n')
            except Exception as e:
                output_file.write(f"ERROR reading file: {e}\n")
        
        # Export database files
        output_file.write(f"\n\n{'='*80}\n")
        output_file.write("DATABASE FILES\n")
        output_file.write(f"{'='*80}\n\n")
        
        for db_path in sorted(database_files):
            export_database(db_path, output_file)
        
        output_file.write(f"\n{'='*80}\n")
        output_file.write("END OF EXPORT\n")
        output_file.write(f"{'='*80}\n")
    
    print(f"Export complete! Saved to: {output_filename}")
    print(f"Total code files: {len(code_files)}")
    print(f"Total database files: {len(database_files)}")

if __name__ == "__main__":
    main()

