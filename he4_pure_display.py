#!/usr/bin/env python3
"""
HE4 Pure Profile Display - Optimierte Profil-Darstellung
========================================================
Zeigt HE4-Kabelprofile als echte Abweichungsprofile an.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import os

def display_he4_profile_pure(file_path):
    """Zeigt HE4-Profil als reines Abweichungsprofil"""
    try:
        df = pd.read_excel(file_path)
        
        # Bestimme Profiltyp und korrekte Spalten
        if '_horizontal.xlsx' in str(file_path):
            profile_type = "HORIZONTAL"
            deviation_col = 'Y_Coordinate'  # Korrekte horizontale Abweichung
            color = 'blue'
            ylabel = 'Horizontale Abweichung (m)'
        elif '_vertical.xlsx' in str(file_path):
            profile_type = "VERTIKAL"
            deviation_col = 'Profile_Height'  # Korrekte vertikale Abweichung
            color = 'red'
            ylabel = 'Vertikale Abweichung (m)'
        else:
            print(f"❌ Unbekannter Profiltyp: {file_path}")
            return
        
        # Extrahiere gültige Daten
        stations = df['Station'].values
        deviations = df[deviation_col].values
        
        # Entferne NaN-Werte
        valid_mask = ~(pd.isna(stations) | pd.isna(deviations))
        stations = stations[valid_mask]
        deviations = deviations[valid_mask]
        
        # **REINES PROFIL** - Station vs. Abweichung
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Profillinie
        ax.plot(stations, deviations, color=color, linewidth=2, alpha=0.8, label=f'{profile_type} Profil')
        
        # Messpunkte
        ax.scatter(stations, deviations, color=color, s=20, alpha=0.6, edgecolors='black', linewidth=0.5)
        
        # Null-Linie (Ideal-Position)
        ax.axhline(y=0, color='black', linestyle='--', alpha=0.7, linewidth=1, label='Ideal-Position')
        
        # Extremwerte markieren
        min_idx = np.argmin(deviations)
        max_idx = np.argmax(deviations)
        
        ax.scatter(stations[min_idx], deviations[min_idx], color='green', s=100, marker='v', 
                  label=f'Min: {deviations[min_idx]:.4f}m @ {stations[min_idx]:.1f}m', zorder=5)
        ax.scatter(stations[max_idx], deviations[max_idx], color='red', s=100, marker='^', 
                  label=f'Max: {deviations[max_idx]:.4f}m @ {stations[max_idx]:.1f}m', zorder=5)
        
        # Styling
        ax.set_xlabel('Station entlang Kabel (m)', fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.set_title(f'HE4 Kabel-Profil: {Path(file_path).stem}\n{profile_type} Abweichung vom Ideal-Pfad ({len(stations)} Messpunkte)', fontsize=14)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=10)
        
        # Statistik-Box
        stats_text = f'📊 PROFIL-STATISTIK:\n'
        stats_text += f'Abweichungs-Bereich: {deviations.min():.4f} bis {deviations.max():.4f} m\n'
        stats_text += f'Max. Betrag-Abweichung: {max(abs(deviations.min()), abs(deviations.max())):.4f} m\n'
        stats_text += f'Mittelwert: {deviations.mean():.4f} m\n'
        stats_text += f'Standardabweichung: {deviations.std():.4f} m\n'
        stats_text += f'Station-Bereich: {stations.min():.1f} - {stations.max():.1f} m'
        
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, fontsize=9,
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.9))
        
        plt.tight_layout()
        plt.show()
        
        # Terminal-Ausgabe
        print(f"\n📈 {profile_type} PROFIL: {Path(file_path).name}")
        print(f"   📋 Spalte: {deviation_col}")
        print(f"   📊 Messpunkte: {len(stations)}")
        print(f"   📏 Station: {stations.min():.3f} - {stations.max():.3f} m")
        print(f"   📐 Abweichung: {deviations.min():.6f} - {deviations.max():.6f} m")
        print(f"   🎯 Max. Betrag: {max(abs(deviations.min()), abs(deviations.max())):.6f} m")
        print(f"   📈 Mittelwert: {deviations.mean():.6f} m")
        print(f"   📊 Std.-Abw.: {deviations.std():.6f} m")
        
    except Exception as e:
        print(f"❌ FEHLER beim Anzeigen von {file_path}: {e}")

def display_profile_pair_comparison(base_name):
    """Zeigt horizontales und vertikales Profil im Vergleich"""
    h_file = f"{base_name}_horizontal.xlsx"
    v_file = f"{base_name}_vertical.xlsx"
    
    if not Path(h_file).exists() or not Path(v_file).exists():
        print(f"❌ Profil-Paar unvollständig: {base_name}")
        return
    
    try:
        # Lade beide Profile
        h_df = pd.read_excel(h_file)
        v_df = pd.read_excel(v_file)
        
        h_stations = h_df['Station'].values
        h_deviations = h_df['Y_Coordinate'].values
        v_stations = v_df['Station'].values
        v_deviations = v_df['Profile_Height'].values
        
        # Entferne NaN
        h_valid = ~(pd.isna(h_stations) | pd.isna(h_deviations))
        h_stations = h_stations[h_valid]
        h_deviations = h_deviations[h_valid]
        
        v_valid = ~(pd.isna(v_stations) | pd.isna(v_deviations))
        v_stations = v_stations[v_valid]
        v_deviations = v_deviations[v_valid]
        
        # Zwei-Panel Darstellung
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
        
        # Horizontales Profil
        ax1.plot(h_stations, h_deviations, color='blue', linewidth=2, alpha=0.8)
        ax1.scatter(h_stations, h_deviations, color='blue', s=15, alpha=0.6, edgecolors='black', linewidth=0.3)
        ax1.axhline(y=0, color='black', linestyle='--', alpha=0.7, linewidth=1)
        ax1.set_ylabel('Horizontale Abweichung (m)', fontsize=11)
        ax1.set_title(f'HE4 Profil-Vergleich: {base_name}', fontsize=14)
        ax1.grid(True, alpha=0.3)
        
        h_range_text = f'H-Bereich: {h_deviations.min():.4f} bis {h_deviations.max():.4f} m'
        ax1.text(0.02, 0.95, h_range_text, transform=ax1.transAxes, 
                bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
        
        # Vertikales Profil
        ax2.plot(v_stations, v_deviations, color='red', linewidth=2, alpha=0.8)
        ax2.scatter(v_stations, v_deviations, color='red', s=15, alpha=0.6, edgecolors='black', linewidth=0.3)
        ax2.axhline(y=0, color='black', linestyle='--', alpha=0.7, linewidth=1)
        ax2.set_xlabel('Station entlang Kabel (m)', fontsize=11)
        ax2.set_ylabel('Vertikale Abweichung (m)', fontsize=11)
        ax2.grid(True, alpha=0.3)
        
        v_range_text = f'V-Bereich: {v_deviations.min():.4f} bis {v_deviations.max():.4f} m'
        ax2.text(0.02, 0.95, v_range_text, transform=ax2.transAxes, 
                bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.8))
        
        plt.tight_layout()
        plt.show()
        
        print(f"\n📊 PROFIL-PAAR: {base_name}")
        print(f"   🔵 Horizontal: {h_deviations.min():.6f} bis {h_deviations.max():.6f} m")
        print(f"   🔴 Vertikal: {v_deviations.min():.6f} bis {v_deviations.max():.6f} m")
        
    except Exception as e:
        print(f"❌ FEHLER beim Paar-Vergleich: {e}")

def main():
    """Hauptfunktion"""
    print("🔌 HE4 PURE PROFILE DISPLAY")
    print("=" * 50)
    
    # Finde HE4-Dateien
    he4_files = list(Path(".").glob("HE4-S3-82-PL-*.xlsx"))
    he4_files.sort()
    
    if not he4_files:
        print("❌ Keine HE4-Dateien gefunden!")
        return
    
    print(f"✅ {len(he4_files)} HE4-Dateien gefunden")
    
    # Menü
    print(f"\n📋 OPTIONEN:")
    print("1. Erstes Profil anzeigen (schnell)")
    print("2. Bestimmtes Profil wählen")
    print("3. Profil-Paar vergleichen")
    print("4. Mehrere Profile nacheinander")
    
    try:
        choice = input("Wähle Option (1-4, oder Enter für 1): ").strip()
        
        if choice == "2":
            print(f"\n📁 Verfügbare Dateien:")
            for i, file in enumerate(he4_files):
                print(f"  {i+1:2d}. {file.name}")
            
            num = input(f"Datei-Nummer (1-{len(he4_files)}): ").strip()
            if num.isdigit() and 1 <= int(num) <= len(he4_files):
                display_he4_profile_pure(he4_files[int(num)-1])
            else:
                print("❌ Ungültige Auswahl")
        
        elif choice == "3":
            # Finde Basis-Namen für Paare
            base_names = set()
            for file in he4_files:
                base = file.name.replace('_horizontal.xlsx', '').replace('_vertical.xlsx', '')
                base_names.add(base)
            
            print(f"\n📊 Verfügbare Profil-Paare:")
            base_list = sorted(base_names)
            for i, base in enumerate(base_list):
                print(f"  {i+1:2d}. {base}")
            
            num = input(f"Paar-Nummer (1-{len(base_list)}): ").strip()
            if num.isdigit() and 1 <= int(num) <= len(base_list):
                display_profile_pair_comparison(base_list[int(num)-1])
            else:
                print("❌ Ungültige Auswahl")
        
        elif choice == "4":
            count = input("Wie viele Profile? (oder Enter für alle): ").strip()
            if count.isdigit():
                count = min(int(count), len(he4_files))
            else:
                count = len(he4_files)
            
            for i, file in enumerate(he4_files[:count]):
                print(f"\n📊 Profil {i+1}/{count}:")
                display_he4_profile_pure(file)
        
        else:
            # Standard: Erstes Profil
            print(f"\n📊 Zeige erstes Profil:")
            display_he4_profile_pure(he4_files[0])
    
    except KeyboardInterrupt:
        print("\n\n👋 Programm beendet.")

if __name__ == "__main__":
    main()
