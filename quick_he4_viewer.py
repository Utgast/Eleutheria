#!/usr/bin/env python3
"""
Schnelle HE4-Profil-Anzeige - Direkt ohne Menü
==============================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

def quick_show_he4_profile(file_path):
    """Schnelle HE4-Profil-Anzeige"""
    try:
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
        
        # Lade Daten
        stations = df['Station'].values
        deviations = df[deviation_col].values
        
        # Entferne NaN
        valid_mask = ~(pd.isna(stations) | pd.isna(deviations))
        stations = stations[valid_mask]
        deviations = deviations[valid_mask]
        
        # Plot
        plt.figure(figsize=(12, 6))
        plt.plot(stations, deviations, color=color, marker='o', linewidth=2, markersize=3, alpha=0.8)
        plt.xlabel('Station (m)')
        plt.ylabel(f'{profile_type} Abweichung (m)')
        plt.title(f'HE4 Profil: {Path(file_path).name}')
        plt.grid(True, alpha=0.3)
        plt.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        
        # Statistiken
        stats = f'Bereich: {deviations.min():.4f} bis {deviations.max():.4f} m\n'
        stats += f'Max Betrag: {max(abs(deviations.min()), abs(deviations.max())):.4f} m'
        plt.text(0.02, 0.98, stats, transform=plt.gca().transAxes, 
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        plt.tight_layout()
        plt.show()
        
        print(f"✅ {profile_type} Profil: {len(stations)} Punkte")
        print(f"   Abweichung: {deviations.min():.6f} bis {deviations.max():.6f} m")
        
    except Exception as e:
        print(f"❌ Fehler: {e}")

if __name__ == "__main__":
    # Zeige erstes verfügbares HE4-Profil
    he4_files = list(Path(".").glob("HE4-S3-82-PL-*.xlsx"))
    
    if he4_files:
        print(f"🔌 Zeige HE4-Profil: {he4_files[0].name}")
        quick_show_he4_profile(he4_files[0])
    else:
        print("❌ Keine HE4-Dateien gefunden!")
