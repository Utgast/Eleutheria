#!/usr/bin/env python3
"""
HE4 Auto-Display - Zeigt automatisch alle HE4-Profile an
========================================================
"""

import os
import sys
from pathlib import Path
import math

def create_simple_ascii_plot(stations, deviations, title="Profile", width=60, height=12):
    """Erstellt einen einfachen ASCII-Plot"""
    if not stations or not deviations:
        return ["Keine Daten verfügbar"]
    
    # Bereiche berechnen
    x_min, x_max = min(stations), max(stations)
    y_min, y_max = min(deviations), max(deviations)
    
    x_range = x_max - x_min if x_max != x_min else 1
    y_range = y_max - y_min if y_max != y_min else 1
    
    # Plot-Matrix erstellen
    plot = [[' ' for _ in range(width)] for _ in range(height)]
    
    # Nulllinie finden und zeichnen
    if y_min <= 0 <= y_max and y_range > 0:
        zero_line = int((0 - y_min) / y_range * (height - 1))
        zero_line = height - 1 - zero_line
        if 0 <= zero_line < height:
            for x in range(width):
                plot[zero_line][x] = '-'
    
    # Datenpunkte plotten
    for station, deviation in zip(stations, deviations):
        # Koordinaten skalieren
        if x_range > 0:
            x_plot = int((station - x_min) / x_range * (width - 1))
        else:
            x_plot = width // 2
            
        if y_range > 0:
            y_plot = int((deviation - y_min) / y_range * (height - 1))
        else:
            y_plot = height // 2
            
        y_plot = height - 1 - y_plot  # Y-Achse umkehren
        
        if 0 <= x_plot < width and 0 <= y_plot < height:
            plot[y_plot][x_plot] = '*'
    
    # Achsen hinzufügen
    for y in range(height):
        if y < height:
            plot[y][0] = '|'
    for x in range(width):
        plot[height-1][x] = '-'
    plot[height-1][0] = '+'
    
    # Als Strings formatieren
    result = []
    result.append(f"\n📈 {title}")
    result.append("=" * (len(title) + 3))
    for row in plot:
        result.append(''.join(row))
    result.append(f"📏 Station: {x_min:.3f}m bis {x_max:.3f}m")
    result.append(f"📐 Abweichung: {y_min:.6f}m bis {y_max:.6f}m")
    result.append(f"📊 Punkte: {len(stations)} | Max. Abw.: ±{max(abs(y_min), abs(y_max)):.6f}m")
    
    return result

def extract_data_from_result(result):
    """Extrahiert Stations- und Abweichungsdaten aus dem GeometryFileReader Ergebnis"""
    stations = []
    deviations = []
    
    if isinstance(result, dict):
        # Suche nach bekannten Schlüsseln
        if 'stations' in result and 'deviations' in result:
            return result['stations'], result['deviations']
        
        # Suche nach 'points' Schlüssel
        if 'points' in result:
            points = result['points']
            if isinstance(points, list):
                try:
                    stations = [getattr(p, 'x', 0) for p in points]
                    deviations = [getattr(p, 'y', 0) for p in points]
                    return stations, deviations
                except:
                    pass
        
        # Durchsuche alle Werte im Dictionary
        for key, value in result.items():
            print(f"  🔍 Schlüssel '{key}': {type(value)}")
            if isinstance(value, list) and len(value) > 0:
                # Prüfe ob es eine Liste von Objekten mit x,y ist
                try:
                    first_item = value[0]
                    if hasattr(first_item, 'x') and hasattr(first_item, 'y'):
                        stations = [getattr(item, 'x', 0) for item in value]
                        deviations = [getattr(item, 'y', 0) for item in value]
                        print(f"  ✅ Gefunden in '{key}': {len(stations)} Punkte")
                        return stations, deviations
                except:
                    pass
    
    elif isinstance(result, list):
        # Direkte Liste von Punkten
        try:
            stations = [getattr(p, 'x', 0) for p in result]
            deviations = [getattr(p, 'y', 0) for p in result]
            return stations, deviations
        except:
            pass
    
    return stations, deviations

def analyze_he4_file(filepath):
    """Analysiert eine HE4-Datei und zeigt das Profil an"""
    print(f"\n🔍 LADE: {os.path.basename(filepath)}")
    print("-" * 60)
    
    try:
        from geometry_file_reader import GeometryFileReader
        
        reader = GeometryFileReader()
        result = reader.read_file(filepath)
        
        if not result:
            print("❌ Keine Daten geladen")
            return False
        
        print(f"📊 Ergebnis-Typ: {type(result)}")
        
        # Extrahiere die tatsächlichen Koordinaten
        stations, deviations = extract_data_from_result(result)
        
        if not stations or not deviations:
            print("❌ Keine gültigen Koordinaten gefunden")
            print("📋 Verfügbare Datenstruktur:")
            if isinstance(result, dict):
                for key, value in result.items():
                    print(f"  {key}: {type(value)}")
            return False
        
        print(f"✅ {len(stations)} Datenpunkte extrahiert")
        
        # Erstelle und zeige den Plot
        plot_lines = create_simple_ascii_plot(stations, deviations, os.path.basename(filepath))
        for line in plot_lines:
            print(line)
        
        return True
        
    except Exception as e:
        print(f"❌ FEHLER: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Hauptfunktion - zeigt alle HE4-Profile automatisch an"""
    print("🔌 HE4 AUTO-PROFILE DISPLAY")
    print("=" * 60)
    print("Automatische Anzeige aller HE4-Kabelprofile")
    print("=" * 60)
    
    # HE4-Dateien finden
    he4_files = sorted(Path.cwd().glob("HE4*.xlsx"))
    
    if not he4_files:
        print("❌ Keine HE4-Dateien im aktuellen Verzeichnis gefunden")
        return
    
    print(f"✅ {len(he4_files)} HE4-Dateien gefunden")
    
    success_count = 0
    
    # Alle Dateien durchgehen
    for i, filepath in enumerate(he4_files, 1):
        print(f"\n📁 DATEI {i}/{len(he4_files)}")
        
        if analyze_he4_file(str(filepath)):
            success_count += 1
        
        # Kurze Pause zwischen den Dateien
        if i < len(he4_files):
            print("\n" + "="*60)
    
    print(f"\n🎯 ZUSAMMENFASSUNG:")
    print(f"✅ {success_count}/{len(he4_files)} Profile erfolgreich angezeigt")
    print("🔌 Alle HE4-Profile wurden verarbeitet!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Programm unterbrochen")
    except Exception as e:
        print(f"HAUPTFEHLER: {e}")
        import traceback
        traceback.print_exc()
