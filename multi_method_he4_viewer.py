#!/usr/bin/env python3
"""
HE4 Profile Display - MULTIPLE OUTPUT METHODS
============================================
Zeigt HE4-Profile mit verschiedenen Methoden an, falls matplotlib nicht funktioniert.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from pathlib import Path
import os

def show_profile_multiple_methods(file_path):
    """Zeigt HE4-Profil mit mehreren Methoden"""
    try:
        print(f"\n{'='*60}")
        print(f"📊 ANALYSIERE: {Path(file_path).name}")
        print(f"{'='*60}")
        
        df = pd.read_excel(file_path)
        
        # Bestimme Profiltyp
        if '_horizontal.xlsx' in str(file_path):
            profile_type = "HORIZONTAL"
            deviation_col = 'Y_Coordinate'
            color = 'blue'
        elif '_vertical.xlsx' in str(file_path):
            profile_type = "VERTIKAL"
            deviation_col = 'Profile_Height'
            color = 'red'
        else:
            print(f"❌ Unbekannter Profiltyp: {file_path}")
            return
        
        # Extrahiere Daten
        stations = df['Station'].values
        deviations = df[deviation_col].values
        
        # Entferne NaN
        valid_mask = ~(pd.isna(stations) | pd.isna(deviations))
        stations = stations[valid_mask]
        deviations = deviations[valid_mask]
        
        print(f"📋 PROFIL-INFO:")
        print(f"   Typ: {profile_type}")
        print(f"   Spalte: {deviation_col}")
        print(f"   Datenpunkte: {len(stations)}")
        print(f"   Station: {stations.min():.3f} - {stations.max():.3f} m")
        print(f"   Abweichung: {deviations.min():.6f} - {deviations.max():.6f} m")
        
        # METHODE 1: TERMINAL-GRAFIK (ASCII-Art)
        print(f"\n📈 TERMINAL-GRAFIK ({profile_type} PROFIL):")
        print("-" * 60)
        
        # Normalisiere für ASCII-Darstellung
        width = 50
        height = 15
        
        # Interpoliere auf feste Breite
        x_interp = np.linspace(stations.min(), stations.max(), width)
        y_interp = np.interp(x_interp, stations, deviations)
        
        # Skaliere auf Höhe
        y_min, y_max = y_interp.min(), y_interp.max()
        if y_max != y_min:
            y_scaled = ((y_interp - y_min) / (y_max - y_min) * (height - 1)).astype(int)
        else:
            y_scaled = np.full(width, height // 2, dtype=int)
        
        # Erstelle ASCII-Grid
        grid = [[' ' for _ in range(width)] for _ in range(height)]
        
        # Zeichne Profil
        for i, y in enumerate(y_scaled):
            grid[height - 1 - y][i] = '█'
        
        # Zeichne Null-Linie (falls im Bereich)
        if y_min <= 0 <= y_max:
            zero_line = int((0 - y_min) / (y_max - y_min) * (height - 1))
            for i in range(width):
                if grid[height - 1 - zero_line][i] == ' ':
                    grid[height - 1 - zero_line][i] = '-'
        
        # Ausgabe Grid
        print(f"Max: {y_max:+.4f}m")
        for row in grid:
            print(''.join(row))
        print(f"Min: {y_min:+.4f}m")
        print(f"Station: {stations.min():.1f}m" + " " * (width-20) + f"{stations.max():.1f}m")
        
        # METHODE 2: DETAILLIERTE DATENTABELLE
        print(f"\n📊 DETAILLIERTE MESSDATEN:")
        print("-" * 60)
        print(f"{'Nr.':>3} {'Station (m)':>12} {'Abweichung (m)':>15} {'Balken':>20}")
        print("-" * 60)
        
        # Zeige jeden 10. Punkt oder alle wenn wenige
        step = max(1, len(stations) // 20)
        for i in range(0, len(stations), step):
            station = stations[i]
            deviation = deviations[i]
            
            # Erstelle Mini-Balken
            bar_length = 15
            if y_max != y_min:
                bar_pos = int((deviation - y_min) / (y_max - y_min) * bar_length)
            else:
                bar_pos = bar_length // 2
            
            bar = '·' * bar_length
            if 0 <= bar_pos < bar_length:
                bar = bar[:bar_pos] + '█' + bar[bar_pos+1:]
            
            print(f"{i+1:3d} {station:12.3f} {deviation:+15.6f} {bar}")
        
        # METHODE 3: STATISTISCHE ANALYSE
        print(f"\n📈 STATISTISCHE ANALYSE:")
        print("-" * 40)
        max_abs = max(abs(deviations.min()), abs(deviations.max()))
        print(f"Anzahl Messpunkte:     {len(stations)}")
        print(f"Station-Bereich:       {stations.min():.3f} - {stations.max():.3f} m")
        print(f"Abweichungs-Bereich:   {deviations.min():.6f} - {deviations.max():.6f} m")
        print(f"Max. Betrag-Abweichung: {max_abs:.6f} m")
        print(f"Mittelwert:            {deviations.mean():.6f} m")
        print(f"Standardabweichung:    {deviations.std():.6f} m")
        print(f"Median:                {np.median(deviations):.6f} m")
        
        # Extremwerte
        min_idx = np.argmin(deviations)
        max_idx = np.argmax(deviations)
        print(f"\nEXTREMWERTE:")
        print(f"Minimum: {deviations[min_idx]:+.6f}m bei Station {stations[min_idx]:.3f}m")
        print(f"Maximum: {deviations[max_idx]:+.6f}m bei Station {stations[max_idx]:.3f}m")
        
        # METHODE 4: VERSUCHE MATPLOTLIB
        print(f"\n🖼️  VERSUCHE MATPLOTLIB-ANZEIGE...")
        try:
            # Verschiedene Backends testen
            backends = ['TkAgg', 'Qt5Agg', 'Qt4Agg', 'module://backend_interagg']
            
            for backend in backends:
                try:
                    matplotlib.use(backend)
                    print(f"   Teste Backend: {backend}")
                    
                    fig, ax = plt.subplots(figsize=(12, 6))
                    ax.plot(stations, deviations, color=color, linewidth=2, marker='o', markersize=3)
                    ax.axhline(y=0, color='black', linestyle='--', alpha=0.7)
                    ax.set_xlabel('Station (m)')
                    ax.set_ylabel(f'{profile_type} Abweichung (m)')
                    ax.set_title(f'HE4 {profile_type} Profil: {Path(file_path).stem}')
                    ax.grid(True, alpha=0.3)
                    
                    # Versuche verschiedene Anzeige-Methoden
                    plt.show(block=False)
                    plt.draw()
                    plt.pause(0.5)
                    
                    # Speichere als Bild (Fallback)
                    output_file = f"HE4_Profile_{Path(file_path).stem}.png"
                    plt.savefig(output_file, dpi=150, bbox_inches='tight')
                    print(f"   ✅ Plot gespeichert als: {output_file}")
                    
                    # Versuche Fenster in Vordergrund
                    try:
                        fig.canvas.manager.window.attributes('-topmost', True)
                        fig.canvas.manager.window.attributes('-topmost', False)
                    except:
                        pass
                    
                    print(f"   ✅ Matplotlib erfolgreich mit {backend}")
                    
                    input("   Drücken Sie Enter um fortzufahren...")
                    plt.close()
                    return True
                    
                except Exception as e:
                    print(f"   ❌ Backend {backend} fehlgeschlagen: {e}")
                    continue
            
            print("   ❌ Alle matplotlib-Backends fehlgeschlagen")
            
        except Exception as e:
            print(f"   ❌ Matplotlib komplett fehlgeschlagen: {e}")
        
        # METHODE 5: CSV-EXPORT
        print(f"\n💾 EXPORTIERE DATEN...")
        export_file = f"HE4_Data_{Path(file_path).stem}.csv"
        export_df = pd.DataFrame({
            'Station_m': stations,
            f'{profile_type}_Abweichung_m': deviations
        })
        export_df.to_csv(export_file, index=False)
        print(f"   ✅ Daten exportiert als: {export_file}")
        
        print(f"\n{'='*60}")
        print(f"✅ PROFIL-ANALYSE ABGESCHLOSSEN")
        print(f"{'='*60}")
        
        return True
        
    except Exception as e:
        print(f"❌ FEHLER: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Hauptfunktion"""
    print("🔌 HE4 PROFILE DISPLAY - MULTIPLE METHODS")
    print("=" * 50)
    
    # Finde HE4-Dateien
    he4_files = [f for f in os.listdir('.') if f.startswith('HE4-S3-82-PL-') and f.endswith('.xlsx')]
    he4_files.sort()
    
    if not he4_files:
        print("❌ Keine HE4-Dateien gefunden!")
        return
    
    print(f"✅ {len(he4_files)} HE4-Dateien gefunden")
    
    # Zeige erstes Profil automatisch
    print(f"\n🎯 ANALYSIERE ERSTES PROFIL: {he4_files[0]}")
    show_profile_multiple_methods(he4_files[0])
    
    # Biete weitere Optionen
    while True:
        print(f"\n📋 WEITERE OPTIONEN:")
        print("Enter = Nächstes Profil")
        print("Nummer = Bestimmtes Profil (1-18)")
        print("'a' = Alle Profile")
        print("'q' = Beenden")
        
        try:
            choice = input("Ihre Wahl: ").strip().lower()
            
            if choice == 'q':
                break
            elif choice == 'a':
                for i, file in enumerate(he4_files):
                    print(f"\n📊 Profil {i+1}/{len(he4_files)}")
                    show_profile_multiple_methods(file)
                    if i < len(he4_files) - 1:
                        cont = input("Weiter? (Enter/q): ").strip()
                        if cont.lower() == 'q':
                            break
                break
            elif choice.isdigit():
                num = int(choice)
                if 1 <= num <= len(he4_files):
                    show_profile_multiple_methods(he4_files[num-1])
                else:
                    print("❌ Ungültige Nummer")
            elif choice == "":
                # Nächstes Profil
                current_idx = 0
                if current_idx + 1 < len(he4_files):
                    current_idx += 1
                    show_profile_multiple_methods(he4_files[current_idx])
                else:
                    print("Letztes Profil erreicht.")
            else:
                print("❌ Ungültige Eingabe")
                
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ Fehler: {e}")
    
    print("\n👋 Programm beendet.")

if __name__ == "__main__":
    main()
