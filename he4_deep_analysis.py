#!/usr/bin/env python3
"""
HE4 FINALE KORREKTE Analyse
===========================
Detaillierte Untersuchung aller Spalten um die echten Profilabweichungen zu finden.
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path

def deep_analyze_he4_file(file_path):
    """Tiefgehende Analyse einer HE4-Datei mit allen Spalten"""
    try:
        print(f"\n{'='*100}")
        print(f"TIEFANALYSE: {file_path.name}")
        print(f"{'='*100}")
        
        df = pd.read_excel(file_path)
        
        # Bestimme Profiltyp
        if '_horizontal.xlsx' in file_path.name:
            profile_type = "HORIZONTAL"
        elif '_vertical.xlsx' in file_path.name:
            profile_type = "VERTIKAL"
        else:
            profile_type = "UNBEKANNT"
        
        print(f"PROFILTYP: {profile_type}")
        print(f"DATEI-INFO: {len(df)} Zeilen, {len(df.columns)} Spalten")
        print(f"SPALTEN: {list(df.columns)}")
        
        # Zeige erste 5 Zeilen komplett
        print(f"\nERSTE 5 ZEILEN (ALLE SPALTEN):")
        print("-" * 100)
        for i in range(min(5, len(df))):
            print(f"Zeile {i+1}:")
            for col in df.columns:
                val = df.iloc[i][col]
                print(f"  {col:15s}: {val:12.6f}")
            print()
        
        # Analysiere jede Spalte statistisch
        print(f"SPALTEN-STATISTIKEN:")
        print("-" * 100)
        for col in df.columns:
            values = df[col].dropna()
            if len(values) > 0:
                print(f"{col:15s}: Min={values.min():8.6f} | Max={values.max():8.6f} | Range={values.max()-values.min():8.6f} | Mean={values.mean():8.6f}")
        
        # Spezial-Analyse: Welche Spalte könnte die echte Abweichung sein?
        print(f"\nABWEICHUNGS-KANDIDATEN für {profile_type}:")
        print("-" * 100)
        
        station = df['Station'].values
        
        candidates = {}
        for col in ['X_Coordinate', 'Y_Coordinate', 'Z_Coordinate', 'Profile_Height']:
            if col in df.columns:
                values = df[col].dropna().values
                
                # Prüfe ob linear mit Station korreliert (= NICHT Abweichung)
                correlation_with_station = np.corrcoef(station[:len(values)], values)[0,1] if len(values) > 1 else 0
                
                # Prüfe Variabilität
                variability = np.std(values) if len(values) > 1 else 0
                
                # Prüfe ob Werte um 0 schwanken (typisch für Abweichungen)
                mean_abs_deviation_from_zero = np.mean(np.abs(values))
                
                candidates[col] = {
                    'correlation_with_station': correlation_with_station,
                    'variability': variability,
                    'mean_abs_dev_from_zero': mean_abs_deviation_from_zero,
                    'range': values.max() - values.min(),
                    'values_sample': values[:5]
                }
                
                print(f"{col:15s}: Korr.Station={correlation_with_station:6.3f} | Var={variability:6.3f} | AbsDev0={mean_abs_deviation_from_zero:6.3f} | Range={values.max()-values.min():6.3f}")
        
        # Bestimme wahrscheinlichste Abweichungsspalte
        best_candidate = None
        best_score = -1
        
        for col, stats in candidates.items():
            # Score: niedrige Station-Korrelation + hohe Variabilität = wahrscheinlich Abweichung
            score = (1 - abs(stats['correlation_with_station'])) * stats['variability']
            print(f"{col:15s}: SCORE = {score:8.3f}")
            
            if score > best_score:
                best_score = score
                best_candidate = col
        
        print(f"\nWAHRSCHEINLICHSTE ABWEICHUNGSSPALTE: {best_candidate}")
        
        if best_candidate:
            deviation_values = df[best_candidate].dropna().values
            station_values = df['Station'].dropna().values[:len(deviation_values)]
            
            print(f"\nABWEICHUNGS-ANALYSE ({best_candidate}):")
            print(f"  Wertebereich: {deviation_values.min():.6f} bis {deviation_values.max():.6f}")
            print(f"  Max. Betrag: {max(abs(deviation_values.min()), abs(deviation_values.max())):.6f}")
            print(f"  Mittelwert: {deviation_values.mean():.6f}")
            print(f"  Standardabweichung: {deviation_values.std():.6f}")
            
            return {
                'profile_type': profile_type,
                'file_name': file_path.name,
                'best_deviation_column': best_candidate,
                'stations': station_values,
                'deviations': deviation_values,
                'num_points': len(deviation_values),
                'deviation_range': (deviation_values.min(), deviation_values.max()),
                'max_deviation': max(abs(deviation_values.min()), abs(deviation_values.max()))
            }
        
        return None
        
    except Exception as e:
        print(f"FEHLER bei {file_path}: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("HE4-S3-82-PL FINALE KORREKTE PROFIL-ANALYSE")
    print("=" * 100)
    print("Detaillierte Untersuchung aller Spalten zur Identifizierung der echten Abweichungen")
    
    # Analysiere nur erste 2 Dateien im Detail
    test_files = [
        'HE4-S3-82-PL-024-045_horizontal.xlsx',
        'HE4-S3-82-PL-024-045_vertical.xlsx'
    ]
    
    for filename in test_files:
        file_path = Path(filename)
        if file_path.exists():
            result = deep_analyze_he4_file(file_path)
        else:
            print(f"DATEI NICHT GEFUNDEN: {filename}")

if __name__ == "__main__":
    main()
