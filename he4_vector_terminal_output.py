#!/usr/bin/env python3
"""
HE4 Vector Terminal Output Demo
==============================
Reads HE4 profile data and outputs detailed vector information to terminal for validation.
"""

import pandas as pd
import numpy as np
import os
from pathlib import Path

class Vector3D:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
    
    def __repr__(self):
        return f"Vector3D({self.x}, {self.y}, {self.z})"
    
    def magnitude(self):
        return np.sqrt(self.x**2 + self.y**2 + self.z**2)

def read_he4_profile_data(filepath):
    """Read HE4 Excel profile data and return as vectors"""
    try:
        # Try to read Excel file
        df = pd.read_excel(filepath)
        
        print(f"📁 Datei gelesen: {Path(filepath).name}")
        print(f"📊 DataFrame Shape: {df.shape}")
        print(f"📋 Spalten: {list(df.columns)}")
        print(f"📈 Datentypen:\n{df.dtypes}")
        print()
        
        # Show first few rows
        print("🔍 ERSTE 10 ZEILEN DER ROHDATEN:")
        print("-" * 80)
        print(df.head(10).to_string())
        print()
        
        # Try to identify coordinate columns
        vectors = []
        potential_coord_cols = []
        
        for col in df.columns:
            if any(coord in str(col).lower() for coord in ['x', 'y', 'z', 'coord', 'punkt', 'station']):
                potential_coord_cols.append(col)
        
        print(f"🎯 POTENTIELLE KOORDINATEN-SPALTEN: {potential_coord_cols}")
        print()
        
        # Try different strategies to extract coordinates
        if len(df.columns) >= 3:
            # Strategy 1: Assume first 3 numeric columns are X, Y, Z
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            
            if len(numeric_cols) >= 3:
                x_col, y_col, z_col = numeric_cols[:3]
                print(f"📍 VERWENDETE SPALTEN: X={x_col}, Y={y_col}, Z={z_col}")
                
                for idx, row in df.iterrows():
                    try:
                        x = float(row[x_col])
                        y = float(row[y_col]) 
                        z = float(row[z_col])
                        
                        # Skip invalid/empty coordinates
                        if not (np.isnan(x) or np.isnan(y) or np.isnan(z)):
                            vectors.append(Vector3D(x, y, z))
                    except (ValueError, TypeError):
                        continue
        
        return vectors, df
        
    except Exception as e:
        print(f"❌ Fehler beim Lesen der Datei {filepath}: {e}")
        return [], None

