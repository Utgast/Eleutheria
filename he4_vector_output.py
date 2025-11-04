#!/usr/bin/env python3
"""
HE4 Profile Vector Terminal Output
=================================
Reads HE4-S3-82-PL Excel profile data and outputs detailed vector information to terminal.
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
        return f"Vector3D({self.x:.4f}, {self.y:.4f}, {self.z:.4f})"
    
    def magnitude(self):
        return np.sqrt(self.x**2 + self.y**2 + self.z**2)

def analyze_he4_profile_with_terminal_output(filename):
    """Analyze one HE4 profile file and output all vector data to terminal"""
    
    print(f"🔍 ANALYZING: {filename}")
    print("="*80)
    
    try:
        # Read Excel file
        df = pd.read_excel(filename)
        
        print(f"📊 DATA INFO:")
        print(f"  Shape: {df.shape}")
        print(f"  Columns: {list(df.columns)}")
        print()
        
        # Extract vectors using X, Y, Z coordinates
        vectors = []
        stations = []
        
        for idx, row in df.iterrows():
            try:
                station = row['Station']
                x = row['X_Coordinate']
                y = row['Y_Coordinate'] 
                z = row['Z_Coordinate']
                
                # Skip invalid coordinates
                if not (pd.isna(x) or pd.isna(y) or pd.isna(z)):
                    vectors.append(Vector3D(x, y, z))
                    stations.append(station)
            except Exception as e:
                continue
        
        print(f"✅ EXTRACTED {len(vectors)} VECTORS FROM {len(df)} ROWS")
        print("-"*80)
        
        # Output ALL vectors to terminal
        print("📍 ALL VECTORS (Station, X, Y, Z, Magnitude):")
        print("-"*80)
        for i, (station, vector) in enumerate(zip(stations, vectors)):
            mag = vector.magnitude()
            print(f"Point {i+1:3d} | Station {station:8.4f} | ({vector.x:10.6f}, {vector.y:10.6f}, {vector.z:10.6f}) | Mag: {mag:10.6f}")
        
        if len(vectors) > 0:
            # Calculate statistics
            x_coords = [v.x for v in vectors]
            y_coords = [v.y for v in vectors]
            z_coords = [v.z for v in vectors]
            magnitudes = [v.magnitude() for v in vectors]
            
            print(f"\\n📊 STATISTICS:")
            print("-"*40)
            print(f"Total Points: {len(vectors)}")
            print(f"Station Range: {min(stations):.4f} to {max(stations):.4f}")
            print(f"X Range: {min(x_coords):10.6f} to {max(x_coords):10.6f} (Span: {max(x_coords)-min(x_coords):10.6f})")
            print(f"Y Range: {min(y_coords):10.6f} to {max(y_coords):10.6f} (Span: {max(y_coords)-min(y_coords):10.6f})")
            print(f"Z Range: {min(z_coords):10.6f} to {max(z_coords):10.6f} (Span: {max(z_coords)-min(z_coords):10.6f})")
            print(f"Magnitude Range: {min(magnitudes):10.6f} to {max(magnitudes):10.6f}")
            print(f"Average Magnitude: {np.mean(magnitudes):10.6f}")
            print(f"Std Dev Magnitude: {np.std(magnitudes):10.6f}")
            
            # Segment analysis
            if len(vectors) > 1:
                print(f"\\n🔗 SEGMENT ANALYSIS:")
                print("-"*50)
                total_path_length = 0
                
                for i in range(len(vectors) - 1):
                    v1 = vectors[i]
                    v2 = vectors[i + 1]
                    segment_length = np.sqrt((v2.x - v1.x)**2 + (v2.y - v1.y)**2 + (v2.z - v1.z)**2)
                    total_path_length += segment_length
                    
                    dx, dy, dz = v2.x - v1.x, v2.y - v1.y, v2.z - v1.z
                    station_diff = stations[i+1] - stations[i]
                    
                    print(f"Segment {i+1:2d}→{i+2:2d}: Length={segment_length:8.6f} | Station Δ={station_diff:8.4f} | Direction=({dx:7.4f}, {dy:7.4f}, {dz:7.4f})")
                
                # Path summary
                direct_distance = np.sqrt(
                    (vectors[-1].x - vectors[0].x)**2 + 
                    (vectors[-1].y - vectors[0].y)**2 + 
                    (vectors[-1].z - vectors[0].z)**2
                )
                
                print(f"\\n🎯 PATH SUMMARY:")
                print("-"*30)
                print(f"Total Path Length: {total_path_length:10.6f}")
                print(f"Direct Distance: {direct_distance:10.6f}")
                print(f"Path/Direct Ratio: {total_path_length/direct_distance:10.6f}" if direct_distance > 0 else "Path/Direct Ratio: N/A")
                print(f"Average Segment Length: {total_path_length/(len(vectors)-1):10.6f}")
                
                # Start and end points
                print(f"\\n🏁 ENDPOINTS:")
                print("-"*20)
                print(f"START: Station {stations[0]:8.4f} → ({vectors[0].x:10.6f}, {vectors[0].y:10.6f}, {vectors[0].z:10.6f})")
                print(f"END:   Station {stations[-1]:8.4f} → ({vectors[-1].x:10.6f}, {vectors[-1].y:10.6f}, {vectors[-1].z:10.6f})")
        
        # Show additional profile data
        if 'Profile_Height' in df.columns:
            heights = df['Profile_Height'].dropna()
            if len(heights) > 0:
                print(f"\\n📏 PROFILE HEIGHT DATA:")
                print("-"*30)
                print(f"Height Range: {heights.min():10.6f} to {heights.max():10.6f}")
                print(f"Average Height: {heights.mean():10.6f}")
        
        if 'Slope' in df.columns:
            slopes = df['Slope'].dropna()
            if len(slopes) > 0:
                print(f"\\n📐 SLOPE DATA:")
                print("-"*20)
                print(f"Slope Range: {slopes.min():10.6f} to {slopes.max():10.6f}")
                print(f"Average Slope: {slopes.mean():10.6f}")
        
        if 'Quality_Index' in df.columns:
            quality = df['Quality_Index'].dropna()
            if len(quality) > 0:
                print(f"\\n⭐ QUALITY INDEX:")
                print("-"*20)
                print(f"Quality Range: {quality.min():10.6f} to {quality.max():10.6f}")
                print(f"Average Quality: {quality.mean():10.6f}")
        
        print("="*80)
        return vectors, df
        
    except Exception as e:
        print(f"❌ ERROR reading {filename}: {e}")
        import traceback
        traceback.print_exc()
        return [], None

def main():
    """Main function to analyze HE4 profiles"""
    
    print("🔌 HE4-S3-82-PL PROFILE VECTOR ANALYSIS")
    print("="*80)
    
    # Get HE4 files
    he4_files = [f for f in os.listdir('.') if f.startswith('HE4-S3-82-PL-') and f.endswith('.xlsx')]
    
    if not he4_files:
        print("❌ No HE4 Excel files found!")
        return
    
    print(f"Found {len(he4_files)} HE4 profile files:")
    for f in sorted(he4_files):
        size_kb = os.path.getsize(f) // 1024
        print(f"  📄 {f} ({size_kb} KB)")
    
    print("\\n" + "="*80)
    
    # Analyze first 2 files in detail (horizontal and vertical pair)
    files_to_analyze = [
        'HE4-S3-82-PL-024-045_horizontal.xlsx',
        'HE4-S3-82-PL-024-045_vertical.xlsx'
    ]
    
    all_results = {}
    
    for filename in files_to_analyze:
        if filename in he4_files:
            print(f"\\n")
            vectors, df = analyze_he4_profile_with_terminal_output(filename)
            all_results[filename] = {'vectors': vectors, 'dataframe': df}
        else:
            print(f"❌ File {filename} not found")
    
    # Compare horizontal vs vertical if both exist
    if len(all_results) == 2:
        filenames = list(all_results.keys())
        h_file, v_file = filenames[0], filenames[1]
        h_vectors = all_results[h_file]['vectors']
        v_vectors = all_results[v_file]['vectors']
        
        print(f"\\n🔄 COMPARISON: {Path(h_file).stem} vs {Path(v_file).stem}")
        print("="*80)
        print(f"Horizontal vectors: {len(h_vectors)}")
        print(f"Vertical vectors: {len(v_vectors)}")
        
        if len(h_vectors) > 0 and len(v_vectors) > 0:
            h_total_length = sum(
                np.sqrt((h_vectors[i+1].x - h_vectors[i].x)**2 + 
                       (h_vectors[i+1].y - h_vectors[i].y)**2 + 
                       (h_vectors[i+1].z - h_vectors[i].z)**2)
                for i in range(len(h_vectors) - 1)
            ) if len(h_vectors) > 1 else 0
            
            v_total_length = sum(
                np.sqrt((v_vectors[i+1].x - v_vectors[i].x)**2 + 
                       (v_vectors[i+1].y - v_vectors[i].y)**2 + 
                       (v_vectors[i+1].z - v_vectors[i].z)**2)
                for i in range(len(v_vectors) - 1)
            ) if len(v_vectors) > 1 else 0
            
            print(f"Horizontal path length: {h_total_length:10.6f}")
            print(f"Vertical path length: {v_total_length:10.6f}")
            print(f"Length difference: {abs(h_total_length - v_total_length):10.6f}")
    
    print(f"\\n✅ ANALYSIS COMPLETE - {len(all_results)} files processed")
    print("="*80)

if __name__ == "__main__":
    main()
