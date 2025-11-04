#!/usr/bin/env python3
"""
HE4 Profile Viewer - GARANTIERTE ANZEIGE
=======================================
Zeigt HE4-Profile garantiert an, auch wenn matplotlib-Fenster Probleme hat.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from pathlib import Path
import os

# Stelle sicher, dass matplotlib interaktive Backends verwendet
matplotlib.use('TkAgg')  # Erzwinge TkAgg Backend
plt.ion()  # Interaktiver Modus

def show_profile_guaranteed(file_path):
    """Zeigt HE4-Profil garantiert an"""
    try:
        print(f"Lade Datei: {file_path}")
        df = pd.read_excel(file_path)
        
        # Bestimme Profiltyp
        if '_horizontal.xlsx' in str(file_path):
            profile_type = "HORIZONTAL"
            deviation_col = 'Y_Coordinate'
            color = 'blue'
            ylabel = "Horizontale Abweichung (m)"
        elif '_vertical.xlsx' in str(file_path):
            profile_type = "VERTIKAL"
            deviation_col = 'Profile_Height'
            color = 'red'  
            ylabel = "Vertikale Abweichung (m)"
        else:
            print(f"Unbekannter Profiltyp: {file_path}")
            return
        
        print(f"Profiltyp: {profile_type}")
        print(f"Verwendete Spalte: {deviation_col}")
        
        # Extrahiere Daten
        stations = df['Station'].values
        deviations = df[deviation_col].values
        
        # Entferne NaN
        valid_mask = ~(pd.isna(stations) | pd.isna(deviations))
        stations = stations[valid_mask]
        deviations = deviations[valid_mask]
        
        print(f"Gültige Datenpunkte: {len(stations)}")
        print(f"Station-Bereich: {stations.min():.3f} - {stations.max():.3f} m")
        print(f"Abweichungs-Bereich: {deviations.min():.6f} - {deviations.max():.6f} m")
        
        # Erstelle neues Figure
        fig = plt.figure(figsize=(12, 8))
        fig.suptitle(f'HE4 Kabel-Profil: {Path(file_path).stem}', fontsize=14, fontweight='bold')
        
        # Plot erstellen
        ax = fig.add_subplot(111)
        
        # Hauptlinie
        line = ax.plot(stations, deviations, color=color, linewidth=2.5, alpha=0.9, 
                      label=f'{profile_type} Profil')[0]
        
        # Datenpunkte
        scatter = ax.scatter(stations, deviations, color=color, s=25, alpha=0.7, 
                           edgecolors='black', linewidth=0.5, zorder=5)
        
        # Null-Linie
        ax.axhline(y=0, color='black', linestyle='--', alpha=0.8, linewidth=1.5, 
                  label='Ideal-Position')
        
        # Extremwerte markieren
        min_idx = np.argmin(deviations)
        max_idx = np.argmax(deviations)
        
        ax.scatter(stations[min_idx], deviations[min_idx], color='green', s=120, 
                  marker='v', label=f'Min: {deviations[min_idx]:.4f}m', zorder=10, 
                  edgecolors='black', linewidth=1)
        ax.scatter(stations[max_idx], deviations[max_idx], color='red', s=120, 
                  marker='^', label=f'Max: {deviations[max_idx]:.4f}m', zorder=10,
                  edgecolors='black', linewidth=1)
        
        # Styling
        ax.set_xlabel('Station entlang Kabel (m)', fontsize=12, fontweight='bold')
        ax.set_ylabel(ylabel, fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.4, linestyle='-', linewidth=0.5)
        ax.legend(fontsize=11, loc='best', framealpha=0.9)
        
        # Statistik-Box
        max_abs = max(abs(deviations.min()), abs(deviations.max()))
        stats_text = f'📊 PROFIL-STATISTIK:\n'
        stats_text += f'Datenpunkte: {len(stations)}\n'
        stats_text += f'Bereich: {deviations.min():.4f} bis {deviations.max():.4f} m\n'
        stats_text += f'Max. Betrag: {max_abs:.4f} m\n'
        stats_text += f'Mittelwert: {deviations.mean():.4f} m\n'
        stats_text += f'Std.-Abw.: {deviations.std():.4f} m'
        
        # Positioniere Statistik-Box
        bbox_props = dict(boxstyle='round,pad=0.5', facecolor='lightgray', alpha=0.9)
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, fontsize=10,
                verticalalignment='top', bbox=bbox_props, family='monospace')
        
        # Achsen-Limits optimieren
        x_margin = (stations.max() - stations.min()) * 0.05
        y_margin = (deviations.max() - deviations.min()) * 0.1
        ax.set_xlim(stations.min() - x_margin, stations.max() + x_margin)
        ax.set_ylim(deviations.min() - y_margin, deviations.max() + y_margin)
        
        # Layout anpassen
        plt.tight_layout()
        
        # MEHRERE VERSUCHE DAS FENSTER ZU ÖFFNEN
        print("Versuche Fenster zu öffnen...")
        
        # Versuch 1: Normales show()
        plt.show()
        
        # Versuch 2: Figure explizit anzeigen
        fig.show()
        
        # Versuch 3: Erzwinge Update
        plt.draw()
        plt.pause(0.1)
        
        # Versuch 4: Bring Fenster in Vordergrund
        try:
            fig.canvas.manager.window.wm_attributes('-topmost', 1)
            fig.canvas.manager.window.wm_attributes('-topmost', 0)
        except:
            pass
        
        # Warte auf Benutzereingabe
        print("\n" + "="*60)
        print("PROFIL-FENSTER SOLLTE JETZT GEÖFFNET SEIN!")
        print("Falls nicht sichtbar, prüfen Sie die Taskleiste.")
        print("Drücken Sie Enter um fortzufahren...")
        print("="*60)
        
        # Terminal-Ausgabe als Backup
        print(f"\n📈 {profile_type} PROFIL DETAILS:")
        print(f"Datei: {Path(file_path).name}")
        print(f"Spalte: {deviation_col}")
        print(f"Datenpunkte: {len(stations)}")
        print(f"Station: {stations.min():.3f} - {stations.max():.3f} m")
        print(f"Abweichung: {deviations.min():.6f} - {deviations.max():.6f} m")
        print(f"Max. Betrag: {max_abs:.6f} m")
        
        # Zeige erste und letzte paar Datenpunkte
        print(f"\nERSTE 5 DATENPUNKTE:")
        for i in range(min(5, len(stations))):
            print(f"  Station {stations[i]:7.3f}m -> Abweichung {deviations[i]:+8.6f}m")
        
        if len(stations) > 10:
            print(f"\nLETZTE 5 DATENPUNKTE:")
            for i in range(max(0, len(stations)-5), len(stations)):
                print(f"  Station {stations[i]:7.3f}m -> Abweichung {deviations[i]:+8.6f}m")
        
        try:
            input()  # Warte auf Enter
        except KeyboardInterrupt:
            print("\nProgramm beendet.")
        
        return True
        
    except Exception as e:
        print(f"FEHLER beim Anzeigen von {file_path}: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_matplotlib():
    """Teste matplotlib Setup"""
    print("Teste matplotlib Setup...")
    try:
        fig, ax = plt.subplots(figsize=(8, 6))
        x = [1, 2, 3, 4, 5]
        y = [2, 4, 1, 5, 3]
        ax.plot(x, y, 'bo-')
        ax.set_title('Matplotlib Test')
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.grid(True)
        
        print("Matplotlib Test-Plot erstellt. Versuche anzuzeigen...")
        plt.show()
        plt.pause(1)
        
        print("Matplotlib Test erfolgreich!")
        return True
    except Exception as e:
        print(f"Matplotlib Test fehlgeschlagen: {e}")
        return False

def main():
    """Hauptfunktion"""
    print("🔌 HE4 PROFILE VIEWER - GARANTIERTE ANZEIGE")
    print("=" * 50)
    
    # Teste matplotlib zuerst
    if not test_matplotlib():
        print("❌ Matplotlib Problem erkannt!")
        return
    
    # Finde HE4-Dateien
    he4_files = [f for f in os.listdir('.') if f.startswith('HE4-S3-82-PL-') and f.endswith('.xlsx')]
    he4_files.sort()
    
    if not he4_files:
        print("❌ Keine HE4-Dateien gefunden!")
        return
    
    print(f"✅ {len(he4_files)} HE4-Dateien gefunden")
    
    # Zeige alle verfügbaren Dateien
    print(f"\n📁 VERFÜGBARE HE4-DATEIEN:")
    for i, file in enumerate(he4_files):
        profile_type = "HORIZONTAL" if "_horizontal" in file else "VERTIKAL"
        print(f"  {i+1:2d}. {file} ({profile_type})")
    
    print(f"\n📋 OPTIONEN:")
    print("Enter = Erstes Profil anzeigen")
    print("Nummer = Bestimmtes Profil anzeigen")
    print("'a' = Alle Profile nacheinander")
    print("'q' = Beenden")
    
    try:
        choice = input("Ihre Wahl: ").strip().lower()
        
        if choice == 'q':
            print("Programm beendet.")
            return
        elif choice == 'a':
            print("Zeige alle Profile nacheinander...")
            for i, file in enumerate(he4_files):
                print(f"\n📊 Profil {i+1}/{len(he4_files)}: {file}")
                if show_profile_guaranteed(file):
                    if i < len(he4_files) - 1:
                        cont = input("Weiter zum nächsten Profil? (Enter/q): ").strip().lower()
                        if cont == 'q':
                            break
        elif choice.isdigit():
            num = int(choice)
            if 1 <= num <= len(he4_files):
                selected_file = he4_files[num-1]
                print(f"Zeige Profil: {selected_file}")
                show_profile_guaranteed(selected_file)
            else:
                print("❌ Ungültige Nummer")
        else:
            # Standard: Erstes Profil
            print(f"Zeige erstes Profil: {he4_files[0]}")
            show_profile_guaranteed(he4_files[0])
    
    except KeyboardInterrupt:
        print("\n\nProgramm beendet.")
    except Exception as e:
        print(f"❌ Unerwarteter Fehler: {e}")

if __name__ == "__main__":
    main()
