#!/usr/bin/env python3
"""
Einfacher HE4 Terminal Viewer - Debug Version
"""

import os
import sys
from pathlib import Path

def find_he4_files():
    """Findet alle HE4-Dateien"""
    print("Suche nach HE4-Dateien...")
    he4_files = []
    current_dir = Path.cwd()
    print(f"Aktuelles Verzeichnis: {current_dir}")
    
    for file_path in current_dir.glob("HE4*.xlsx"):
        he4_files.append(str(file_path))
        print(f"Gefunden: {file_path}")
    
    return sorted(he4_files)

def show_file_info(filepath):
    """Zeigt Informationen über eine HE4-Datei"""
    print(f"\n=== ANALYSIERE: {os.path.basename(filepath)} ===")
    
    try:
        # Import hier, um Fehler zu lokalisieren
        from geometry_file_reader import GeometryFileReader
        print("✅ GeometryFileReader importiert")
        
        reader = GeometryFileReader()
        print("✅ Reader erstellt")
        
        points = reader.read_file(filepath)
        print(f"✅ Datei gelesen: {len(points) if points else 0} Punkte")
        
        if points:
            print(f"Erste 3 Punkte:")
            for i, p in enumerate(points[:3]):
                print(f"  Punkt {i+1}: x={p.x}, y={p.y}, z={p.z}")
        
        return True
        
    except Exception as e:
        print(f"❌ FEHLER: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("🔌 HE4 DEBUG VIEWER")
    print("=" * 40)
    
    # HE4-Dateien finden
    he4_files = find_he4_files()
    
    if not he4_files:
        print("❌ Keine HE4-Dateien gefunden")
        return
    
    print(f"\n✅ {len(he4_files)} HE4-Dateien gefunden")
    
    # Erste Datei analysieren
    if he4_files:
        show_file_info(he4_files[0])

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"HAUPTFEHLER: {e}")
        import traceback
        traceback.print_exc()
