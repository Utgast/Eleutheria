#!/usr/bin/env python3
"""
HE4 KORREKTE Einfache Analyse
=============================
Zeigt die ECHTEN Profildaten aus den HE4 Excel-Dateien ohne Fehlinterpretation.

KORREKTE INTERPRETATION:
- Station = Position entlang Kabel (m)
- X_Coordinate = Horizontale Abweichung vom Ideal-Pfad (m)
- Z_Coordinate = Vertikale Abweichung vom Ideal-Pfad (m)
- Y_Coordinate = Meist konstant oder Station-Duplikat (NICHT verwendet fuer Profile)
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path

def analyze_he4_file_correctly(file_path):
    """Analysiert eine HE4-Datei KORREKT"""
    try:
        print(f"\n{'='*80}")
        print(f"ANALYSIERE: {file_path.name}")
        print(f"{'='*80}")
        
        # Excel-Datei laden
        df = pd.read_excel(file_path)
        
        print(f"DATEI-INFORMATION:")
        print(f"  Anzahl Zeilen: {len(df)}")
        print(f"  Anzahl Spalten: {len(df.columns)}")
        print(f"  Spalten: {list(df.columns)}")
        
        # Zeige erste paar Zeilen der Rohdaten
        print(f"\nERSTE 10 ZEILEN DER ROHDATEN:")
        print("-" * 80)
        for i in range(min(10, len(df))):
            row = df.iloc[i]
            print(f"Zeile {i+1:2d}: ", end="")
            for col in df.columns:
                try:
                    val = row[col]
                    if pd.isna(val):
                        print(f"{col}=NaN      ", end="")
                    else:
                        print(f"{col}={val:8.3f} ", end="")
                except:
                    print(f"{col}={str(row[col])[:8]:8s} ", end="")
            print()
        
        # Bestimme Profiltyp
        if '_horizontal.xlsx' in file_path.name:
            profile_type = "HORIZONTAL"
            deviation_col = 'X_Coordinate'  # Horizontale Abweichung
        elif '_vertical.xlsx' in file_path.name:
            profile_type = "VERTIKAL"  
            deviation_col = 'Z_Coordinate'  # Vertikale Abweichung
        else:
            print("UNBEKANNTER PROFILTYP!")
            return None
        
        print(f"\nPROFIL-INTERPRETATION:")
        print(f"  Profiltyp: {profile_type}")
        print(f"  Station-Spalte: Station")
        print(f"  Abweichungs-Spalte: {deviation_col}")
        
        # Pruefe ob noetige Spalten vorhanden sind
        if 'Station' not in df.columns or deviation_col not in df.columns:
            print(f"FEHLENDE SPALTEN!")
            print(f"  Benoetigt: 'Station' und '{deviation_col}'")
            print(f"  Vorhanden: {list(df.columns)}")
            return None
        
        # Extrahiere die Daten
        stations = df['Station'].values
        deviations = df[deviation_col].values
        
        # Entferne NaN-Werte
        valid_mask = ~(np.isnan(stations) | np.isnan(deviations))
        stations = stations[valid_mask]
        deviations = deviations[valid_mask]
        
        print(f"\nPROFIL-STATISTIK:")
        print(f"  Gueltige Datenpunkte: {len(stations)}")
        print(f"  Station-Bereich: {stations.min():.3f} bis {stations.max():.3f} m")
        print(f"  Abweichungs-Bereich: {deviations.min():.6f} bis {deviations.max():.6f} m")
        print(f"  Max. Betrag-Abweichung: {max(abs(deviations.min()), abs(deviations.max())):.6f} m")
        print(f"  Durchschnittliche Abweichung: {deviations.mean():.6f} m")
        print(f"  Standardabweichung: {deviations.std():.6f} m")
        
        # Zeige typische Datenpunkte
        print(f"\nBEISPIEL-DATENPUNKTE:")
        indices_to_show = [0, len(stations)//4, len(stations)//2, 3*len(stations)//4, len(stations)-1]
        for i in indices_to_show:
            if i < len(stations):
                print(f"  Station {stations[i]:7.4f}m -> {profile_type} Abweichung: {deviations[i]:+8.6f}m")
        
        # Finde Extremwerte
        min_idx = np.argmin(deviations)
        max_idx = np.argmax(deviations)
        
        print(f"\nEXTREMWERTE:")
        print(f"  Min. Abweichung: {deviations[min_idx]:+8.6f}m bei Station {stations[min_idx]:7.4f}m")
        print(f"  Max. Abweichung: {deviations[max_idx]:+8.6f}m bei Station {stations[max_idx]:7.4f}m")
        
        return {
            'profile_type': profile_type,
            'file_name': file_path.name,
            'stations': stations,
            'deviations': deviations,
            'deviation_col': deviation_col,
            'num_points': len(stations),
            'station_range': (stations.min(), stations.max()),
            'deviation_range': (deviations.min(), deviations.max()),
            'max_deviation': max(abs(deviations.min()), abs(deviations.max()))
        }
        
    except Exception as e:
        print(f"FEHLER beim Analysieren von {file_path}: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """Hauptfunktion - Analysiert alle HE4-Profile korrekt"""
    print("HE4-S3-82-PL KORREKTE PROFIL-ANALYSE")
    print("=" * 80)
    print("Zeigt echte Profilabweichungen (NICHT 3D-Koordinaten)")
    print("DEBUG: main() gestartet")
    
    # Finde alle HE4-Dateien
    current_dir = Path(".")
    print(f"DEBUG: Arbeitsverzeichnis: {current_dir.absolute()}")
    he4_files = list(current_dir.glob("HE4-S3-82-PL-*.xlsx"))
    print(f"DEBUG: Gefundene Dateien: {[f.name for f in he4_files]}")
    
    if not he4_files:
        print("Keine HE4-Dateien gefunden!")
        return
    
    print(f"\nGefundene HE4-Dateien: {len(he4_files)}")
    
    # Sortiere Dateien nach Namen
    he4_files.sort()
    
    profiles = []
    
    # Analysiere jede Datei
    for file_path in he4_files:
        result = analyze_he4_file_correctly(file_path)
        if result:
            profiles.append(result)
    
    # Zusammenfassung aller Profile
    print(f"\n{'='*80}")
    print(f"ZUSAMMENFASSUNG ALLER HE4-PROFILE")
    print(f"{'='*80}")
    
    horizontal_profiles = [p for p in profiles if p['profile_type'] == 'HORIZONTAL']
    vertical_profiles = [p for p in profiles if p['profile_type'] == 'VERTIKAL']
    
    print(f"GESAMTSTATISTIK:")
    print(f"  Horizontale Profile: {len(horizontal_profiles)}")
    print(f"  Vertikale Profile: {len(vertical_profiles)}")
    print(f"  Gesamt Profile: {len(profiles)}")
    
    if horizontal_profiles:
        all_h_deviations = np.concatenate([p['deviations'] for p in horizontal_profiles])
        print(f"\nHORIZONTALE ABWEICHUNGEN (GESAMT):")
        print(f"  Bereich: {all_h_deviations.min():.6f} bis {all_h_deviations.max():.6f} m")
        print(f"  Max. Betrag: {max(abs(all_h_deviations.min()), abs(all_h_deviations.max())):.6f} m")
        print(f"  Durchschnitt: {all_h_deviations.mean():.6f} m")
    
    if vertical_profiles:
        all_v_deviations = np.concatenate([p['deviations'] for p in vertical_profiles])
        print(f"\nVERTIKALE ABWEICHUNGEN (GESAMT):")
        print(f"  Bereich: {all_v_deviations.min():.6f} bis {all_v_deviations.max():.6f} m")
        print(f"  Max. Betrag: {max(abs(all_v_deviations.min()), abs(all_v_deviations.max())):.6f} m")
        print(f"  Durchschnitt: {all_v_deviations.mean():.6f} m")
    
    # Pruefe Profilepaare
    print(f"\nPROFILEPAARE:")
    profile_pairs = {}
    for profile in profiles:
        base_name = profile['file_name'].replace('_horizontal.xlsx', '').replace('_vertical.xlsx', '')
        if base_name not in profile_pairs:
            profile_pairs[base_name] = {}
        profile_pairs[base_name][profile['profile_type']] = profile
    
    complete_pairs = 0
    for base_name in sorted(profile_pairs.keys()):
        pair = profile_pairs[base_name]
        has_h = 'HORIZONTAL' in pair
        has_v = 'VERTIKAL' in pair
        
        if has_h and has_v:
            complete_pairs += 1
            status = "VOLLSTAENDIG"
            h_points = pair['HORIZONTAL']['num_points']
            v_points = pair['VERTIKAL']['num_points']
            print(f"  {base_name}: {status} (H:{h_points} + V:{v_points} Punkte)")
        else:
            status = "UNVOLLSTAENDIG"
            print(f"  {base_name}: {status}")
    
    print(f"\nFINALE ZUSAMMENFASSUNG:")
    print(f"  Vollstaendige Profilpaare: {complete_pairs}")
    print(f"  Unvollstaendige Profilpaare: {len(profile_pairs) - complete_pairs}")
    print(f"  Status: {'ALLE PROFILE KORREKT' if complete_pairs == len(profile_pairs) else 'PROBLEME GEFUNDEN'}")

if __name__ == "__main__":
    main()
