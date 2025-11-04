#!/usr/bin/env python3
"""
HE4 Einfache Korrekte Analyse
Zeigt die echten Profilabweichungen ohne Fehlinterpretation
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path

def analyze_he4_profile_correct(file_path):
    """Analysiert HE4-Profil mit korrekter Interpretation"""
    try:
        print(f"\n{'='*60}")
        print(f"📁 ANALYSIERE: {file_path.name}")
        print(f"{'='*60}")
        
        # Excel-Datei laden
        df = pd.read_excel(file_path)
        
        print(f"📊 DATEI-INFO:")
        print(f"  Zeilen: {len(df)}")
        print(f"  Spalten: {list(df.columns)}")
        
        # Bestimme Profiltyp
        if '_horizontal.xlsx' in file_path.name:
            profile_type = "HORIZONTAL"
            deviation_col = 'X_Coordinate'  # Horizontale Abweichung
        elif '_vertical.xlsx' in file_path.name:
            profile_type = "VERTIKAL"
            deviation_col = 'Z_Coordinate'  # Vertikale Abweichung
        else:
            print("❌ UNBEKANNTER PROFILTYP!")
            return
        
        print(f"🎯 PROFILTYP: {profile_type}")
        print(f"📏 ABWEICHUNGS-SPALTE: {deviation_col}")
        
        # Daten extrahieren
        if 'Station' not in df.columns or deviation_col not in df.columns:
            print(f"❌ FEHLENDE SPALTEN!")
            return
        
        stations = df['Station'].values
        deviations = df[deviation_col].values
        
        print(f"\n📈 PROFIL-STATISTIK:")
        print(f"  Station-Bereich: {stations.min():.3f} bis {stations.max():.3f} m")
        print(f"  Abweichungs-Bereich: {deviations.min():.6f} bis {deviations.max():.6f} m")
        print(f"  Max. Betrag-Abweichung: {max(abs(deviations.min()), abs(deviations.max())):.6f} m")
        print(f"  Durchschnittliche Abweichung: {deviations.mean():.6f} m")
        print(f"  Standardabweichung: {deviations.std():.6f} m")
        
        # Zeige ersten und letzten Datenpunkte
        print(f"\n📍 ERSTE 5 DATENPUNKTE:")
        for i in range(min(5, len(stations))):
            print(f"  Station {stations[i]:7.4f}m → Abweichung {deviations[i]:+8.6f}m")
        
        print(f"\n📍 LETZTE 5 DATENPUNKTE:")
        for i in range(max(0, len(stations)-5), len(stations)):
            print(f"  Station {stations[i]:7.4f}m → Abweichung {deviations[i]:+8.6f}m")
        
        # Suche nach Extremwerten
        min_idx = np.argmin(deviations)
        max_idx = np.argmax(deviations)
        
        print(f"\n🎯 EXTREMWERTE:")
        print(f"  Min. Abweichung: {deviations[min_idx]:+8.6f}m bei Station {stations[min_idx]:7.4f}m")
        print(f"  Max. Abweichung: {deviations[max_idx]:+8.6f}m bei Station {stations[max_idx]:7.4f}m")
        
        return {
            'profile_type': profile_type,
            'stations': stations,
            'deviations': deviations,
            'file_name': file_path.name
        }
        
    except Exception as e:
        print(f"❌ FEHLER: {e}")
        return None

def main():
    print("HE4-S3-82-PL KORREKTE Profil-Analyse")
    print("=" * 60)
    print("Zeigt echte Profilabweichungen (NICHT 3D-Koordinaten)")
    
    # Finde alle HE4-Dateien
    current_dir = Path(".")
    he4_files = list(current_dir.glob("HE4-S3-82-PL-*.xlsx"))
    
    if not he4_files:
        print("❌ Keine HE4-Dateien gefunden!")
        return
    
    print(f"\n🔍 Gefundene HE4-Dateien: {len(he4_files)}")
    
    # Sortiere Dateien
    he4_files.sort()
    
    profiles = []
    
    # Analysiere jede Datei
    for file_path in he4_files:
        result = analyze_he4_profile_correct(file_path)
        if result:
            profiles.append(result)
    
    # Zusammenfassung
    print(f"\n{'='*80}")
    print(f"ZUSAMMENFASSUNG ALLER HE4-PROFILE")
    print(f"{'='*80}")
    
    horizontal_profiles = [p for p in profiles if p['profile_type'] == 'HORIZONTAL']
    vertical_profiles = [p for p in profiles if p['profile_type'] == 'VERTIKAL']
    
    print(f"📊 GESAMTSTATISTIK:")
    print(f"  Horizontale Profile: {len(horizontal_profiles)}")
    print(f"  Vertikale Profile: {len(vertical_profiles)}")
    print(f"  Gesamt Profile: {len(profiles)}")
    
    if horizontal_profiles:
        all_h_deviations = np.concatenate([p['deviations'] for p in horizontal_profiles])
        print(f"\n🔴 HORIZONTALE ABWEICHUNGEN:")
        print(f"  Bereich: {all_h_deviations.min():.6f} bis {all_h_deviations.max():.6f} m")
        print(f"  Max. Betrag: {max(abs(all_h_deviations.min()), abs(all_h_deviations.max())):.6f} m")
        print(f"  Durchschnitt: {all_h_deviations.mean():.6f} m")
    
    if vertical_profiles:
        all_v_deviations = np.concatenate([p['deviations'] for p in vertical_profiles])
        print(f"\n🔵 VERTIKALE ABWEICHUNGEN:")
        print(f"  Bereich: {all_v_deviations.min():.6f} bis {all_v_deviations.max():.6f} m")
        print(f"  Max. Betrag: {max(abs(all_v_deviations.min()), abs(all_v_deviations.max())):.6f} m")
        print(f"  Durchschnitt: {all_v_deviations.mean():.6f} m")
    
    # Profilepaare
    print(f"\n🔗 PROFILEPAARE:")
    base_names = set()
    for profile in profiles:
        base_name = profile['file_name'].replace('_horizontal.xlsx', '').replace('_vertical.xlsx', '')
        base_names.add(base_name)
    
    for base_name in sorted(base_names):
        h_file = f"{base_name}_horizontal.xlsx"
        v_file = f"{base_name}_vertical.xlsx"
        has_h = any(p['file_name'] == h_file for p in profiles)
        has_v = any(p['file_name'] == v_file for p in profiles)
        
        status = "✅ VOLLSTÄNDIG" if (has_h and has_v) else "❌ UNVOLLSTÄNDIG"
        print(f"  {base_name}: {status}")

if __name__ == "__main__":
    main()
