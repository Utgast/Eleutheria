#!/usr/bin/env python3
"""
HE4 Perfect Terminal Viewer
===========================
Zeigt HE4-Kabelprofile perfekt im Terminal an.
"""

import os
import sys
from pathlib import Path
import math

def create_ascii_profile_plot(vectors, title="HE4 Profile", width=70, height=15):
    """Erstellt einen ASCII-Plot aus 3D-Vektoren"""
    if not vectors:
        return ["Keine Vektoren verfügbar"]
    
    # Extrahiere X (Station) und Y (Abweichung) Koordinaten
    stations = [v.x for v in vectors]
    deviations = [v.y for v in vectors]
    
    if not stations or not deviations:
        return ["Keine gültigen Koordinaten"]
    
    # Bereiche berechnen
    x_min, x_max = min(stations), max(stations)
    y_min, y_max = min(deviations), max(deviations)
    
    x_range = x_max - x_min if x_max != x_min else 1
    y_range = y_max - y_min if y_max != y_min else 1
    
    # Plot-Matrix erstellen
    plot = [[' ' for _ in range(width)] for _ in range(height)]
    
    # Nulllinie zeichnen (wenn 0 im Y-Bereich liegt)
    if y_min <= 0 <= y_max and y_range > 0:
        zero_line = int((0 - y_min) / y_range * (height - 1))
        zero_line = height - 1 - zero_line
        if 0 <= zero_line < height:
            for x in range(1, width):  # Lasse Platz für Y-Achse
                plot[zero_line][x] = '─'
    
    # Datenpunkte plotten
    for station, deviation in zip(stations, deviations):
        # Koordinaten skalieren
        x_plot = int((station - x_min) / x_range * (width - 3)) + 1  # Platz für Achse
        y_plot = int((deviation - y_min) / y_range * (height - 1))
        y_plot = height - 1 - y_plot  # Y-Achse umkehren
        
        if 1 <= x_plot < width and 0 <= y_plot < height:
            plot[y_plot][x_plot] = '●'
    
    # Y-Achse zeichnen
    for y in range(height):
        plot[y][0] = '│'
    
    # X-Achse zeichnen
    for x in range(width):
        plot[height-1][x] = '─'
    
    # Ursprung
    plot[height-1][0] = '└'
    
    # Skalenwerte hinzufügen
    result = []
    result.append(f"\n📈 {title}")
    result.append("=" * (len(title) + 3))
    
    # Plot mit Y-Achsen-Beschriftung
    for i, row in enumerate(plot):
        if i == 0:
            y_val = y_max
        elif i == height - 1:
            y_val = y_min
        elif i == height // 2:
            y_val = (y_max + y_min) / 2
        else:
            y_val = None
        
        line = ''.join(row)
        if y_val is not None:
            result.append(f"{y_val:8.4f}m {line}")
        else:
            result.append(f"         {line}")
    
    # X-Achsen-Beschriftung
    x_labels = f"         {x_min:8.2f}m" + " " * (width - 25) + f"{x_max:8.2f}m"
    result.append(x_labels)
    
    # Statistiken
    result.append("")
    result.append(f"📊 STATISTIKEN:")
    result.append(f"  📏 Länge: {x_max - x_min:.3f}m | Punkte: {len(stations)}")
    result.append(f"  📐 Abweichung: {y_min:.6f}m bis {y_max:.6f}m")
    result.append(f"  📊 Max. Abw.: ±{max(abs(y_min), abs(y_max)):.6f}m")
    
    # Mittelwert und Standardabweichung
    mean_dev = sum(deviations) / len(deviations)
    variance = sum((d - mean_dev) ** 2 for d in deviations) / len(deviations)
    std_dev = math.sqrt(variance)
    result.append(f"  📊 Mittelwert: {mean_dev:.6f}m | Std.abw.: {std_dev:.6f}m")
    
    return result

