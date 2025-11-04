"""
Test Script für Raumvektor-Visualisierung aus Dateien
====================================================
"""

from geometry_file_reader import GeometryFileReader
from vector_file_visualizer import Vector3D
import numpy as np

def test_file_reading():
    """Teste das Lesen verschiedener Dateiformate"""
    print("Teste Geometriedatei-Leser...")
    print("=" * 40)
    
    reader = GeometryFileReader()
    test_files = [
        'sample_vectors.csv',
        'sample_vectors.json',
        'sample_vectors.txt',
        'sample_tetrahedron.obj'
    ]
    
    for filename in test_files:
        try:
            print(f"\nLese Datei: {filename}")
            result = reader.read_file(filename)
            
            print(f"Format: {result['format'].upper()}")
            print(f"Anzahl Raumvektoren: {len(result['vectors_3d'])}")
            
            print("Raumvektoren:")
            for i, vector in enumerate(result['vectors_3d']):
                print(f"  V{i+1}: {vector} (Magnitude: {vector.magnitude():.3f})")
                
        except Exception as e:
            print(f"Fehler bei {filename}: {e}")

def analyze_vectors_from_file(filename):
    """Analysiere Vektoren aus einer Datei"""
    print(f"\nAnalyse der Raumvektoren aus {filename}")
    print("=" * 50)
    
    reader = GeometryFileReader()
    try:
        result = reader.read_file(filename)
        vectors = result['vectors_3d']
        
        if not vectors:
            print("Keine Vektoren gefunden.")
            return
            
        print(f"Anzahl Raumvektoren: {len(vectors)}")
        
        # Statistiken berechnen
        magnitudes = [v.magnitude() for v in vectors]
        x_coords = [v.x for v in vectors]
        y_coords = [v.y for v in vectors]
        z_coords = [v.z for v in vectors]
        
        print(f"\nMagnitude-Statistiken:")
        print(f"  Durchschnitt: {np.mean(magnitudes):.3f}")
        print(f"  Minimum: {np.min(magnitudes):.3f}")
        print(f"  Maximum: {np.max(magnitudes):.3f}")
        print(f"  Standardabweichung: {np.std(magnitudes):.3f}")
        
        print(f"\nKoordinaten-Bereiche:")
        print(f"  X: {np.min(x_coords):.3f} bis {np.max(x_coords):.3f}")
        print(f"  Y: {np.min(y_coords):.3f} bis {np.max(y_coords):.3f}")
        print(f"  Z: {np.min(z_coords):.3f} bis {np.max(z_coords):.3f}")
        
        # Schwerpunkt berechnen
        centroid_x = np.mean(x_coords)
        centroid_y = np.mean(y_coords)
        centroid_z = np.mean(z_coords)
        
        print(f"\nSchwerpunkt der Raumvektoren:")
        print(f"  Schwerpunkt: ({centroid_x:.3f}, {centroid_y:.3f}, {centroid_z:.3f})")
        
        # Paarweise Winkelanalyse
        if len(vectors) > 1:
            print(f"\nWinkelanalyse zwischen Raumvektoren:")
            for i in range(len(vectors)):
                for j in range(i + 1, len(vectors)):
                    v1, v2 = vectors[i], vectors[j]
                    
                    # Skalarprodukt und Winkel
                    dot_product = v1.x*v2.x + v1.y*v2.y + v1.z*v2.z
                    mag1, mag2 = v1.magnitude(), v2.magnitude()
                    
                    if mag1 > 0 and mag2 > 0:
                        cos_angle = dot_product / (mag1 * mag2)
                        cos_angle = max(-1, min(1, cos_angle))
                        angle_deg = np.degrees(np.arccos(cos_angle))
                        
                        print(f"  V{i+1} ↔ V{j+1}: {angle_deg:.1f}°")
                        
                        if abs(angle_deg) < 1:
                            print(f"    → parallel!")
                        elif abs(angle_deg - 90) < 1:
                            print(f"    → orthogonal!")
                        elif abs(angle_deg - 180) < 1:
                            print(f"    → antiparallel!")
        
    except Exception as e:
        print(f"Fehler: {e}")

