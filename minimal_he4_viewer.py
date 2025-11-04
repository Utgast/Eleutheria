#!/usr/bin/env python3
"""
Minimaler HE4-Profil-Viewer - KEINE DEMOS
=========================================
Zeigt nur HE4-Kabelprofile, keine Demo-Inhalte.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import os

def show_he4_profile_clean(file_path):
    """Zeigt HE4-Profil sauber ohne Warnungen"""
    try:
        df = pd.read_excel(file_path)
        
        # Bestimme Profiltyp und korrekte Spalten
        if '_horizontal.xlsx' in str(file_path):
            profile_type = "HORIZONTAL"
            deviation_col = 'Y_Coordinate'  # Korrekte horizontale Abweichung
            color = 'blue'
            title_suffix = "Horizontale Abweichung"
        elif '_vertical.xlsx' in str(file_path):
            profile_type = "VERTIKAL"
            deviation_col = 'Profile_Height'  # Korrekte vertikale Abweichung
            color = 'red'
            title_suffix = "Vertikale Abweichung"
        else:
            print(f"Unbekannter Profiltyp: {file_path}")
            return
        
        # Extrahiere gültige Daten
        stations = df['Station'].values
        deviations = df[deviation_col].values
        
        # Entferne NaN-Werte
        valid_mask = ~(pd.isna(stations) | pd.isna(deviations))
        stations = stations[valid_mask]
        deviations = deviations[valid_mask]
        
        # Saubere Profil-Darstellung
        plt.figure(figsize=(12, 7))
        plt.plot(stations, deviations, color=color, linewidth=2, alpha=0.8, label=f'{profile_type} Profil')
        plt.scatter(stations, deviations, color=color, s=20, alpha=0.6, edgecolors='black', linewidth=0.5)
        
        # Null-Linie
        plt.axhline(y=0, color='black', linestyle='--', alpha=0.7, linewidth=1, label='Ideal-Position')
        
        # Extremwerte
        min_idx = np.argmin(deviations)
        max_idx = np.argmax(deviations)
        plt.scatter(stations[min_idx], deviations[min_idx], color='green', s=100, marker='v', zorder=5)
        plt.scatter(stations[max_idx], deviations[max_idx], color='red', s=100, marker='^', zorder=5)
        
        # Labels und Titel
        plt.xlabel('Station entlang Kabel (m)', fontsize=12)
        plt.ylabel(f'{title_suffix} (m)', fontsize=12)
        plt.title(f'HE4 Kabel-Profil: {Path(file_path).stem}\n{title_suffix} vom Ideal-Pfad ({len(stations)} Messpunkte)', fontsize=13)
        plt.grid(True, alpha=0.3)
        plt.legend(fontsize=10)
        
        # Statistik-Text
        stats = f'Bereich: {deviations.min():.4f} bis {deviations.max():.4f} m\n'
        stats += f'Max Betrag: {max(abs(deviations.min()), abs(deviations.max())):.4f} m\n'
        stats += f'Mittelwert: {deviations.mean():.4f} m\n'
        stats += f'Std.-Abw.: {deviations.std():.4f} m'
        
        plt.text(0.02, 0.98, stats, transform=plt.gca().transAxes, fontsize=9,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))
        
        plt.tight_layout()
        plt.show()
        
        # Terminal-Ausgabe
        print(f"HE4 {profile_type} PROFIL: {Path(file_path).name}")
        print(f"  Spalte: {deviation_col}")
        print(f"  Messpunkte: {len(stations)}")
        print(f"  Station: {stations.min():.3f} - {stations.max():.3f} m")
        print(f"  Abweichung: {deviations.min():.6f} - {deviations.max():.6f} m")
        print(f"  Max. Betrag: {max(abs(deviations.min()), abs(deviations.max())):.6f} m")
        
    except Exception as e:
        print(f"FEHLER: {e}")

def main():
    """Hauptfunktion"""
    print("HE4 MINIMAL PROFILE VIEWER")
    print("===========================")
    
    # Finde HE4-Dateien
    he4_files = [f for f in os.listdir('.') if f.startswith('HE4-S3-82-PL-') and f.endswith('.xlsx')]
    he4_files.sort()
    
    if not he4_files:
        print("Keine HE4-Dateien gefunden!")
        return
    
    print(f"{len(he4_files)} HE4-Dateien gefunden")
    
    # Zeige erstes verfügbares Profil
    print(f"\nZeige: {he4_files[0]}")
    show_he4_profile_clean(he4_files[0])

if __name__ == "__main__":
    main()
