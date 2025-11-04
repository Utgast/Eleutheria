#!/usr/bin/env python3
"""
HE4 KORREKTE Profile Analyse
============================
Korrekte Interpretation der HE4-Profildaten:
- Station = Längsposition entlang des Kabels (0-10m)
- X_Coordinate = Profilabweichung in horizontaler Richtung
- Y_Coordinate = NICHT verwendet (oft 0 oder Station-Duplikat)
- Z_Coordinate = Profilabweichung in vertikaler Richtung
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import os
import glob
from pathlib import Path

class HE4ProfilePoint:
    def __init__(self, station, horizontal_deviation, vertical_deviation):
        self.station = float(station)           # Position entlang Kabel (0-10m)
        self.h_deviation = float(horizontal_deviation)  # Horizontale Abweichung
        self.v_deviation = float(vertical_deviation)    # Vertikale Abweichung
    
    def __str__(self):
        return f"Station {self.station:.3f}: H={self.h_deviation:.6f}, V={self.v_deviation:.6f}"
    
    def __repr__(self):
        return self.__str__()

class HE4CorrectAnalyzer:
    def __init__(self, data_directory=None):
        if data_directory is None:
            data_directory = os.getcwd()
        self.data_directory = Path(data_directory)
        self.profiles = {}  # Dict von Profilname zu {'horizontal': [], 'vertical': []}
        
    def find_he4_files(self):
        """Find all HE4-S3-82-PL Excel files"""
        pattern = "HE4-S3-82-PL-*.xlsx"
        files = list(self.data_directory.glob(pattern))
        
        print(f"\n=== HE4 KORREKTE DATEI-ANALYSE ===")
        print(f"Gefundene Dateien: {len(files)}")
        
        profile_groups = {}
        
        for file in files:
            filename = file.name
            if '_horizontal.xlsx' in filename:
                base = filename.replace('_horizontal.xlsx', '')
                if base not in profile_groups:
                    profile_groups[base] = {}
                profile_groups[base]['horizontal'] = file
                print(f"  H: {filename}")
            elif '_vertical.xlsx' in filename:
                base = filename.replace('_vertical.xlsx', '')
                if base not in profile_groups:
                    profile_groups[base] = {}
                profile_groups[base]['vertical'] = file
                print(f"  V: {filename}")
        
        # Nur vollständige Paare
        complete_pairs = []
        for base, files in profile_groups.items():
            if 'horizontal' in files and 'vertical' in files:
                complete_pairs.append((base, files['horizontal'], files['vertical']))
        
        print(f"\nKomplette Profilepaare: {len(complete_pairs)}")
        for base, h_file, v_file in complete_pairs:
            print(f"  {base}")
        
        return complete_pairs
    
    def read_profile_data(self, file_path, profile_type):
        """Liest Profildaten korrekt aus Excel-Datei"""
        try:
            df = pd.read_excel(file_path)
            profile_points = []
            
            print(f"\n📊 LESE: {file_path.name} ({profile_type})")
            print(f"Spalten: {list(df.columns)}")
            print(f"Form: {df.shape}")
            
            # Korrekte Spalten-Interpretation für HE4-Profile
            station_col = 'Station'
            if profile_type == 'horizontal':
                # Für horizontale Profile: X_Coordinate ist die Abweichung
                deviation_col = 'X_Coordinate'  
            else:
                # Für vertikale Profile: Z_Coordinate ist die Abweichung
                deviation_col = 'Z_Coordinate'
            
            if station_col not in df.columns or deviation_col not in df.columns:
                print(f"❌ FEHLER: Benötigte Spalten nicht gefunden!")
                print(f"Benötigt: {station_col}, {deviation_col}")
                return []
            
            for idx, row in df.iterrows():
                try:
                    station = float(row[station_col])
                    deviation = float(row[deviation_col])
                    
                    # Erstelle Profilpunkt (für Visualisierung setzen wir unbenutzte Achse auf 0)
                    if profile_type == 'horizontal':
                        point = HE4ProfilePoint(station, deviation, 0.0)
                    else:
                        point = HE4ProfilePoint(station, 0.0, deviation)
                    
                    profile_points.append(point)
                    
                except (ValueError, TypeError) as e:
                    print(f"Fehler in Zeile {idx}: {e}")
                    continue
            
            print(f"✅ Erfolgreich {len(profile_points)} Punkte geladen")
            if profile_points:
                print(f"Erstes Punkt: {profile_points[0]}")
                print(f"Letztes Punkt: {profile_points[-1]}")
            
            return profile_points
            
        except Exception as e:
            print(f"❌ FEHLER beim Lesen von {file_path}: {e}")
            return []
    
    def load_all_profiles(self):
        """Lädt alle HE4-Profile korrekt"""
        pairs = self.find_he4_files()
        
        if not pairs:
            print("❌ Keine HE4-Profilepaare gefunden!")
            return False
        
        print(f"\n=== LADE ALLE PROFILE ===")
        
        for base, h_file, v_file in pairs:
            print(f"\n🔄 Verarbeite Profil: {base}")
            
            h_points = self.read_profile_data(h_file, 'horizontal')
            v_points = self.read_profile_data(v_file, 'vertical')
            
            if h_points and v_points:
                self.profiles[base] = {
                    'horizontal': h_points,
                    'vertical': v_points
                }
                print(f"✅ Profil {base} komplett geladen")
            else:
                print(f"❌ Profil {base} unvollständig")
        
        print(f"\n📊 ZUSAMMENFASSUNG:")
        print(f"Geladene Profile: {len(self.profiles)}")
        for name, data in self.profiles.items():
            print(f"  {name}: {len(data['horizontal'])}H + {len(data['vertical'])}V Punkte")
        
        return len(self.profiles) > 0
    
    def print_profile_analysis(self):
        """Gibt detaillierte Profilanalyse aus"""
        if not self.profiles:
            print("❌ Keine Profile geladen!")
            return
        
        print(f"\n{'='*80}")
        print(f"HE4-S3-82-PL KORREKTE PROFIL-ANALYSE")
        print(f"{'='*80}")
        
        for profile_name, data in self.profiles.items():
            print(f"\n🔍 PROFIL: {profile_name}")
            print("-" * 50)
            
            h_points = data['horizontal']
            v_points = data['vertical']
            
            print(f"Horizontale Punkte: {len(h_points)}")
            print(f"Vertikale Punkte: {len(v_points)}")
            
            # Horizontales Profil
            if h_points:
                print(f"\n📊 HORIZONTALES PROFIL:")
                print(f"Station-Bereich: {h_points[0].station:.3f} bis {h_points[-1].station:.3f}")
                h_deviations = [p.h_deviation for p in h_points]
                print(f"Horizontale Abweichung: {min(h_deviations):.6f} bis {max(h_deviations):.6f}")
                print(f"Max. Abweichung: {max(abs(min(h_deviations)), abs(max(h_deviations))):.6f}")
                
                # Zeige erste und letzte Punkte
                print(f"Erste 3 Punkte:")
                for i, p in enumerate(h_points[:3]):
                    print(f"  {i+1}: {p}")
                print(f"Letzte 3 Punkte:")
                for i, p in enumerate(h_points[-3:]):
                    print(f"  {len(h_points)-2+i}: {p}")
            
            # Vertikales Profil  
            if v_points:
                print(f"\n📊 VERTIKALES PROFIL:")
                print(f"Station-Bereich: {v_points[0].station:.3f} bis {v_points[-1].station:.3f}")
                v_deviations = [p.v_deviation for p in v_points]
                print(f"Vertikale Abweichung: {min(v_deviations):.6f} bis {max(v_deviations):.6f}")
                print(f"Max. Abweichung: {max(abs(min(v_deviations)), abs(max(v_deviations))):.6f}")
                
                # Zeige erste und letzte Punkte
                print(f"Erste 3 Punkte:")
                for i, p in enumerate(v_points[:3]):
                    print(f"  {i+1}: {p}")
                print(f"Letzte 3 Punkte:")
                for i, p in enumerate(v_points[-3:]):
                    print(f"  {len(v_points)-2+i}: {p}")
    
    def create_correct_visualization(self):
        """Erstellt korrekte Visualisierung der HE4-Profile"""
        if not self.profiles:
            print("❌ Keine Profile für Visualisierung!")
            return
        
        # Berechne Anzahl Subplots
        n_profiles = len(self.profiles)
        cols = min(3, n_profiles)
        rows = (n_profiles + cols - 1) // cols
        
        fig, axes = plt.subplots(rows, cols, figsize=(20, 6*rows))
        if n_profiles == 1:
            axes = [axes]
        elif rows == 1:
            axes = axes if n_profiles > 1 else [axes]
        else:
            axes = axes.flatten()
        
        fig.suptitle('HE4-S3-82-PL Profile - KORREKTE Darstellung', fontsize=16, fontweight='bold')
        
        for i, (profile_name, data) in enumerate(self.profiles.items()):
            ax = axes[i]
            
            h_points = data['horizontal']
            v_points = data['vertical']
            
            # Horizontales Profil (rote Linie)
            if h_points:
                stations_h = [p.station for p in h_points]
                deviations_h = [p.h_deviation for p in h_points]
                ax.plot(stations_h, deviations_h, 'r-o', linewidth=2, markersize=3, 
                       label=f'Horizontal ({len(h_points)} Punkte)', alpha=0.8)
            
            # Vertikales Profil (blaue Linie)
            if v_points:
                stations_v = [p.station for p in v_points]
                deviations_v = [p.v_deviation for p in v_points]
                ax.plot(stations_v, deviations_v, 'b-s', linewidth=2, markersize=3, 
                       label=f'Vertikal ({len(v_points)} Punkte)', alpha=0.8)
            
            ax.set_xlabel('Station (m)')
            ax.set_ylabel('Abweichung (m)')
            ax.set_title(f'{profile_name}\n(H+V Profile)')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            # Nulllinie
            ax.axhline(y=0, color='black', linestyle='--', alpha=0.5)
        
        # Leere Subplots ausblenden
        for j in range(n_profiles, len(axes)):
            axes[j].set_visible(False)
        
        plt.tight_layout()
        plt.show()

def main():
    print("HE4-S3-82-PL KORREKTE Profil-Analyse")
    print("=" * 50)
    
    analyzer = HE4CorrectAnalyzer()
    
    if analyzer.load_all_profiles():
        analyzer.print_profile_analysis()
        analyzer.create_correct_visualization()
    else:
        print("❌ Keine gültigen HE4-Profile gefunden!")

if __name__ == "__main__":
    main()