def create_advanced_test_data():
    """Erstelle erweiterte Testdaten für komplexere Geometrien"""
    print("\nErstelle erweiterte Geometrie-Testdateien...")
    
    # 1. Würfel-Vertices
    cube_vertices = [
        [0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0],  # Untere Fläche
        [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]   # Obere Fläche
    ]
    
    with open('cube_vertices.csv', 'w') as f:
        f.write('x,y,z,vertex_id\n')
        for i, vertex in enumerate(cube_vertices):
            f.write(f'{vertex[0]},{vertex[1]},{vertex[2]},V{i+1}\n')
    
    # 2. Spirale in 3D
    t = np.linspace(0, 4*np.pi, 50)
    spiral_points = []
    for ti in t:
        x = np.cos(ti)
        y = np.sin(ti)
        z = ti / (2*np.pi)
        spiral_points.append([x, y, z])
    
    spiral_data = {
        "metadata": {
            "title": "3D Spirale",
            "description": "Helix-förmige Punktverteilung",
            "points_count": len(spiral_points)
        },
        "vectors": spiral_points
    }
    
    import json
    with open('spiral_3d.json', 'w') as f:
        json.dump(spiral_data, f, indent=2)
    
    # 3. Zufällige 3D-Punktwolke
    np.random.seed(42)
    random_points = np.random.randn(20, 3) * 2  # 20 Punkte, Standardabweichung 2
    
    with open('random_cloud.txt', 'w') as f:
        f.write('# Zufällige 3D Punktwolke\n')
        f.write('# Format: x y z\n')
        for point in random_points:
            f.write(f'{point[0]:.3f} {point[1]:.3f} {point[2]:.3f}\n')
    
    print("Erweiterte Testdateien erstellt:")
    print("- cube_vertices.csv (Würfel-Eckpunkte)")
    print("- spiral_3d.json (3D-Spirale)")
    print("- random_cloud.txt (Zufällige Punktwolke)")

def compare_all_geometries():
    """Vergleiche alle verfügbaren Geometriedateien"""
    import os
    
    print("\nVergleiche alle Geometriedateien:")
    print("=" * 40)
    
    # Finde alle unterstützten Dateien
    supported_extensions = ['.csv', '.json', '.txt', '.obj']
    all_files = []
    
    for file in os.listdir('.'):
        if any(file.endswith(ext) for ext in supported_extensions):
            all_files.append(file)
    
    reader = GeometryFileReader()
    
    print(f"Gefundene Dateien: {len(all_files)}")
    
    file_data = []
    for filename in all_files:
        try:
            result = reader.read_file(filename)
            if result['vectors_3d']:
                vectors = result['vectors_3d']
                magnitudes = [v.magnitude() for v in vectors]
                
                file_info = {
                    'name': filename,
                    'format': result['format'],
                    'count': len(vectors),
                    'avg_magnitude': np.mean(magnitudes),
                    'max_magnitude': np.max(magnitudes),
                    'vectors': vectors
                }
                file_data.append(file_info)
                
        except Exception as e:
            print(f"Überspringe {filename}: {e}")
    
    # Zusammenfassung ausgeben
    print(f"\nLadbare Dateien: {len(file_data)}")
    print("\nÜbersicht:")
    print("-" * 80)
    print(f"{'Datei':<20} {'Format':<8} {'Vektoren':<10} {'Ø Magnitude':<12} {'Max Magnitude':<12}")
    print("-" * 80)
    
    for data in file_data:
        print(f"{data['name']:<20} {data['format']:<8} {data['count']:<10} "
              f"{data['avg_magnitude']:<12.3f} {data['max_magnitude']:<12.3f}")
    
    # Finde interessante Vergleiche
    if len(file_data) >= 2:
        print(f"\nInteressante Vergleiche:")
        
        # Größte und kleinste Punktwolke
        largest = max(file_data, key=lambda x: x['count'])
        smallest = min(file_data, key=lambda x: x['count'])
        
        print(f"Größte Punktwolke: {largest['name']} ({largest['count']} Vektoren)")
        print(f"Kleinste Punktwolke: {smallest['name']} ({smallest['count']} Vektoren)")
        
        # Höchste und niedrigste durchschnittliche Magnitude
        highest_mag = max(file_data, key=lambda x: x['avg_magnitude'])
        lowest_mag = min(file_data, key=lambda x: x['avg_magnitude'])
        
        print(f"Höchste Ø Magnitude: {highest_mag['name']} ({highest_mag['avg_magnitude']:.3f})")
        print(f"Niedrigste Ø Magnitude: {lowest_mag['name']} ({lowest_mag['avg_magnitude']:.3f})")

if __name__ == "__main__":
    print("Raumvektor-Test aus Geometriedateien")
    print("=" * 50)
    
    # 1. Teste grundlegende Dateilesung
    test_file_reading()
    
    # 2. Erstelle erweiterte Testdaten
    create_advanced_test_data()
    
    # 3. Analysiere spezifische Datei
    print("\n" + "="*60)
    analyze_vectors_from_file('sample_vectors.csv')
    
    # 4. Vergleiche alle Dateien
    print("\n" + "="*60)
    compare_all_geometries()
    
    print(f"\nTest abgeschlossen!")
    print(f"Verwenden Sie 'python vector_file_visualizer.py' für interaktive Visualisierung.")
