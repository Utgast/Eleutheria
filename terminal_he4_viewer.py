#!/usr/bin/env python3
"""
HE4 Terminal Profile Viewer - DIREKTE ANZEIGE
=============================================
Zeigt HE4-Profile direkt im Terminal an, ohne matplotlib-Abhängigkeiten.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import os

def create_ascii_plot(stations, deviations, width=60, height=20):
    """Erstellt ASCII-Plot der Profildaten"""
    if len(stations) == 0:
        return []
    
    # Normalisiere Daten
    x_min, x_max = stations.min(), stations.max()
    y_min, y_max = deviations.min(), deviations.max()
    
    # Verhindere Division durch Null
    if x_max == x_min:
        x_max = x_min + 1
    if y_max == y_min:
        y_max = y_min + 0.001
    
    # Erstelle Grid
    grid = [[' ' for _ in range(width)] for _ in range(height)]
    
    # Zeichne Achsen
    # Y-Achse (links)
    for y in range(height):
        grid[y][0] = '|'
    
    # X-Achse (unten)
    for x in range(width):
        grid[height-1][x] = '-'
    
    # Null-Linie zeichnen (falls 0 im Y-Bereich)
    if y_min <= 0 <= y_max:
        zero_y = int((height-2) * (1 - (0 - y_min) / (y_max - y_min)))
        for x in range(1, width):
            if grid[zero_y][x] == ' ':
                grid[zero_y][x] = '·'
    
    # Datenpunkte plotten
    for i in range(len(stations)):
        # Berechne Pixel-Position
        x_pos = int((stations[i] - x_min) / (x_max - x_min) * (width - 2)) + 1
        y_pos = int((height-2) * (1 - (deviations[i] - y_min) / (y_max - y_min)))
        
        # Begrenze auf Grid-Größe
        x_pos = max(1, min(width-1, x_pos))
        y_pos = max(0, min(height-2, y_pos))
        
        # Setze Punkt
        grid[y_pos][x_pos] = '█'
    
    # Verbinde Punkte mit Linien (einfache Interpolation)
    for i in range(len(stations)-1):
        x1 = int((stations[i] - x_min) / (x_max - x_min) * (width - 2)) + 1
        y1 = int((height-2) * (1 - (deviations[i] - y_min) / (y_max - y_min)))
        x2 = int((stations[i+1] - x_min) / (x_max - x_min) * (width - 2)) + 1
        y2 = int((height-2) * (1 - (deviations[i+1] - y_min) / (y_max - y_min)))
        
        # Begrenze Koordinaten
        x1, x2 = max(1, min(width-1, x1)), max(1, min(width-1, x2))
        y1, y2 = max(0, min(height-2, y1)), max(0, min(height-2, y2))
        
        # Zeichne Linie zwischen Punkten
        steps = max(abs(x2-x1), abs(y2-y1))
        if steps > 0:
            for step in range(steps+1):
                t = step / steps
                x = int(x1 + t * (x2 - x1))
                y = int(y1 + t * (y2 - y1))
                if 1 <= x < width and 0 <= y < height-1:
                    if grid[y][x] == ' ':
                        grid[y][x] = '▪'
    
    return grid, (x_min, x_max), (y_min, y_max)

def show_he4_profile_terminal(file_path):
    """Zeigt HE4-Profil im Terminal"""
    try:
        print(f"\n{'='*80}")
        print(f"📊 HE4 PROFIL: {Path(file_path).name}")
        print(f"{'='*80}")
        
        # Lade Daten
        df = pd.read_excel(file_path)
        
        # Bestimme Profiltyp
        if '_horizontal.xlsx' in str(file_path):
            profile_type = "HORIZONTAL"
            deviation_col = 'Y_Coordinate'
            symbol = "🔵"
        elif '_vertical.xlsx' in str(file_path):
            profile_type = "VERTIKAL"
            deviation_col = 'Profile_Height'
            symbol = "🔴"
        else:
            print(f"❌ Unbekannter Profiltyp")
            return False
        
        # Extrahiere gültige Daten
        stations = df['Station'].values
        deviations = df[deviation_col].values
        
        # Entferne NaN-Werte
        valid_mask = ~(pd.isna(stations) | pd.isna(deviations))
        stations = stations[valid_mask]
        deviations = deviations[valid_mask]
        
        if len(stations) == 0:
            print("❌ Keine gültigen Daten gefunden")
            return False
        
        print(f"{symbol} PROFILTYP: {profile_type}")
        print(f"📋 SPALTE: {deviation_col}")
        print(f"📊 DATENPUNKTE: {len(stations)}")
        print(f"📏 STATION: {stations.min():.3f} - {stations.max():.3f} m")
        print(f"📐 ABWEICHUNG: {deviations.min():.6f} - {deviations.max():.6f} m")
        
        # Erstelle ASCII-Plot
        print(f"\n📈 PROFIL-GRAFIK:")
        print("-" * 80)
        
        grid, (x_min, x_max), (y_min, y_max) = create_ascii_plot(stations, deviations)
        
        # Y-Achsen-Labels (links)
        y_labels = []
        for i in range(len(grid)):
            y_val = y_max - (i / (len(grid)-1)) * (y_max - y_min)
            if i % 4 == 0:  # Nur jeden 4. Wert
                y_labels.append(f"{y_val:+6.3f}")
            else:
                y_labels.append("      ")
        
        # Ausgabe Grid mit Labels
        for i, (row, label) in enumerate(zip(grid, y_labels)):
            print(f"{label} {''.join(row)}")
        
        # X-Achsen-Labels (unten)
        x_label_line = "        "  # Offset für Y-Label
        for i in range(len(grid[0])):
            if i == 0:
                x_label_line += "|"
            elif i == len(grid[0]) - 1:
                x_label_line += "|"
            elif i % 10 == 0:
                x_label_line += "|"
            else:
                x_label_line += " "
        
        print(x_label_line)
        
        # X-Werte
        x_values_line = f"      {x_min:6.1f}"
        spaces_needed = len(grid[0]) - 15
        x_values_line += " " * (spaces_needed//2)
        x_values_line += f"{(x_min+x_max)/2:6.1f}"
        x_values_line += " " * (spaces_needed - spaces_needed//2)
        x_values_line += f"{x_max:6.1f}"
        print(x_values_line)
        print(f"        Station entlang Kabel (m)")
        
        # Statistiken
        print(f"\n📊 STATISTIKEN:")
        print("-" * 40)
        max_abs = max(abs(deviations.min()), abs(deviations.max()))
        
        print(f"Min. Abweichung:       {deviations.min():+8.6f} m")
        print(f"Max. Abweichung:       {deviations.max():+8.6f} m")
        print(f"Max. Betrag-Abweichung: {max_abs:8.6f} m")
        print(f"Mittelwert:            {deviations.mean():+8.6f} m")
        print(f"Standardabweichung:     {deviations.std():8.6f} m")
        print(f"Median:                {np.median(deviations):+8.6f} m")
        
        # Extremwerte finden
        min_idx = np.argmin(deviations)
        max_idx = np.argmax(deviations)
        
        print(f"\n🎯 EXTREMWERTE:")
        print(f"Minimum: {deviations[min_idx]:+8.6f} m bei Station {stations[min_idx]:7.3f} m")
        print(f"Maximum: {deviations[max_idx]:+8.6f} m bei Station {stations[max_idx]:7.3f} m")
        
        # Zeige repräsentative Datenpunkte
        print(f"\n📋 REPRÄSENTATIVE DATENPUNKTE:")
        print(f"{'Nr.'} {'Station (m)'} {'Abweichung (m)'}")
        print("-" * 35)
        
        # Zeige Start, Mitte, Ende und Extreme
        indices = [0, len(stations)//4, len(stations)//2, 3*len(stations)//4, len(stations)-1, min_idx, max_idx]
        indices = sorted(set(indices))  # Entferne Duplikate und sortiere
        
        for i in indices:
            marker = ""
            if i == min_idx:
                marker = " ← MIN"
            elif i == max_idx:
                marker = " ← MAX"
            elif i == 0:
                marker = " ← START"
            elif i == len(stations)-1:
                marker = " ← END"
            
            print(f"{i+1:3d} {stations[i]:11.3f} {deviations[i]:+13.6f}{marker}")
        
        print(f"\n{'='*80}")
        return True
        
    except Exception as e:
        print(f"❌ FEHLER: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Hauptfunktion"""
    print("🔌 HE4 TERMINAL PROFILE VIEWER")
    print("=" * 50)
    print("Zeigt HE4-Kabelprofile direkt im Terminal an")
    
    # Finde HE4-Dateien
    he4_files = [f for f in os.listdir('.') if f.startswith('HE4-S3-82-PL-') and f.endswith('.xlsx')]
    he4_files.sort()
    
    if not he4_files:
        print("\n❌ Keine HE4-Dateien gefunden!")
        print("Stellen Sie sicher, dass Sie im richtigen Verzeichnis sind.")
        return
    
    print(f"\n✅ {len(he4_files)} HE4-Dateien gefunden")
    
    # Zeige verfügbare Dateien
    print(f"\n📁 VERFÜGBARE HE4-PROFILE:")
    for i, file in enumerate(he4_files):
        profile_type = "HORIZONTAL 🔵" if "_horizontal" in file else "VERTIKAL 🔴"
        print(f"  {i+1:2d}. {file} ({profile_type})")
    
    # Automatisch erstes Profil anzeigen
    print(f"\n🎯 ZEIGE ERSTES PROFIL AUTOMATISCH:")
    show_he4_profile_terminal(he4_files[0])
    
    # Weitere Optionen
    while True:
        print(f"\n📋 WEITERE OPTIONEN:")
        print("Enter = Nächstes Profil")
        print("1-18  = Bestimmtes Profil anzeigen")
        print("'a'   = Alle Profile nacheinander")
        print("'h'   = Nur horizontale Profile")
        print("'v'   = Nur vertikale Profile")
        print("'q'   = Beenden")
        
        try:
            choice = input("\nIhre Wahl: ").strip().lower()
            
            if choice == 'q':
                break
            elif choice == 'a':
                print("\n🔄 ZEIGE ALLE PROFILE:")
                for i, file in enumerate(he4_files):
                    print(f"\n📊 Profil {i+1}/{len(he4_files)}")
                    show_he4_profile_terminal(file)
                    if i < len(he4_files) - 1:
                        cont = input("\nWeiter zum nächsten Profil? (Enter/q): ").strip().lower()
                        if cont == 'q':
                            break
                break
            elif choice == 'h':
                h_files = [f for f in he4_files if '_horizontal' in f]
                print(f"\n🔵 ZEIGE {len(h_files)} HORIZONTALE PROFILE:")
                for file in h_files:
                    show_he4_profile_terminal(file)
                    input("Enter für nächstes horizontales Profil...")
            elif choice == 'v':
                v_files = [f for f in he4_files if '_vertical' in f]
                print(f"\n🔴 ZEIGE {len(v_files)} VERTIKALE PROFILE:")
                for file in v_files:
                    show_he4_profile_terminal(file)
                    input("Enter für nächstes vertikales Profil...")
            elif choice.isdigit():
                num = int(choice)
                if 1 <= num <= len(he4_files):
                    show_he4_profile_terminal(he4_files[num-1])
                else:
                    print(f"❌ Ungültige Nummer. Wählen Sie 1-{len(he4_files)}")
            elif choice == "":
                # Zeige nächstes Profil (zyklisch)
                current_file = he4_files[0]  # Vereinfacht für Demo
                show_he4_profile_terminal(current_file)
            else:
                print("❌ Ungültige Eingabe")
                
        except KeyboardInterrupt:
            print("\n\n👋 Programm beendet durch Benutzer.")
            break
        except Exception as e:
            print(f"❌ Fehler: {e}")
    
    print("\n👋 Auf Wiedersehen!")

if __name__ == "__main__":
    main()
