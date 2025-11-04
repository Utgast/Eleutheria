"""
FINALE GEOMETRISCHE ELEMENTE VALIDIERUNG
========================================

Zeigt alle geometrischen Eigenschaften zur Validierung der Kabel-Rekonstruktion:
- Tangentenvektoren
- Normalenvektoren 
- Krümmungskreise
- Bounding Box
- Kritische Punkte
- Segmentrichtungen

Und demonstriert den Unterschied zwischen korrekter Kabel-Darstellung 
und falscher Vektor-vom-Ursprung-Darstellung.
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

class FinalGeometricValidator:
    """Finale geometrische Validierung für Kabel-Rekonstruktion"""
    
    def __init__(self, points_data):
        """
        Initialisiere mit Punktdaten
        points_data: Liste von (x, y, z) Tupeln oder DataFrame
        """
        if isinstance(points_data, pd.DataFrame):
            self.points = [(row['x'], row['y'], row['z']) for _, row in points_data.iterrows()]
        else:
            self.points = points_data
        
        self.geometric_elements = {}
        self._calculate_all_elements()
    
    def _calculate_all_elements(self):
        """Berechne alle geometrischen Elemente"""
        print("📐 Berechne geometrische Elemente...")
        
        # 1. Tangentenvektoren
        self.geometric_elements['tangents'] = self._calculate_tangents()
        print(f"   ✓ {len(self.geometric_elements['tangents'])} Tangentenvektoren")
        
        # 2. Normalenvektoren (aus Tangenten-Änderung)
        self.geometric_elements['normals'] = self._calculate_normals()
        print(f"   ✓ {len(self.geometric_elements['normals'])} Normalenvektoren")
        
        # 3. Bounding Box
        self.geometric_elements['bbox'] = self._calculate_bbox()
        print("   ✓ Bounding Box")
        
        # 4. Kritische Punkte
        self.geometric_elements['critical_points'] = self._find_critical_points()
        print(f"   ✓ {len(self.geometric_elements['critical_points'])} kritische Punkte")
        
        # 5. Segmentrichtungen
        self.geometric_elements['segments'] = self._calculate_segments()
        print(f"   ✓ {len(self.geometric_elements['segments'])} Segmente")
        
        # 6. Krümmungsradien
        self.geometric_elements['curvatures'] = self._calculate_curvatures()
        print(f"   ✓ {len(self.geometric_elements['curvatures'])} Krümmungspunkte")
    
    def _calculate_tangents(self):
        """Berechne Tangentenvektoren"""
        tangents = []
        points = self.points
        
        for i in range(len(points)):
            if i == 0:
                # Erster Punkt: Richtung zum nächsten
                dx = points[i+1][0] - points[i][0]
                dy = points[i+1][1] - points[i][1]
                dz = points[i+1][2] - points[i][2]
            elif i == len(points) - 1:
                # Letzter Punkt: Richtung vom vorherigen
                dx = points[i][0] - points[i-1][0]
                dy = points[i][1] - points[i-1][1]
                dz = points[i][2] - points[i-1][2]
            else:
                # Mittlere Punkte: Zentrale Differenz
                dx = (points[i+1][0] - points[i-1][0]) / 2
                dy = (points[i+1][1] - points[i-1][1]) / 2
                dz = (points[i+1][2] - points[i-1][2]) / 2
            
            # Normalisieren
            length = np.sqrt(dx**2 + dy**2 + dz**2)
            if length > 0:
                tangents.append({
                    'point': points[i],
                    'vector': (dx/length, dy/length, dz/length),
                    'magnitude': length,
                    'index': i
                })
        
        return tangents
    
    def _calculate_normals(self):
        """Berechne Normalenvektoren aus Tangenten-Änderungen"""
        normals = []
        tangents = self.geometric_elements['tangents']
        
        for i in range(1, len(tangents)):
            # Änderung der Tangente = Normalenrichtung
            t1 = np.array(tangents[i-1]['vector'])
            t2 = np.array(tangents[i]['vector'])
            
            dt = t2 - t1
            dt_length = np.linalg.norm(dt)
            
            if dt_length > 1e-6:
                normal = dt / dt_length
                normals.append({
                    'point': tangents[i]['point'],
                    'vector': normal,
                    'curvature_magnitude': dt_length,
                    'index': tangents[i]['index']
                })
        
        return normals
    
    def _calculate_bbox(self):
        """Berechne Bounding Box"""
        x_coords = [p[0] for p in self.points]
        y_coords = [p[1] for p in self.points]
        z_coords = [p[2] for p in self.points]
        
        min_coords = (min(x_coords), min(y_coords), min(z_coords))
        max_coords = (max(x_coords), max(y_coords), max(z_coords))
        dimensions = (max_coords[0] - min_coords[0],
                     max_coords[1] - min_coords[1],
                     max_coords[2] - min_coords[2])
        
        return {
            'min': min_coords,
            'max': max_coords,
            'center': ((min_coords[0] + max_coords[0])/2,
                      (min_coords[1] + max_coords[1])/2,
                      (min_coords[2] + max_coords[2])/2),
            'dimensions': dimensions,
            'volume': dimensions[0] * dimensions[1] * dimensions[2]
        }
    
    def _find_critical_points(self):
        """Finde kritische Punkte (Extrema)"""
        critical = []
        points = self.points
        
        if len(points) < 3:
            return critical
        
        # Suche lokale Extrema in jeder Koordinate
        for coord_idx, coord_name in enumerate(['X', 'Y', 'Z']):
            values = [p[coord_idx] for p in points]
            
            for i in range(1, len(values) - 1):
                # Lokales Maximum
                if values[i] > values[i-1] and values[i] > values[i+1]:
                    critical.append({
                        'point': points[i],
                        'index': i,
                        'type': f'{coord_name}-Maximum',
                        'value': values[i],
                        'coordinate': coord_name
                    })
                
                # Lokales Minimum
                elif values[i] < values[i-1] and values[i] < values[i+1]:
                    critical.append({
                        'point': points[i],
                        'index': i,
                        'type': f'{coord_name}-Minimum',
                        'value': values[i],
                        'coordinate': coord_name
                    })
        
        return critical
    
    def _calculate_segments(self):
        """Berechne Segmentrichtungen und -längen"""
        segments = []
        points = self.points
        
        for i in range(len(points) - 1):
            p1 = points[i]
            p2 = points[i + 1]
            
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            dz = p2[2] - p1[2]
            
            length = np.sqrt(dx**2 + dy**2 + dz**2)
            
            if length > 0:
                segments.append({
                    'start': p1,
                    'end': p2,
                    'direction': (dx/length, dy/length, dz/length),
                    'length': length,
                    'index': i,
                    'midpoint': ((p1[0] + p2[0])/2, (p1[1] + p2[1])/2, (p1[2] + p2[2])/2)
                })
        
        return segments
    
    def _calculate_curvatures(self):
        """Berechne Krümmungsradien an Punkten"""
        curvatures = []
        points = self.points
        
        for i in range(1, len(points) - 1):
            p1 = np.array(points[i-1])
            p2 = np.array(points[i])
            p3 = np.array(points[i+1])
            
            # Drei-Punkt-Krümmung
            try:
                # Vektoren
                a = p2 - p1
                b = p3 - p2
                
                # Kreuzprodukt für Krümmung
                cross = np.cross(a, b)
                cross_norm = np.linalg.norm(cross)
                
                if cross_norm > 1e-10:
                    # Krümmungsradius
                    a_norm = np.linalg.norm(a)
                    b_norm = np.linalg.norm(b)
                    
                    radius = (a_norm * b_norm * np.linalg.norm(b - a)) / (2 * cross_norm)
                    
                    if radius < 50:  # Nur sinnvolle Radien
                        curvatures.append({
                            'point': points[i],
                            'index': i,
                            'radius': radius,
                            'curvature': 1/radius if radius > 0 else 0
                        })
            except:
                continue
        
        return curvatures
    
    def create_comprehensive_visualization(self):
        """Erstelle umfassende Visualisierung aller geometrischen Elemente"""
        fig = plt.figure(figsize=(20, 15))
        
        # Plot 1: Grundkabel
        ax1 = fig.add_subplot(231, projection='3d')
        self._plot_basic_cable(ax1)
        
        # Plot 2: Mit Tangentenvektoren
        ax2 = fig.add_subplot(232, projection='3d')
        self._plot_with_tangents(ax2)
        
        # Plot 3: Mit Normalenvektoren
        ax3 = fig.add_subplot(233, projection='3d')
        self._plot_with_normals(ax3)
        
        # Plot 4: Bounding Box
        ax4 = fig.add_subplot(234, projection='3d')
        self._plot_with_bbox(ax4)
        
        # Plot 5: Kritische Punkte
        ax5 = fig.add_subplot(235, projection='3d')
        self._plot_with_critical_points(ax5)
        
        # Plot 6: FALSCH - Vektoren vom Ursprung
        ax6 = fig.add_subplot(236, projection='3d')
        self._plot_wrong_vectors(ax6)
        
        plt.suptitle('GEOMETRISCHE ELEMENTE VALIDIERUNG - Komplett-Übersicht', fontsize=16, y=0.98)
        plt.tight_layout()
        plt.show()
    
    def _plot_basic_cable(self, ax):
        """Grundkabel plotten"""
        x_coords = [p[0] for p in self.points]
        y_coords = [p[1] for p in self.points]
        z_coords = [p[2] for p in self.points]
        
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8, label='Kabel')
        ax.scatter(x_coords, y_coords, z_coords, c='blue', s=30, alpha=0.6)
        
        ax.set_title('✅ Korrektes Kabel\n(Punkt-zu-Punkt Verbindung)')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
        ax.legend()
    
    def _plot_with_tangents(self, ax):
        """Kabel mit Tangentenvektoren"""
        # Grundkabel
        x_coords = [p[0] for p in self.points]
        y_coords = [p[1] for p in self.points]
        z_coords = [p[2] for p in self.points]
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8)
        
        # Tangentenvektoren (jeden 3.)
        tangents = self.geometric_elements['tangents']
        for tang in tangents[::3]:
            point = tang['point']
            vector = tang['vector']
            scale = 0.5
            
            ax.quiver(point[0], point[1], point[2],
                     vector[0]*scale, vector[1]*scale, vector[2]*scale,
                     color='red', arrow_length_ratio=0.1, alpha=0.7)
        
        ax.set_title('📐 Tangentenvektoren\n(Richtung des Kabels)')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def _plot_with_normals(self, ax):
        """Kabel mit Normalenvektoren"""
        # Grundkabel
        x_coords = [p[0] for p in self.points]
        y_coords = [p[1] for p in self.points]
        z_coords = [p[2] for p in self.points]
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8)
        
        # Normalenvektoren
        normals = self.geometric_elements['normals']
        for normal in normals[::2]:  # Jeden 2.
            point = normal['point']
            vector = normal['vector']
            scale = 0.3
            
            ax.quiver(point[0], point[1], point[2],
                     vector[0]*scale, vector[1]*scale, vector[2]*scale,
                     color='green', arrow_length_ratio=0.1, alpha=0.7)
        
        ax.set_title('🔄 Normalenvektoren\n(Krümmungsrichtung)')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def _plot_with_bbox(self, ax):
        """Kabel mit Bounding Box"""
        # Grundkabel
        x_coords = [p[0] for p in self.points]
        y_coords = [p[1] for p in self.points]
        z_coords = [p[2] for p in self.points]
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8)
        
        # Bounding Box
        bbox = self.geometric_elements['bbox']
        min_coords = bbox['min']
        max_coords = bbox['max']
        
        # Zeichne Box-Kanten
        vertices = [
            [min_coords[0], min_coords[1], min_coords[2]],
            [max_coords[0], min_coords[1], min_coords[2]],
            [max_coords[0], max_coords[1], min_coords[2]],
            [min_coords[0], max_coords[1], min_coords[2]],
            [min_coords[0], min_coords[1], max_coords[2]],
            [max_coords[0], min_coords[1], max_coords[2]],
            [max_coords[0], max_coords[1], max_coords[2]],
            [min_coords[0], max_coords[1], max_coords[2]]
        ]
        
        # Untere und obere Fläche
        bottom = vertices[:4] + [vertices[0]]
        top = vertices[4:] + [vertices[4]]
        
        ax.plot([v[0] for v in bottom], [v[1] for v in bottom], [v[2] for v in bottom], 'r--', alpha=0.7)
        ax.plot([v[0] for v in top], [v[1] for v in top], [v[2] for v in top], 'r--', alpha=0.7)
        
        # Vertikale Kanten
        for i in range(4):
            ax.plot([vertices[i][0], vertices[i+4][0]], 
                   [vertices[i][1], vertices[i+4][1]], 
                   [vertices[i][2], vertices[i+4][2]], 'r--', alpha=0.7)
        
        ax.set_title('📦 Bounding Box\n(Umhüllende Geometrie)')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def _plot_with_critical_points(self, ax):
        """Kabel mit kritischen Punkten"""
        # Grundkabel
        x_coords = [p[0] for p in self.points]
        y_coords = [p[1] for p in self.points]
        z_coords = [p[2] for p in self.points]
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8)
        
        # Kritische Punkte
        critical_points = self.geometric_elements['critical_points']
        colors = {'X': 'red', 'Y': 'green', 'Z': 'blue'}
        
        for cp in critical_points:
            point = cp['point']
            coord = cp['coordinate']
            color = colors.get(coord, 'black')
            
            ax.scatter(point[0], point[1], point[2], 
                      c=color, s=100, alpha=0.8, marker='o', edgecolors='black')
        
        ax.set_title('🎯 Kritische Punkte\n(Lokale Extrema)')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def _plot_wrong_vectors(self, ax):
        """FALSCHE Darstellung: Vektoren vom Ursprung"""
        # Zeige Punkte als Vektoren vom Ursprung (0,0,0)
        for point in self.points[::2]:  # Jeden 2. Punkt
            ax.quiver(0, 0, 0, point[0], point[1], point[2],
                     color='orange', arrow_length_ratio=0.02, alpha=0.6)
        
        ax.scatter([0], [0], [0], c='red', s=200, marker='x')
        ax.text(0, 0, 0, '  Ursprung (0,0,0)', fontsize=10)
        
        ax.set_title('❌ FALSCH: Vektoren vom Ursprung\n(Das ist NICHT das Kabel!)')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def print_validation_report(self):
        """Drucke detaillierten Validierungsbericht"""
        print("\n" + "="*70)
        print("🔍 FINALE GEOMETRISCHE ELEMENTE VALIDIERUNG - BERICHT")
        print("="*70)
        
        # Grunddaten
        total_length = sum([seg['length'] for seg in self.geometric_elements['segments']])
        print(f"\n📊 Grunddaten:")
        print(f"   - Anzahl Punkte: {len(self.points)}")
        print(f"   - Anzahl Segmente: {len(self.geometric_elements['segments'])}")
        print(f"   - Gesamtlänge: {total_length:.3f}")
        
        # Bounding Box
        bbox = self.geometric_elements['bbox']
        print(f"\n📦 Bounding Box:")
        print(f"   - Minimum: ({bbox['min'][0]:.3f}, {bbox['min'][1]:.3f}, {bbox['min'][2]:.3f})")
        print(f"   - Maximum: ({bbox['max'][0]:.3f}, {bbox['max'][1]:.3f}, {bbox['max'][2]:.3f})")
        print(f"   - Dimensionen: {bbox['dimensions'][0]:.3f} × {bbox['dimensions'][1]:.3f} × {bbox['dimensions'][2]:.3f}")
        print(f"   - Volumen: {bbox['volume']:.3f}")
        
        # Tangentenvektoren
        tangents = self.geometric_elements['tangents']
        if tangents:
            magnitudes = [t['magnitude'] for t in tangents]
            print(f"\n📐 Tangentenvektoren:")
            print(f"   - Anzahl: {len(tangents)}")
            print(f"   - Durchschnittliche Magnitude: {np.mean(magnitudes):.3f}")
            print(f"   - Min/Max Magnitude: {min(magnitudes):.3f} / {max(magnitudes):.3f}")
            print(f"   - Standardabweichung: {np.std(magnitudes):.3f}")
        
        # Normalenvektoren
        normals = self.geometric_elements['normals']
        if normals:
            curvatures = [n['curvature_magnitude'] for n in normals]
            print(f"\n🔄 Normalenvektoren (Krümmung):")
            print(f"   - Anzahl: {len(normals)}")
            print(f"   - Durchschnittliche Krümmung: {np.mean(curvatures):.3f}")
            print(f"   - Max Krümmung: {max(curvatures):.3f}")
        
        # Kritische Punkte
        critical_points = self.geometric_elements['critical_points']
        if critical_points:
            print(f"\n🎯 Kritische Punkte:")
            types = {}
            for cp in critical_points:
                point_type = cp['type']
                types[point_type] = types.get(point_type, 0) + 1
            
            for point_type, count in types.items():
                print(f"   - {point_type}: {count}")
            print(f"   - Gesamt: {len(critical_points)} kritische Punkte")
        
        # Segmentanalyse
        segments = self.geometric_elements['segments']
        if segments:
            lengths = [s['length'] for s in segments]
            print(f"\n➡️ Segmentanalyse:")
            print(f"   - Anzahl Segmente: {len(segments)}")
            print(f"   - Durchschnittliche Länge: {np.mean(lengths):.3f}")
            print(f"   - Min/Max Länge: {min(lengths):.3f} / {max(lengths):.3f}")
            print(f"   - Längen-Standardabweichung: {np.std(lengths):.3f}")
        
        # Krümmungsanalyse
        curvatures = self.geometric_elements['curvatures']
        if curvatures:
            radii = [c['radius'] for c in curvatures]
            print(f"\n⭕ Krümmungsanalyse:")
            print(f"   - Anzahl Krümmungspunkte: {len(curvatures)}")
            print(f"   - Durchschnittlicher Radius: {np.mean(radii):.3f}")
            print(f"   - Min/Max Radius: {min(radii):.3f} / {max(radii):.3f}")
        
        print("\n" + "="*70)
        print("✅ VALIDIERUNG ERFOLGREICH ABGESCHLOSSEN")

def main():
    """Hauptfunktion - Vollständige geometrische Validierung"""
    print("🚀 FINALE GEOMETRISCHE ELEMENTE VALIDIERUNG")
    print("=" * 50)
    
    # Lade Testdaten
    try:
        print("📂 Lade Power Cable Testdaten...")
        df = pd.read_csv('power_cable_data.csv')
        print(f"✅ {len(df)} Datenpunkte geladen")
    except Exception as e:
        print(f"❌ Fehler beim Laden: {e}")
        return
    
    # Erstelle Validator
    print("🔧 Initialisiere geometrische Validierung...")
    validator = FinalGeometricValidator(df)
    
    # Zeige Bericht
    validator.print_validation_report()
    
    # Erstelle Visualisierung
    print(f"\n🎨 Erstelle umfassende Visualisierung...")
    print("📌 Die Visualisierung zeigt:")
    print("   1. ✅ Korrektes Kabel (Punkt-zu-Punkt)")
    print("   2. 📐 Tangentenvektoren (Richtung)")
    print("   3. 🔄 Normalenvektoren (Krümmung)")
    print("   4. 📦 Bounding Box (Umhüllung)")
    print("   5. 🎯 Kritische Punkte (Extrema)")
    print("   6. ❌ FALSCHE Darstellung (Vektoren vom Ursprung)")
    
    validator.create_comprehensive_visualization()
    
    print(f"\n🎉 GEOMETRISCHE VALIDIERUNG ERFOLGREICH ABGESCHLOSSEN!")
    print("📋 Alle geometrischen Elemente wurden berechnet und visualisiert.")

if __name__ == "__main__":
    main()
