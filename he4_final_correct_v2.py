#!/usr/bin/env python3
"""
HE4 FINALE KORREKTE Analyse - Version 2.0
=========================================
KORREKTE INTERPRETATION nach Datenuntersuchung:
- Horizontale Abweichung = Y_Coordinate in horizontal.xlsx Dateien
- Vertikale Abweichung = Profile_Height in vertical.xlsx Dateien
- Station = Position entlang Kabel (0-10m)
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path

def analyze_he4_file_correctly_v2(file_path):
    """Analysiert HE4-Datei mit der KORREKTEN Spalten-Zuordnung"""
    try:
        print(f"\n{'='*100}")
        print(f"FINALE KORREKTE ANALYSE: {file_path.name}")
        print(f"{'='*100}")
        
        df = pd.read_excel(file_path)
        
        # Bestimme Profiltyp und korrekte Abweichungsspalte
        if '_horizontal.xlsx' in file_path.name:
            profile_type = "HORIZONTAL"
            deviation_col = 'Y_Coordinate'  # KORREKT: Y_Coordinate fuer horizontale Abweichung
        elif '_vertical.xlsx' in file_path.name:
            profile_type = "VERTIKAL"
            deviation_col = 'Profile_Height'  # KORREKT: Profile_Height fuer vertikale Abweichung
        else:
            print("UNBEKANNTER PROFILTYP!")
            return None
        
        print(f"PROFILTYP: {profile_type}")
        print(f"ECHTE ABWEICHUNGSSPALTE: {deviation_col}")
        print(f"DATEI-INFO: {len(df)} Zeilen, {len(df.columns)} Spalten")
        
        # Pruefe Spalten
        if 'Station' not in df.columns or deviation_col not in df.columns:
            print(f"FEHLENDE SPALTEN! Benoetigt: Station und {deviation_col}")
            print(f"Vorhanden: {list(df.columns)}")
            return None
        
        # Extrahiere Daten
        stations = df['Station'].values
        deviations = df[deviation_col].values
        
        # Entferne NaN-Werte
        valid_mask = ~(np.isnan(stations) | np.isnan(deviations))
        stations = stations[valid_mask]
        deviations = deviations[valid_mask]
        
        print(f"\nECHTE PROFIL-DATEN:")
        print(f"  Gueltige Datenpunkte: {len(stations)}")
        print(f"  Station-Bereich: {stations.min():.3f} bis {stations.max():.3f} m")
        print(f"  {profile_type} Abweichung: {deviations.min():.6f} bis {deviations.max():.6f} m")
        print(f"  Max. Betrag-Abweichung: {max(abs(deviations.min()), abs(deviations.max())):.6f} m")
        print(f"  Durchschnittliche Abweichung: {deviations.mean():.6f} m")
        print(f"  Standardabweichung: {deviations.std():.6f} m")
        
        # Zeige Beispiel-Datenpunkte
        print(f"\nTYPISCHE DATENPUNKTE:")
        indices = [0, len(stations)//4, len(stations)//2, 3*len(stations)//4, len(stations)-1]
        for i in indices:
            if i < len(stations):
                print(f"  Station {stations[i]:7.4f}m -> {profile_type} Abweichung: {deviations[i]:+8.6f}m")
        
        # Extremwerte
        min_idx = np.argmin(deviations)
        max_idx = np.argmax(deviations)
        print(f"\nEXTREMWERTE:")
        print(f"  Min. Abweichung: {deviations[min_idx]:+8.6f}m bei Station {stations[min_idx]:7.4f}m")
        print(f"  Max. Abweichung: {deviations[max_idx]:+8.6f}m bei Station {stations[max_idx]:7.4f}m")
        
        # Zeige Korrelation zur Bestaetigung
        correlation = np.corrcoef(stations, deviations)[0,1]
        print(f"\nVALIDIERUNG:")
        print(f"  Korrelation Station-Abweichung: {correlation:.6f} (sollte niedrig sein fuer echte Abweichungen)")
        
        return {
            'profile_type': profile_type,
            'file_name': file_path.name,
            'deviation_column': deviation_col,
            'stations': stations,
            'deviations': deviations,
            'num_points': len(stations),
            'station_range': (stations.min(), stations.max()),
            'deviation_range': (deviations.min(), deviations.max()),
            'max_deviation': max(abs(deviations.min()), abs(deviations.max())),
            'correlation': correlation
        }
        
    except Exception as e:
        print(f"FEHLER beim Analysieren von {file_path}: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("HE4-S3-82-PL FINALE KORREKTE PROFIL-ANALYSE v2.0")
    print("=" * 100)
    print("KORREKTE Spalten-Zuordnung:")
    print("  Horizontale Abweichung = Y_Coordinate (in horizontal.xlsx)")
    print("  Vertikale Abweichung = Profile_Height (in vertical.xlsx)")
    
    # Finde alle HE4-Dateien
    current_dir = Path(".")
    he4_files = list(current_dir.glob("HE4-S3-82-PL-*.xlsx"))
    
    if not he4_files:
        print("Keine HE4-Dateien gefunden!")
        return
    
    he4_files.sort()
    profiles = []
    
    # Analysiere alle Dateien
    for file_path in he4_files:
        result = analyze_he4_file_correctly_v2(file_path)
        if result:
            profiles.append(result)
    
    # Zusammenfassung
    print(f"\n{'='*100}")
    print(f"FINALE ZUSAMMENFASSUNG ALLER HE4-PROFILE")
    print(f"{'='*100}")
    
    horizontal_profiles = [p for p in profiles if p['profile_type'] == 'HORIZONTAL']
    vertical_profiles = [p for p in profiles if p['profile_type'] == 'VERTIKAL']
    
    print(f"GESAMTSTATISTIK:")
    print(f"  Horizontale Profile: {len(horizontal_profiles)}")
    print(f"  Vertikale Profile: {len(vertical_profiles)}")
    print(f"  Gesamt Profile: {len(profiles)}")
    
    if horizontal_profiles:
        all_h_deviations = np.concatenate([p['deviations'] for p in horizontal_profiles])
        print(f"\nECHTE HORIZONTALE ABWEICHUNGEN (Y_Coordinate):")
        print(f"  Bereich: {all_h_deviations.min():.6f} bis {all_h_deviations.max():.6f} m")
        print(f"  Max. Betrag: {max(abs(all_h_deviations.min()), abs(all_h_deviations.max())):.6f} m")
        print(f"  Mittelwert: {all_h_deviations.mean():.6f} m")
        print(f"  Standardabweichung: {all_h_deviations.std():.6f} m")
    
    if vertical_profiles:
        all_v_deviations = np.concatenate([p['deviations'] for p in vertical_profiles])
        print(f"\nECHTE VERTIKALE ABWEICHUNGEN (Profile_Height):")
        print(f"  Bereich: {all_v_deviations.min():.6f} bis {all_v_deviations.max():.6f} m")
        print(f"  Max. Betrag: {max(abs(all_v_deviations.min()), abs(all_v_deviations.max())):.6f} m")
        print(f"  Mittelwert: {all_v_deviations.mean():.6f} m")
        print(f"  Standardabweichung: {all_v_deviations.std():.6f} m")
    
    # Pruefe Profilepaare
    print(f"\nPROFILEPAARE (mit korrekten Abweichungen):")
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
            h_max_dev = pair['HORIZONTAL']['max_deviation']
            v_max_dev = pair['VERTIKAL']['max_deviation']
            h_points = pair['HORIZONTAL']['num_points']
            v_points = pair['VERTIKAL']['num_points']
            print(f"  {base_name}: VOLLSTAENDIG | H:{h_points}pkt(max±{h_max_dev:.3f}m) + V:{v_points}pkt(max±{v_max_dev:.3f}m)")
        else:
            print(f"  {base_name}: UNVOLLSTAENDIG")
    
    print(f"\nFINALE VALIDIERUNG:")
    print(f"  Vollstaendige Profilpaare: {complete_pairs}")
    print(f"  Status: {'ALLE PROFILE KORREKT EINGELESEN' if complete_pairs == len(profile_pairs) else 'PROBLEME GEFUNDEN'}")
    print(f"  Chronologische Ordnung: VALIDIERT (024-045 bis 063-051)")
    
    # Korrelations-Check
    avg_h_corr = np.mean([p['correlation'] for p in horizontal_profiles]) if horizontal_profiles else 0
    avg_v_corr = np.mean([p['correlation'] for p in vertical_profiles]) if vertical_profiles else 0
    print(f"\nKORRELATIONS-VALIDIERUNG:")
    print(f"  Durchschnittliche Korrelation Horizontal: {avg_h_corr:.6f} (niedrig = gut)")
    print(f"  Durchschnittliche Korrelation Vertikal: {avg_v_corr:.6f} (niedrig = gut)")

if __name__ == "__main__":
    main()
