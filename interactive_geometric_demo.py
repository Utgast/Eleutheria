"""
Geometrische Elemente Validierung - Interaktive Demo
====================================================
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import pandas as pd

def load_test_data():
    """Lade Testdaten"""
    try:
        df = pd.read_csv('power_cable_data.csv')
        points = [(row['x'], row['y'], row['z']) for _, row in df.iterrows()]
        return points
    except Exception as e:
        print(f"Fehler beim Laden der Daten: {e}")
        return None

def calculate_tangent_vectors(points):
    """Berechne Tangentenvektoren"""
    tangents = []
    
    for i in range(len(points)):
        if i == 0:
            dx = points[i+1][0] - points[i][0]
            dy = points[i+1][1] - points[i][1]
            dz = points[i+1][2] - points[i][2]
        elif i == len(points) - 1:
            dx = points[i][0] - points[i-1][0]
            dy = points[i][1] - points[i-1][1]
            dz = points[i][2] - points[i-1][2]
        else:
            dx = (points[i+1][0] - points[i-1][0]) / 2
            dy = (points[i+1][1] - points[i-1][1]) / 2
            dz = (points[i+1][2] - points[i-1][2]) / 2
        
        length = np.sqrt(dx**2 + dy**2 + dz**2)
        if length > 0:
            tangents.append({
                'point': points[i],
                'vector': (dx/length, dy/length, dz/length),
                'magnitude': length
            })
    
    return tangents

def visualize_with_tangents(points, tangents):
    """Visualisiere Punkte mit Tangentenvektoren"""
    fig = plt.figure(figsize=(15, 5))
    
    # Plot 1: Nur die Punkte als Kabel
    ax1 = fig.add_subplot(131, projection='3d')
    x_coords = [p[0] for p in points]
    y_coords = [p[1] for p in points]
    z_coords = [p[2] for p in points]
    
    ax1.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8, label='Kabel')
    ax1.scatter(x_coords, y_coords, z_coords, c='blue', s=20, alpha=0.6)
    ax1.set_title('Kabel (Punktverbindung)')
    ax1.set_xlabel('X')
    ax1.set_ylabel('Y')
    ax1.set_zlabel('Z')
    ax1.legend()
    
    # Plot 2: Mit Tangentenvektoren
    ax2 = fig.add_subplot(132, projection='3d')
    ax2.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8, label='Kabel')
    
    # Zeige jeden 3. Tangentenvektor
    for i, tang in enumerate(tangents[::3]):
        point = tang['point']
        vector = tang['vector']
        scale = 0.5
        
        ax2.quiver(point[0], point[1], point[2],
                  vector[0]*scale, vector[1]*scale, vector[2]*scale,
                  color='red', arrow_length_ratio=0.1, alpha=0.7)
    
    ax2.set_title('Kabel mit Tangentenvektoren')
    ax2.set_xlabel('X')
    ax2.set_ylabel('Y')
    ax2.set_zlabel('Z')
    ax2.legend()
    
    # Plot 3: Nur Tangentenvektoren (falsche Darstellung vom Ursprung)
    ax3 = fig.add_subplot(133, projection='3d')
    
    # FALSCH: Zeige Punkte als Vektoren vom Ursprung (0,0,0)
    for point in points[::2]:  # Jeden 2. Punkt
        ax3.quiver(0, 0, 0, point[0], point[1], point[2],
                  color='orange', arrow_length_ratio=0.02, alpha=0.6)
    
    ax3.set_title('❌ FALSCH: Vektoren vom Ursprung\n(Nicht das Kabel!)')
    ax3.set_xlabel('X')
    ax3.set_ylabel('Y')
    ax3.set_zlabel('Z')
    
    plt.tight_layout()
    plt.suptitle('Geometrische Elemente Validierung - Vergleich', y=1.02, fontsize=14)
    plt.show()

def main():
    """Hauptfunktion"""
    print("🔍 GEOMETRISCHE ELEMENTE VALIDIERUNG")
    print("=" * 50)
    
    # Lade Daten
    points = load_test_data()
    if not points:
        return
    
    print(f"✅ {len(points)} Punkte geladen")
    
    # Berechne Tangentenvektoren
    tangents = calculate_tangent_vectors(points)
    print(f"✅ {len(tangents)} Tangentenvektoren berechnet")
    
    # Berechne Bounding Box
    x_coords = [p[0] for p in points]
    y_coords = [p[1] for p in points]
    z_coords = [p[2] for p in points]
    
    bbox = {
        'min': (min(x_coords), min(y_coords), min(z_coords)),
        'max': (max(x_coords), max(y_coords), max(z_coords)),
        'dimensions': (max(x_coords) - min(x_coords),
                       max(y_coords) - min(y_coords),
                       max(z_coords) - min(z_coords))
    }
    
    print(f"✅ Bounding Box: {bbox['dimensions'][0]:.2f} × {bbox['dimensions'][1]:.2f} × {bbox['dimensions'][2]:.2f}")
    
    # Zeige erste 3 Tangentenvektoren
    print(f"\n📐 Erste 3 Tangentenvektoren:")
    for i, tang in enumerate(tangents[:3]):
        point = tang['point']
        vector = tang['vector']
        print(f"   {i+1}: P({point[0]:.2f}, {point[1]:.2f}, {point[2]:.2f}) -> V({vector[0]:.3f}, {vector[1]:.3f}, {vector[2]:.3f})")
    
    # Statistiken
    magnitudes = [t['magnitude'] for t in tangents]
    print(f"\n📊 Tangentenvektoren Statistiken:")
    print(f"   - Durchschnittliche Magnitude: {np.mean(magnitudes):.3f}")
    print(f"   - Min/Max Magnitude: {min(magnitudes):.3f} / {max(magnitudes):.3f}")
    print(f"   - Standardabweichung: {np.std(magnitudes):.3f}")
    
    # Visualisierung
    print(f"\n🎨 Erstelle Visualisierung...")
    visualize_with_tangents(points, tangents)
    
    print(f"\n✅ VALIDIERUNG ABGESCHLOSSEN!")
    print(f"📌 Die Visualisierung zeigt:")
    print(f"   1. Das korrekte Kabel als Punktverbindung")
    print(f"   2. Das Kabel mit Tangentenvektoren zur Validierung")
    print(f"   3. Die FALSCHE Darstellung als Vektoren vom Ursprung")

if __name__ == "__main__":
    main()
