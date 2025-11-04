#!/usr/bin/env python3
"""
HE4 Profile Terminal Viewer
===========================
Zeigt HE4-Kabelprofile direkt im Terminal an - keine GUI erforderlich.
"""

import os
import sys
from pathlib import Path
from geometry_file_reader import GeometryFileReader
import math

def create_ascii_plot(stations, deviations, width=80, height=20):
    """Erstellt einen ASCII-Plot der Profildaten"""
    if not stations or not deviations:
        return ["Keine Daten verfügbar"]
    
    # Datenbereiche
    min_station = min(stations)
    max_station = max(stations)
    min_dev = min(deviations)
    max_dev = max(deviations)
    
    # Skalierung
    station_range = max_station - min_station
    dev_range = max_dev - min_dev if max_dev != min_dev else 1
    
    # Plot-Matrix erstellen
    plot = [[' ' for _ in range(width)] for _ in range(height)]
    
    # Achsen zeichnen
    y_zero = height - 1
    if dev_range > 0:
        y_zero = int((0 - min_dev) / dev_range * (height - 1))
        y_zero = max(0, min(height - 1, y_zero))
    
    # Nulllinie
    for x in range(width):
        if 0 <= y_zero < height:
            plot[height - 1 - y_zero][x] = '-'
    
    # Datenpunkte plotten
    for i, (station, dev) in enumerate(zip(stations, deviations)):
        if station_range > 0:
            x = int((station - min_station) / station_range * (width - 1))
        else:
            x = width // 2
            
        if dev_range > 0:
            y = int((dev - min_dev) / dev_range * (height - 1))
        else:
            y = height // 2
            
        y = height - 1 - y  # Y-Achse umkehren
        
        if 0 <= x < width and 0 <= y < height:
            plot[y][x] = '*'
    
    # Y-Achse (links)
    for y in range(height):
        plot[y][0] = '|'
    
    # X-Achse (unten)
    for x in range(width):
        plot[height - 1][x] = '-'
    
    plot[height - 1][0] = '+'  # Ursprung
    
    return [''.join(row) for row in plot]

def print_profile_stats(stations, deviations, filename):
    """Druckt Statistiken über das Profil"""
    print(f"\n📊 PROFIL-STATISTIKEN: {filename}")
    print("=" * 60)
    
    if not stations or not deviations:
        print("❌ Keine gültigen Daten gefunden")
        return
    
    print(f"📏 Anzahl Messpunkte: {len(stations)}")
    print(f"📐 Station-Bereich: {min(stations):.3f} - {max(stations):.3f} m")
    print(f"📏 Gesamtlänge: {max(stations) - min(stations):.3f} m")
    print(f"📊 Abweichungs-Bereich: {min(deviations):.6f} - {max(deviations):.6f} m")
    print(f"📊 Max. Abweichung: ±{max(abs(min(deviations)), abs(max(deviations))):.6f} m")
    
    # Mittelwert und Standardabweichung
    mean_dev = sum(deviations) / len(deviations)
    variance = sum((d - mean_dev) ** 2 for d in deviations) / len(deviations)
    std_dev = math.sqrt(variance)
    
    print(f"📊 Mittelwert: {mean_dev:.6f} m")
    print(f"📊 Standardabweichung: {std_dev:.6f} m")

def display_profile_terminal(filepath):
    """Zeigt ein einzelnes HE4-Profil im Terminal an"""
    print(f"\n🔍 LADE PROFIL: {os.path.basename(filepath)}")
    print("=" * 60)
    
    try:
        reader = GeometryFileReader()
        points = reader.read_file(filepath)
        
        if not points:
            print("❌ Keine Daten geladen")
            return False
        
        print(f"✅ {len(points)} Datenpunkte geladen")
        
        # Extrahiere Koordinaten
        stations = [p.x for p in points]
        deviations = [p.y for p in points]
        
        # Statistiken anzeigen
        print_profile_stats(stations, deviations, os.path.basename(filepath))
        
        # ASCII-Plot erstellen
        print(f"\n📈 PROFIL-VISUALISIERUNG")
        print("=" * 60)
        ascii_plot = create_ascii_plot(stations, deviations, width=70, height=15)
        
        for line in ascii_plot:
            print(line)
        
        print("\nLegende: * = Messpunkt, - = Nulllinie, | = Y-Achse")
        print(f"Y-Achse: Abweichung (m), X-Achse: Station entlang Kabel (m)")
        
        return True
        
    except Exception as e:
        print(f"❌ Fehler beim Laden der Datei: {e}")
        return False

def find_he4_files():
    """Findet alle HE4-Dateien im aktuellen Verzeichnis"""
    he4_files = []
    current_dir = Path.cwd()
    
    for file_path in current_dir.glob("HE4*.xlsx"):
        he4_files.append(str(file_path))
    
    return sorted(he4_files)

def main():
    """Hauptfunktion"""
    print("🔌 HE4 TERMINAL-PROFIL-VIEWER")
    print("=" * 60)
    print("Zeigt HE4-Kabelprofile direkt im Terminal an")
    print("=" * 60)
    
    # HE4-Dateien finden
    he4_files = find_he4_files()
    
    if not he4_files:
        print("❌ Keine HE4-Dateien gefunden")
        print("💡 Stelle sicher, dass HE4*.xlsx Dateien im aktuellen Verzeichnis sind")
        return
    
    print(f"✅ {len(he4_files)} HE4-Dateien gefunden:")
    for i, filepath in enumerate(he4_files, 1):
        print(f"  {i:2d}. {os.path.basename(filepath)}")
    
    while True:
        print(f"\n🎯 OPTIONEN:")
        print("  [1-{}] Bestimmtes Profil anzeigen".format(len(he4_files)))
        print("  [A]    Alle Profile anzeigen")
        print("  [Q]    Beenden")
        
        choice = input("\nWähle eine Option: ").strip().upper()
        
        if choice == 'Q':
            print("👋 Auf Wiedersehen!")
            break
        elif choice == 'A':
            print("\n🚀 ZEIGE ALLE PROFILE...")
            for filepath in he4_files:
                display_profile_terminal(filepath)
                input("\n⏯️  Drücke Enter für das nächste Profil...")
        else:
            try:
                index = int(choice) - 1
                if 0 <= index < len(he4_files):
                    display_profile_terminal(he4_files[index])
                else:
                    print("❌ Ungültige Auswahl")
            except ValueError:
                print("❌ Bitte gib eine gültige Nummer ein")

if __name__ == "__main__":
    main()