def analyze_he4_vectors_in_terminal():
    """Analyze HE4 vectors and output everything to terminal"""
    
    # Get list of HE4 files
    he4_files = [f for f in os.listdir('.') if f.startswith('HE4-S3-82-PL-') and f.endswith('.xlsx')]
    
    if not he4_files:
        print("❌ Keine HE4-S3-82-PL Excel-Dateien gefunden!")
        return
    
    print("🔌 HE4-S3-82-PL VECTOR ANALYSIS - TERMINAL OUTPUT")
    print("="*80)
    print(f"Gefundene HE4-Dateien: {len(he4_files)}")
    for f in sorted(he4_files):
        size_kb = os.path.getsize(f) // 1024
        print(f"  📄 {f} ({size_kb} KB)")
    
    print("\n" + "="*80)
    
    # Analyze first few files in detail
    files_to_analyze = sorted(he4_files)[:3]  # First 3 files for demo
    
    for i, filename in enumerate(files_to_analyze):
        print(f"\n🔍 ANALYSE {i+1}/{len(files_to_analyze)}: {filename}")
        print("="*80)
        
        vectors, raw_df = read_he4_profile_data(filename)
        
        if vectors:
            print(f"✅ {len(vectors)} VEKTOREN ERFOLGREICH EXTRAHIERT")
            print("-" * 60)
            
            # Output all vectors to terminal
            for j, vector in enumerate(vectors):
                mag = vector.magnitude()
                print(f"Vector {j+1:3d}: ({vector.x:10.4f}, {vector.y:10.4f}, {vector.z:10.4f}) | Magnitude: {mag:10.4f}")
            
            # Statistics
            if len(vectors) > 0:
                magnitudes = [v.magnitude() for v in vectors]
                x_coords = [v.x for v in vectors]
                y_coords = [v.y for v in vectors]
                z_coords = [v.z for v in vectors]
                
                print(f"\n📊 STATISTIKEN:")
                print("-" * 30)
                print(f"Anzahl Vektoren: {len(vectors)}")
                print(f"Durchschnittliche Magnitude: {np.mean(magnitudes):10.4f}")
                print(f"Minimale Magnitude: {min(magnitudes):10.4f}")
                print(f"Maximale Magnitude: {max(magnitudes):10.4f}")
                print(f"Standardabweichung: {np.std(magnitudes):10.4f}")
                
                print(f"\n📐 KOORDINATENBEREICHE:")
                print("-" * 30)
                print(f"X: {min(x_coords):10.4f} bis {max(x_coords):10.4f} (Spanne: {max(x_coords)-min(x_coords):10.4f})")
                print(f"Y: {min(y_coords):10.4f} bis {max(y_coords):10.4f} (Spanne: {max(y_coords)-min(y_coords):10.4f})")
                print(f"Z: {min(z_coords):10.4f} bis {max(z_coords):10.4f} (Spanne: {max(z_coords)-min(z_coords):10.4f})")
                
                # Segment analysis for cable path
                if len(vectors) > 1:
                    print(f"\n🔗 SEGMENT-ANALYSE:")
                    print("-" * 30)
                    total_length = 0
                    
                    for k in range(len(vectors) - 1):
                        v1 = vectors[k]
                        v2 = vectors[k + 1]
                        segment_length = np.sqrt((v2.x - v1.x)**2 + (v2.y - v1.y)**2 + (v2.z - v1.z)**2)
                        total_length += segment_length
                        direction = Vector3D(v2.x - v1.x, v2.y - v1.y, v2.z - v1.z)
                        print(f"Segment {k+1:2d}→{k+2:2d}: Länge={segment_length:8.4f} | Richtung=({direction.x:6.2f}, {direction.y:6.2f}, {direction.z:6.2f})")
                    
                    print(f"\n🎯 KABELVERLAUF-ZUSAMMENFASSUNG:")
                    print("-" * 35)
                    print(f"Gesamtlänge des Kabels: {total_length:10.4f}")
                    print(f"Durchschnittliche Segmentlänge: {total_length/(len(vectors)-1):10.4f}")
                    
                    # Direct distance start to end
                    start_to_end_distance = np.sqrt(
                        (vectors[-1].x - vectors[0].x)**2 + 
                        (vectors[-1].y - vectors[0].y)**2 + 
                        (vectors[-1].z - vectors[0].z)**2
                    )
                    print(f"Direkte Entfernung Start→End: {start_to_end_distance:10.4f}")
                    if start_to_end_distance > 0:
                        print(f"Kabellänge/Direkte Entfernung: {total_length/start_to_end_distance:10.4f}")
                
                print(f"\n🏁 START- UND ENDPUNKTE:")
                print("-" * 30)
                print(f"START: ({vectors[0].x:10.4f}, {vectors[0].y:10.4f}, {vectors[0].z:10.4f})")
                print(f"END:   ({vectors[-1].x:10.4f}, {vectors[-1].y:10.4f}, {vectors[-1].z:10.4f})")
        
        else:
            print("❌ KEINE VEKTOREN GEFUNDEN - Möglicherweise unerwartetes Datenformat")
        
        print("\n" + "="*80)
    
    print(f"\n✅ ANALYSE ABGESCHLOSSEN - {len(files_to_analyze)} Dateien analysiert")
    print("="*80)

if __name__ == "__main__":
    analyze_he4_vectors_in_terminal()