def display_he4_profile(filepath):
    """Zeigt ein HE4-Profil im Terminal an"""
    print(f"\n🔍 LADE HE4-PROFIL: {os.path.basename(filepath)}")
    print("=" * 70)
    
    try:
        from geometry_file_reader import GeometryFileReader
        
        reader = GeometryFileReader()
        result = reader.read_file(filepath)
        
        if not result:
            print("❌ Keine Daten geladen")
            return False
        
        # Extrahiere die 3D-Vektoren
        vectors = result.get('vectors_3d', [])
        
        if not vectors:
            print("❌ Keine 3D-Vektoren gefunden")
            print(f"📋 Verfügbare Schlüssel: {list(result.keys())}")
            return False
        
        print(f"✅ {len(vectors)} 3D-Vektoren geladen")
        print(f"📊 Profil-Typ: {result.get('profile_type', 'Unbekannt')}")
        print(f"📏 Station-Bereich: {result.get('station_range', 'Unbekannt')}")
        print(f"📐 Abweichungs-Bereich: {result.get('deviation_range', 'Unbekannt')}")
        print(f"🎯 Abweichungs-Spalte: {result.get('deviation_column', 'Unbekannt')}")
        
        # Erstelle und zeige den ASCII-Plot
        plot_lines = create_ascii_profile_plot(vectors, os.path.basename(filepath))
        for line in plot_lines:
            print(line)
        
        return True
        
    except Exception as e:
        print(f"❌ FEHLER: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Hauptfunktion"""
    print("🔌 HE4 PERFECT TERMINAL VIEWER")
    print("=" * 70)
    print("Zeigt HE4-Kabelprofile in ASCII-Grafik im Terminal an")
    print("=" * 70)
    
    # HE4-Dateien finden
    he4_files = sorted(Path.cwd().glob("HE4*.xlsx"))
    
    if not he4_files:
        print("❌ Keine HE4-Dateien gefunden")
        return
    
    print(f"✅ {len(he4_files)} HE4-Dateien gefunden:")
    for i, filepath in enumerate(he4_files, 1):
        print(f"  {i:2d}. {filepath.name}")
    
    # Zeige erstes Profil als Beispiel
    print(f"\n🎯 ZEIGE ERSTES PROFIL ALS BEISPIEL:")
    display_he4_profile(str(he4_files[0]))
    
    # Interaktives Menü
    while True:
        print(f"\n🎯 OPTIONEN:")
        print(f"  [1-{len(he4_files)}] Bestimmtes Profil anzeigen")
        print("  [A] Alle Profile nacheinander anzeigen")
        print("  [H] Nur horizontale Profile anzeigen")
        print("  [V] Nur vertikale Profile anzeigen")
        print("  [Q] Beenden")
        
        choice = input("\nWähle eine Option: ").strip().upper()
        
        if choice == 'Q':
            print("👋 Auf Wiedersehen!")
            break
        elif choice == 'A':
            print("\n🚀 ZEIGE ALLE PROFILE...")
            for i, filepath in enumerate(he4_files, 1):
                print(f"\n📁 PROFIL {i}/{len(he4_files)}")
                display_he4_profile(str(filepath))
                if i < len(he4_files):
                    input("\n⏯️  Drücke Enter für das nächste Profil...")
        elif choice == 'H':
            horizontal_files = [f for f in he4_files if 'horizontal' in f.name]
            print(f"\n🔄 ZEIGE {len(horizontal_files)} HORIZONTALE PROFILE...")
            for filepath in horizontal_files:
                display_he4_profile(str(filepath))
                input("\n⏯️  Drücke Enter für das nächste Profil...")
        elif choice == 'V':
            vertical_files = [f for f in he4_files if 'vertical' in f.name]
            print(f"\n📏 ZEIGE {len(vertical_files)} VERTIKALE PROFILE...")
            for filepath in vertical_files:
                display_he4_profile(str(filepath))
                input("\n⏯️  Drücke Enter für das nächste Profil...")
        else:
            try:
                index = int(choice) - 1
                if 0 <= index < len(he4_files):
                    display_he4_profile(str(he4_files[index]))
                else:
                    print("❌ Ungültige Auswahl")
            except ValueError:
                print("❌ Bitte gib eine gültige Nummer ein")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Programm beendet")
    except Exception as e:
        print(f"HAUPTFEHLER: {e}")
        import traceback
        traceback.print_exc()
