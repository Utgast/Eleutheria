#!/usr/bin/env python3
"""
HE4 Direct Visualization Tool
Direct visualization of HE4-S3-82-PL profile data from Excel files
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import os
import glob
from pathlib import Path
import sys

class Vector3D:
    def __init__(self, x, y, z):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)
    
    def magnitude(self):
        return np.sqrt(self.x**2 + self.y**2 + self.z**2)
    
    def distance_to(self, other):
        return np.sqrt((self.x - other.x)**2 + (self.y - other.y)**2 + (self.z - other.z)**2)
    
    def __str__(self):
        return f"({self.x:.6f}, {self.y:.6f}, {self.z:.6f})"
    
    def __repr__(self):
        return self.__str__()

class HE4DirectVisualizer:
    def __init__(self, data_directory=None):
        if data_directory is None:
            data_directory = os.getcwd()
        self.data_directory = Path(data_directory)
        self.horizontal_vectors = []
        self.vertical_vectors = []
        self.file_pairs = []
        
    def find_he4_files(self):
        """Find all HE4-S3-82-PL Excel files"""
        pattern = "HE4-S3-82-PL-*.xlsx"
        files = list(self.data_directory.glob(pattern))
        
        print(f"\n=== HE4 FILE SEARCH ===")
        print(f"Searching in: {self.data_directory}")
        print(f"Pattern: {pattern}")
        print(f"Found {len(files)} files:")
        
        horizontal_files = {}
        vertical_files = {}
        
        for file in files:
            filename = file.name
            if '_horizontal.xlsx' in filename:
                base = filename.replace('_horizontal.xlsx', '')
                horizontal_files[base] = file
                print(f"  H: {filename}")
            elif '_vertical.xlsx' in filename:
                base = filename.replace('_vertical.xlsx', '')
                vertical_files[base] = file
                print(f"  V: {filename}")
        
        # Find pairs
        common_bases = set(horizontal_files.keys()) & set(vertical_files.keys())
        self.file_pairs = [(horizontal_files[base], vertical_files[base]) for base in sorted(common_bases)]
        
        print(f"\nFound {len(self.file_pairs)} complete pairs:")
        for h_file, v_file in self.file_pairs:
            print(f"  Pair: {h_file.stem} + {v_file.stem}")
        
        return len(self.file_pairs) > 0
    
    def read_excel_vectors(self, file_path):
        """Read vectors from Excel file"""
        try:
            df = pd.read_excel(file_path)
            vectors = []
            
            # Look for coordinate columns
            coord_columns = []
            for col in df.columns:
                if any(coord in str(col).lower() for coord in ['x', 'y', 'z', 'coordinate', 'point']):
                    coord_columns.append(col)
            
            print(f"\nReading: {file_path.name}")
            print(f"Shape: {df.shape}")
            print(f"Columns: {list(df.columns)}")
            print(f"Coordinate columns found: {coord_columns}")
            
            # Try different approaches to extract coordinates
            if len(df.columns) >= 3:
                # Assume first 3 numeric columns are X, Y, Z
                numeric_cols = df.select_dtypes(include=[np.number]).columns[:3]
                if len(numeric_cols) >= 3:
                    for idx, row in df.iterrows():
                        try:
                            x = float(row[numeric_cols[0]])
                            y = float(row[numeric_cols[1]])
                            z = float(row[numeric_cols[2]])
                            vectors.append(Vector3D(x, y, z))
                        except (ValueError, TypeError):
                            continue
            
            print(f"Extracted {len(vectors)} vectors")
            if vectors:
                print(f"First vector: {vectors[0]}")
                print(f"Last vector: {vectors[-1]}")
            
            return vectors
            
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return []
    
    def load_all_vectors(self):
        """Load all vectors from HE4 files"""
        if not self.find_he4_files():
            print("No HE4 file pairs found!")
            return False
        
        print(f"\n=== LOADING VECTORS ===")
        
        all_horizontal = []
        all_vertical = []
        
        for h_file, v_file in self.file_pairs:
            h_vectors = self.read_excel_vectors(h_file)
            v_vectors = self.read_excel_vectors(v_file)
            
            all_horizontal.extend(h_vectors)
            all_vertical.extend(v_vectors)
        
        self.horizontal_vectors = all_horizontal
        self.vertical_vectors = all_vertical
        
        print(f"\nTOTAL LOADED:")
        print(f"Horizontal vectors: {len(self.horizontal_vectors)}")
        print(f"Vertical vectors: {len(self.vertical_vectors)}")
        
        return len(self.horizontal_vectors) > 0 or len(self.vertical_vectors) > 0
    
    def print_vector_data(self):
        """Print detailed vector data to terminal"""
        print(f"\n{'='*60}")
        print(f"HE4-S3-82-PL PROFILE VECTOR DATA")
        print(f"{'='*60}")
        
        if self.horizontal_vectors:
            print(f"\nHORIZONTAL PROFILE VECTORS ({len(self.horizontal_vectors)} points):")
            print(f"{'Index':<6} {'X':<12} {'Y':<12} {'Z':<12} {'Magnitude':<12}")
            print("-" * 60)
            
            total_length = 0
            for i, vector in enumerate(self.horizontal_vectors):
                if i > 0:
                    segment_length = vector.distance_to(self.horizontal_vectors[i-1])
                    total_length += segment_length
                
                print(f"{i:<6} {vector.x:<12.6f} {vector.y:<12.6f} {vector.z:<12.6f} {vector.magnitude():<12.6f}")
                
                if i >= 10 and len(self.horizontal_vectors) > 20:
                    print("...")
                    break
            
            if len(self.horizontal_vectors) > 20:
                last_vector = self.horizontal_vectors[-1]
                print(f"{len(self.horizontal_vectors)-1:<6} {last_vector.x:<12.6f} {last_vector.y:<12.6f} {last_vector.z:<12.6f} {last_vector.magnitude():<12.6f}")
            
            print(f"\nHorizontal path total length: {total_length:.6f}")
        
        if self.vertical_vectors:
            print(f"\nVERTICAL PROFILE VECTORS ({len(self.vertical_vectors)} points):")
            print(f"{'Index':<6} {'X':<12} {'Y':<12} {'Z':<12} {'Magnitude':<12}")
            print("-" * 60)
            
            total_length = 0
            for i, vector in enumerate(self.vertical_vectors):
                if i > 0:
                    segment_length = vector.distance_to(self.vertical_vectors[i-1])
                    total_length += segment_length
                
                print(f"{i:<6} {vector.x:<12.6f} {vector.y:<12.6f} {vector.z:<12.6f} {vector.magnitude():<12.6f}")
                
                if i >= 10 and len(self.vertical_vectors) > 20:
                    print("...")
                    break
            
            if len(self.vertical_vectors) > 20:
                last_vector = self.vertical_vectors[-1]
                print(f"{len(self.vertical_vectors)-1:<6} {last_vector.x:<12.6f} {last_vector.y:<12.6f} {last_vector.z:<12.6f} {last_vector.magnitude():<12.6f}")
            
            print(f"\nVertical path total length: {total_length:.6f}")
        
        # Statistics
        if self.horizontal_vectors or self.vertical_vectors:
            print(f"\n{'='*60}")
            print(f"STATISTICAL ANALYSIS")
            print(f"{'='*60}")
            
            all_vectors = self.horizontal_vectors + self.vertical_vectors
            if all_vectors:
                x_coords = [v.x for v in all_vectors]
                y_coords = [v.y for v in all_vectors]
                z_coords = [v.z for v in all_vectors]
                
                print(f"Total vectors: {len(all_vectors)}")
                print(f"X range: {min(x_coords):.6f} to {max(x_coords):.6f}")
                print(f"Y range: {min(y_coords):.6f} to {max(y_coords):.6f}")
                print(f"Z range: {min(z_coords):.6f} to {max(z_coords):.6f}")
                print(f"Average magnitude: {np.mean([v.magnitude() for v in all_vectors]):.6f}")
    
    def create_visualization(self):
        """Create comprehensive 3D visualization"""
        if not self.horizontal_vectors and not self.vertical_vectors:
            print("No vectors to visualize!")
            return
        
        fig = plt.figure(figsize=(20, 12))
        fig.suptitle('HE4-S3-82-PL Profile Analysis - REAL DATA', fontsize=16, fontweight='bold')
        
        # 3D Plot
        ax1 = fig.add_subplot(231, projection='3d')
        
        if self.horizontal_vectors:
            h_x = [v.x for v in self.horizontal_vectors]
            h_y = [v.y for v in self.horizontal_vectors]
            h_z = [v.z for v in self.horizontal_vectors]
            ax1.plot(h_x, h_y, h_z, 'r-o', markersize=3, linewidth=2, label=f'Horizontal ({len(self.horizontal_vectors)} pts)')
        
        if self.vertical_vectors:
            v_x = [v.x for v in self.vertical_vectors]
            v_y = [v.y for v in self.vertical_vectors]
            v_z = [v.z for v in self.vertical_vectors]
            ax1.plot(v_x, v_y, v_z, 'b-s', markersize=3, linewidth=2, label=f'Vertical ({len(self.vertical_vectors)} pts)')
        
        ax1.set_xlabel('X')
        ax1.set_ylabel('Y')
        ax1.set_zlabel('Z')
        ax1.set_title('3D Profile View')
        ax1.legend()
        ax1.grid(True)
        
        # XY Projection
        ax2 = fig.add_subplot(232)
        if self.horizontal_vectors:
            ax2.plot(h_x, h_y, 'r-o', markersize=3, linewidth=2, label='Horizontal')
        if self.vertical_vectors:
            ax2.plot(v_x, v_y, 'b-s', markersize=3, linewidth=2, label='Vertical')
        ax2.set_xlabel('X')
        ax2.set_ylabel('Y')
        ax2.set_title('XY Projection (Top View)')
        ax2.legend()
        ax2.grid(True)
        ax2.axis('equal')
        
        # XZ Projection
        ax3 = fig.add_subplot(233)
        if self.horizontal_vectors:
            ax3.plot(h_x, h_z, 'r-o', markersize=3, linewidth=2, label='Horizontal')
        if self.vertical_vectors:
            ax3.plot(v_x, v_z, 'b-s', markersize=3, linewidth=2, label='Vertical')
        ax3.set_xlabel('X')
        ax3.set_ylabel('Z')
        ax3.set_title('XZ Projection (Side View)')
        ax3.legend()
        ax3.grid(True)
        
        # YZ Projection
        ax4 = fig.add_subplot(234)
        if self.horizontal_vectors:
            ax4.plot(h_y, h_z, 'r-o', markersize=3, linewidth=2, label='Horizontal')
        if self.vertical_vectors:
            ax4.plot(v_y, v_z, 'b-s', markersize=3, linewidth=2, label='Vertical')
        ax4.set_xlabel('Y')
        ax4.set_ylabel('Z')
        ax4.set_title('YZ Projection (Front View)')
        ax4.legend()
        ax4.grid(True)
        
        # Profile Comparison
        ax5 = fig.add_subplot(235)
        all_vectors = self.horizontal_vectors + self.vertical_vectors
        if all_vectors:
            magnitudes = [v.magnitude() for v in all_vectors]
            ax5.plot(range(len(self.horizontal_vectors)), [v.magnitude() for v in self.horizontal_vectors], 'r-o', label='Horizontal Magnitude')
            if self.vertical_vectors:
                ax5.plot(range(len(self.horizontal_vectors), len(all_vectors)), [v.magnitude() for v in self.vertical_vectors], 'b-s', label='Vertical Magnitude')
        ax5.set_xlabel('Point Index')
        ax5.set_ylabel('Vector Magnitude')
        ax5.set_title('Vector Magnitude Analysis')
        ax5.legend()
        ax5.grid(True)
        
        # Statistics
        ax6 = fig.add_subplot(236)
        ax6.axis('off')
        
        stats_text = f"HE4-S3-82-PL PROFILE STATISTICS\n\n"
        stats_text += f"Horizontal vectors: {len(self.horizontal_vectors)}\n"
        stats_text += f"Vertical vectors: {len(self.vertical_vectors)}\n"
        stats_text += f"Total points: {len(self.horizontal_vectors) + len(self.vertical_vectors)}\n\n"
        
        if all_vectors:
            x_coords = [v.x for v in all_vectors]
            y_coords = [v.y for v in all_vectors]
            z_coords = [v.z for v in all_vectors]
            
            stats_text += f"X range: {min(x_coords):.3f} to {max(x_coords):.3f}\n"
            stats_text += f"Y range: {min(y_coords):.3f} to {max(y_coords):.3f}\n"
            stats_text += f"Z range: {min(z_coords):.3f} to {max(z_coords):.3f}\n\n"
            
            if self.horizontal_vectors:
                h_length = sum(self.horizontal_vectors[i].distance_to(self.horizontal_vectors[i-1]) 
                              for i in range(1, len(self.horizontal_vectors)))
                stats_text += f"Horizontal path length: {h_length:.3f}\n"
            
            if self.vertical_vectors:
                v_length = sum(self.vertical_vectors[i].distance_to(self.vertical_vectors[i-1]) 
                              for i in range(1, len(self.vertical_vectors)))
                stats_text += f"Vertical path length: {v_length:.3f}\n"
        
        ax6.text(0.1, 0.9, stats_text, transform=ax6.transAxes, fontsize=10, 
                verticalalignment='top', fontfamily='monospace')
        
        plt.tight_layout()
        plt.show()

def main():
    print("HE4-S3-82-PL Direct Visualization Tool")
    print("=" * 50)
    
    visualizer = HE4DirectVisualizer()
    
    if visualizer.load_all_vectors():
        visualizer.print_vector_data()
        visualizer.create_visualization()
    else:
        print("No HE4 profile data found!")
        print("\nSearching for files...")
        files = list(Path(".").glob("*.xlsx"))
        print(f"Excel files in directory: {len(files)}")
        for file in files[:10]:
            print(f"  {file}")
        if len(files) > 10:
            print(f"  ... and {len(files)-10} more")

if __name__ == "__main__":
    main()
