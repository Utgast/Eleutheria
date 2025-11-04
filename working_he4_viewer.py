#!/usr/bin/env python3
"""
HE4 Terminal Profile Viewer - Funktionsfähige Version
====================================================
Zeigt HE4-Kabelprofile direkt im Terminal an.
"""

import os
import sys
from pathlib import Path
import math

def create_simple_ascii_plot(data_points, title="Profile", width=60, height=15):
    """Erstellt einen einfachen ASCII-Plot"""
    if not data_points:
        return ["Keine Daten verfügbar"]
    
    # Extrahiere X und Y Werte
    x_vals = []
    y_vals = []
    
    if isinstance(data_points, dict):
        # Falls es ein Dictionary ist, extrahiere die Werte
        if 'stations' in data_points and 'deviations' in data_points:
            x_vals = data_points['stations']
            y_vals = data_points['deviations']
    elif hasattr(data_points, '__iter__'):
        # Falls es eine Liste von Objekten ist
        try:
            x_vals = [getattr(p, 'x', 0) for p in data_points]
            y_vals = [getattr(p, 'y', 0) for p in data_points]
        except:
            return ["Datenformat nicht erkannt"]
    
    if not x_vals or not y_vals:
        return ["Keine gültigen Koordinaten gefunden"]
    
    # Bereiche berechnen
    x_min, x_max = min(x_vals), max(x_vals)
    y_min, y_max = min(y_vals), max(y_vals)
    
    x_range = x_max - x_min if x_max != x_min else 1
    y_range = y_max - y_min if y_max != y_min else 1
    
    # Plot-Matrix erstellen
    plot = [[' ' for _ in range(width)] for _ in range(height)]
    
    # Nulllinie finden
    if y_min <= 0 <= y_max:
        zero_line = int((0 - y_min) / y_range * (height - 1))
        zero_line = height - 1 - zero_line
        for x in range(width):
            if 0 <= zero_line < height:
                plot[zero_line][x] = '-'
    
    # Datenpunkte plotten
    for x_val, y_val in zip(x_vals, y_vals):
        # Koordinaten skalieren
        x_plot = int((x_val - x_min) / x_range * (width - 1))
        y_plot = int((y_val - y_min) / y_range * (height - 1))
        y_plot = height - 1 - y_plot  # Y-Achse umkehren
        
        if 0 <= x_plot < width and 0 <= y_plot < height:
            plot[y_plot][x_plot] = '*'
    
    # Achsen hinzufügen
    for y in range(height):
        plot[y][0] = '|'
    for x in range(width):
        plot[height-1][x] = '-'
    plot[height-1][0] = '+'
    
    # Als Strings zurückgeben
    result = [title, '=' * len(title)]
    result.extend([''.join(row) for row in plot])
    result.append(f"X: {x_min:.3f} bis {x_max:.3f} | Y: {y_min:.6f} bis {y_max:.6f}")
    
    return result

def analyze_he4_file(filepath):
    """Analysiert eine HE4-Datei und gibt die Daten zurück"""
    print(f"\n🔍 ANALYSIERE: {os.path.basename(filepath)}")
    print("-" * 50)
    
    try:
        from geometry_file_reader import GeometryFileReader
        
        reader = GeometryFileReader()
        result = reader.read_file(filepath)
        
        if not result:
            print("❌ Keine Daten geladen")
            return None
        
        # Debug: Zeige die Struktur
        print(f"📊 Datentyp: {type(result)}")
        
        if isinstance(result, dict):
            print(f"📋 Dictionary-Schlüssel: {list(result.keys())}")
            
            # Versuche verschiedene Schlüssel zu finden
            stations = None
            deviations = None
            
            if 'stations' in result and 'deviations' in result:
                stations = result['stations']
                deviations = result['deviations']
            elif 'points' in result:
                points = result['points']
                if isinstance(points, list) and len(points) > 0:
                    try:
                        stations = [p.x for p in points]
                        deviations = [p.y for p in points]
                    except:
                        print("❌ Kann nicht auf x/y Attribute zugreifen")
                        return None
            
            if stations and deviations:
                print(f"✅ {len(stations)} Datenpunkte gefunden")
                print(f"📏 Station-Bereich: {min(stations):.3f} - {max(stations):.3f} m")
                print(f"📐 Abweichungs-Bereich: {min(deviations):.6f} - {max(deviations):.6f} m")
                
                return {
                    'stations': stations,
                    'deviations': deviations,
                    'filename': os.path.basename(filepath)
                }
        
        print("❌ Unbekannte Datenstruktur")
        return None
        
    except Exception as e:
        print(f"❌ FEHLER: {e}")
        import traceback
        traceback.print_exc()
        return None

def display_profile_menu():
    """Zeigt das Hauptmenü an"""
    print("\n🔌 HE4 TERMINAL PROFILE VIEWER")
    print("=" * 50)
    
    # HE4-Dateien finden
    he4_files = sorted(Path.cwd().glob("HE4*.xlsx"))
    
    if not he4_files:
        print("❌ Keine HE4-Dateien im aktuellen Verzeichnis gefunden")
        return
    
    print(f"✅ {len(he4_files)} HE4-Dateien gefunden:")
    for i, filepath in enumerate(he4_files, 1):
        print(f"  {i:2d}. {filepath.name}")
    
    while True:
        print(f"\n🎯 OPTIONEN:")
        print(f"  [1-{len(he4_files)}] Bestimmtes Profil anzeigen")
        print("  [A] Alle Profile anzeigen") 
        print("  [Q] Beenden")
        
        choice = input("\nWähle eine Option: ").strip().upper()
        
        if choice == 'Q':
            print("👋 Auf Wiedersehen!")
            break
        elif choice == 'A':
            print("\n🚀 ZEIGE ALLE PROFILE...")
            for filepath in he4_files:
                data = analyze_he4_file(str(filepath))
                if data:
                    ascii_plot = create_simple_ascii_plot(data, data['filename'])
                    for line in ascii_plot:
                        print(line)
                input("\n⏯️  Drücke Enter für das nächste Profil...")
        else:
            try:
                index = int(choice) - 1
                if 0 <= index < len(he4_files):
                    data = analyze_he4_file(str(he4_files[index]))
                    if data:
                        ascii_plot = create_simple_ascii_plot(data, data['filename'])
                        for line in ascii_plot:
                            print(line)
                else:
                    print("❌ Ungültige Auswahl")
            except ValueError:
                print("❌ Bitte gib eine gültige Nummer ein")

if __name__ == "__main__":
    try:
        display_profile_menu()
    except KeyboardInterrupt:
        print("\n👋 Programm beendet")
    except Exception as e:
        print(f"FEHLER: {e}")
        import traceback
        traceback.print_exc()
