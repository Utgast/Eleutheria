"""
Geometrische Elemente Validierung für Kabel-Rekonstruktion
=========================================================

Zeigt verschiedene geometrische Eigenschaften und Elemente zur Validierung
der Kabel-Rekonstruktion an.
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import plotly.graph_objects as go
from cable_reconstruction_interface import CableReconstructionInterface
from cable_geometry_reconstruction import CableGeometry

class GeometricElementsValidator:
    """Klasse zur Validierung geometrischer Elemente in der Kabel-Rekonstruktion"""
    
    def __init__(self, cable_geometry):
        self.cable = cable_geometry
        self.geometric_elements = {}
        self._analyze_geometric_elements()
    
    def _analyze_geometric_elements(self):
        """Analysiert verschiedene geometrische Elemente"""
        if not self.cable.ordered_points:
            return
        
        # 1. Tangentenvektoren
        self.geometric_elements['tangent_vectors'] = self._calculate_tangent_vectors()
        
        # 2. Normalenvektoren
        self.geometric_elements['normal_vectors'] = self._calculate_normal_vectors()
        
        # 3. Krümmungskreise
        self.geometric_elements['curvature_circles'] = self._calculate_curvature_circles()
        
        # 4. Bounding Box
        self.geometric_elements['bounding_box'] = self._calculate_bounding_box()
        
        # 5. Segmentrichtungen
        self.geometric_elements['segment_directions'] = self._calculate_segment_directions()
        
        # 6. Kritische Punkte
        self.geometric_elements['critical_points'] = self._find_critical_points()
    
    def _calculate_tangent_vectors(self):
        """Berechnet Tangentenvektoren entlang des Kabels"""
        tangents = []
        points = self.cable.ordered_points
        
        for i in range(len(points)):
            if i == 0:
                # Erster Punkt: Richtung zum nächsten
                dx = points[i+1].x - points[i].x
                dy = points[i+1].y - points[i].y
                dz = points[i+1].z - points[i].z
            elif i == len(points) - 1:
                # Letzter Punkt: Richtung vom vorherigen
                dx = points[i].x - points[i-1].x
                dy = points[i].y - points[i-1].y
                dz = points[i].z - points[i-1].z
            else:
                # Mittlere Punkte: Zentrale Differenz
                dx = (points[i+1].x - points[i-1].x) / 2
                dy = (points[i+1].y - points[i-1].y) / 2
                dz = (points[i+1].z - points[i-1].z) / 2
            
            # Normalisieren
            length = np.sqrt(dx**2 + dy**2 + dz**2)
            if length > 0:
                tangents.append({
                    'point': points[i],
                    'vector': (dx/length, dy/length, dz/length),
                    'magnitude': length
                })
        
        return tangents
    
    def _calculate_normal_vectors(self):
        """Berechnet Normalenvektoren für Krümmung"""
        normals = []
        tangents = self.geometric_elements.get('tangent_vectors', [])
        
        for i in range(1, len(tangents)):
            # Änderung der Tangente = Normalen-Richtung
            t1 = np.array(tangents[i-1]['vector'])
            t2 = np.array(tangents[i]['vector'])
            
            dt = t2 - t1
            dt_length = np.linalg.norm(dt)
            
            if dt_length > 1e-6:
                normal = dt / dt_length
                normals.append({
                    'point': tangents[i]['point'],
                    'vector': normal,
                    'curvature_magnitude': dt_length
                })
        
        return normals
    
    def _calculate_curvature_circles(self):
        """Berechnet Krümmungskreise an kritischen Punkten"""
        circles = []
        points = self.cable.ordered_points
        
        for i in range(1, len(points) - 1):
            p1 = np.array([points[i-1].x, points[i-1].y, points[i-1].z])
            p2 = np.array([points[i].x, points[i].y, points[i].z])
            p3 = np.array([points[i+1].x, points[i+1].y, points[i+1].z])
            
            # Drei-Punkt-Krümmungskreis
            try:
                center, radius = self._three_point_circle(p1, p2, p3)
                if radius < 10:  # Nur sinnvolle Radien
                    circles.append({
                        'center': center,
                        'radius': radius,
                        'point_index': i,
                        'point': points[i]
                    })
            except:
                continue
        
        return circles
    
    def _three_point_circle(self, p1, p2, p3):
        """Berechnet Krümmungskreis durch drei Punkte"""
        # Verschiebe zu p1 als Ursprung
        a = p2 - p1
        b = p3 - p1
        
        # Kreuzprodukt für Normale
        cross = np.cross(a, b)
        if np.linalg.norm(cross) < 1e-10:
            raise ValueError("Punkte sind kollinear")
        
        # Radius berechnen
        a_len = np.linalg.norm(a)
        b_len = np.linalg.norm(b)
        cross_len = np.linalg.norm(cross)
        
        radius = (a_len * b_len * np.linalg.norm(b - a)) / (2 * cross_len)
        
        # Mittelpunkt (vereinfacht für 3D)
        center = (p1 + p2 + p3) / 3
        
        return center, radius
    
    def _calculate_bounding_box(self):
        """Berechnet die Bounding Box des Kabels"""
        points = self.cable.ordered_points
        if not points:
            return None
        
        x_coords = [p.x for p in points]
        y_coords = [p.y for p in points]
        z_coords = [p.z for p in points]
        
        dimensions = (max(x_coords) - min(x_coords),
                     max(y_coords) - min(y_coords),
                     max(z_coords) - min(z_coords))
        
        return {
            'min': (min(x_coords), min(y_coords), min(z_coords)),
            'max': (max(x_coords), max(y_coords), max(z_coords)),
            'center': ((min(x_coords) + max(x_coords))/2, 
                      (min(y_coords) + max(y_coords))/2,
                      (min(z_coords) + max(z_coords))/2),
            'dimensions': dimensions,
            'volume': dimensions[0] * dimensions[1] * dimensions[2]
        }
    
    def _calculate_segment_directions(self):
        """Berechnet Richtungsvektoren für alle Segmente"""
        directions = []
        points = self.cable.ordered_points
        
        for i in range(len(points) - 1):
            p1 = points[i]
            p2 = points[i + 1]
            
            dx = p2.x - p1.x
            dy = p2.y - p1.y
            dz = p2.z - p1.z
            
            length = np.sqrt(dx**2 + dy**2 + dz**2)
            
            directions.append({
                'start_point': p1,
                'end_point': p2,
                'direction': (dx/length if length > 0 else 0, 
                            dy/length if length > 0 else 0, 
                            dz/length if length > 0 else 0),
                'length': length,
                'segment_index': i
            })
        
        return directions
    
    def _find_critical_points(self):
        """Findet kritische Punkte (Maxima, Minima, Wendepunkte)"""
        critical = {
            'maxima': [],
            'minima': [],
            'inflection_points': []
        }
        points = self.cable.ordered_points
        
        if len(points) < 3:
            return critical
        
        # Suche nach lokalen Extrema in jeder Koordinate
        for coord in ['x', 'y', 'z']:
            values = [getattr(p, coord) for p in points]
            
            for i in range(1, len(values) - 1):
                # Lokales Maximum
                if values[i] > values[i-1] and values[i] > values[i+1]:
                    critical['maxima'].append({
                        'point': points[i],
                        'index': i,
                        'type': f'{coord.upper()}-Maximum',
                        'value': values[i]
                    })
                
                # Lokales Minimum
                elif values[i] < values[i-1] and values[i] < values[i+1]:
                    critical['minima'].append({
                        'point': points[i],
                        'index': i,
                        'type': f'{coord.upper()}-Minimum',
                        'value': values[i]
                    })
        
        return critical
    
    def visualize_geometric_elements(self, interactive=True):
        """Visualisiert alle geometrischen Elemente"""
        if interactive:
            self._visualize_plotly()
        else:
            self._visualize_matplotlib()
    
    def _visualize_matplotlib(self):
        """Matplotlib-Visualisierung der geometrischen Elemente"""
        fig = plt.figure(figsize=(20, 15))
        
        # Plot 1: Kabel mit Tangentenvektoren
        ax1 = fig.add_subplot(231, projection='3d')
        self._plot_cable_with_tangents(ax1)
        
        # Plot 2: Kabel mit Normalenvektoren
        ax2 = fig.add_subplot(232, projection='3d')
        self._plot_cable_with_normals(ax2)
        
        # Plot 3: Kabel mit Krümmungskreisen
        ax3 = fig.add_subplot(233, projection='3d')
        self._plot_cable_with_curvature_circles(ax3)
        
        # Plot 4: Bounding Box
        ax4 = fig.add_subplot(234, projection='3d')
        self._plot_cable_with_bounding_box(ax4)
        
        # Plot 5: Segmentrichtungen
        ax5 = fig.add_subplot(235, projection='3d')
        self._plot_cable_with_segment_directions(ax5)
        
        # Plot 6: Kritische Punkte
        ax6 = fig.add_subplot(236, projection='3d')
        self._plot_cable_with_critical_points(ax6)
        
        plt.suptitle('Geometrische Elemente zur Kabel-Validierung', fontsize=16)
        plt.tight_layout()
        plt.show()
    
    def _plot_cable_with_tangents(self, ax):
        """Plottet Kabel mit Tangentenvektoren"""
        points = self.cable.ordered_points
        
        # Kabel
        x_coords = [p.x for p in points]
        y_coords = [p.y for p in points]
        z_coords = [p.z for p in points]
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8)
        
        # Tangentenvektoren
        tangents = self.geometric_elements.get('tangent_vectors', [])
        for i, tang in enumerate(tangents[::3]):  # Jeden 3. zeigen
            p = tang['point']
            v = tang['vector']
            scale = 0.5
            
            ax.quiver(p.x, p.y, p.z, 
                     v[0]*scale, v[1]*scale, v[2]*scale,
                     color='red', arrow_length_ratio=0.1, alpha=0.7)
        
        ax.set_title('Tangentenvektoren')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def _plot_cable_with_normals(self, ax):
        """Plottet Kabel mit Normalenvektoren"""
        points = self.cable.ordered_points
        
        # Kabel
        x_coords = [p.x for p in points]
        y_coords = [p.y for p in points]
        z_coords = [p.z for p in points]
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8)
        
        # Normalenvektoren
        normals = self.geometric_elements.get('normal_vectors', [])
        for normal in normals:
            p = normal['point']
            v = normal['vector']
            scale = 0.3
            
            ax.quiver(p.x, p.y, p.z, 
                     v[0]*scale, v[1]*scale, v[2]*scale,
                     color='green', arrow_length_ratio=0.1, alpha=0.7)
        
        ax.set_title('Normalenvektoren (Krümmung)')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def _plot_cable_with_curvature_circles(self, ax):
        """Plottet Kabel mit Krümmungskreisen"""
        points = self.cable.ordered_points
        
        # Kabel
        x_coords = [p.x for p in points]
        y_coords = [p.y for p in points]
        z_coords = [p.z for p in points]
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8)
        
        # Krümmungskreise (als Punkte mit Größe proportional zum Radius)
        circles = self.geometric_elements.get('curvature_circles', [])
        for circle in circles:
            center = circle['center']
            radius = circle['radius']
            
            # Zeige Mittelpunkt des Krümmungskreises
            ax.scatter(center[0], center[1], center[2], 
                      s=min(radius*50, 200), c='red', alpha=0.5)
        
        ax.set_title('Krümmungskreise')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def _plot_cable_with_bounding_box(self, ax):
        """Plottet Kabel mit Bounding Box"""
        points = self.cable.ordered_points
        
        # Kabel
        x_coords = [p.x for p in points]
        y_coords = [p.y for p in points]
        z_coords = [p.z for p in points]
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8)
        
        # Bounding Box
        bbox = self.geometric_elements.get('bounding_box')
        if bbox:
            min_coords = bbox['min']
            max_coords = bbox['max']
            
            # Zeichne Bounding Box Kanten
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
            
            # Untere Fläche
            bottom = vertices[:4] + [vertices[0]]
            ax.plot([v[0] for v in bottom], [v[1] for v in bottom], [v[2] for v in bottom], 'r--', alpha=0.7)
            
            # Obere Fläche
            top = vertices[4:] + [vertices[4]]
            ax.plot([v[0] for v in top], [v[1] for v in top], [v[2] for v in top], 'r--', alpha=0.7)
            
            # Vertikale Kanten
            for i in range(4):
                ax.plot([vertices[i][0], vertices[i+4][0]], 
                       [vertices[i][1], vertices[i+4][1]], 
                       [vertices[i][2], vertices[i+4][2]], 'r--', alpha=0.7)
        
        ax.set_title('Bounding Box')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def _plot_cable_with_segment_directions(self, ax):
        """Plottet Kabel mit Segmentrichtungen"""
        points = self.cable.ordered_points
        
        # Kabel
        x_coords = [p.x for p in points]
        y_coords = [p.y for p in points]
        z_coords = [p.z for p in points]
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8)
        
        # Segmentrichtungen
        directions = self.geometric_elements.get('segment_directions', [])
        for i, seg in enumerate(directions[::2]):  # Jeden 2. zeigen
            start = seg['start_point']
            direction = seg['direction']
            length = seg['length']
            
            # Richtungsvektor in der Mitte des Segments
            mid_x = start.x + direction[0] * length / 2
            mid_y = start.y + direction[1] * length / 2
            mid_z = start.z + direction[2] * length / 2
            
            scale = min(length, 0.5)
            ax.quiver(mid_x, mid_y, mid_z,
                     direction[0]*scale, direction[1]*scale, direction[2]*scale,
                     color='orange', arrow_length_ratio=0.2, alpha=0.8)
        
        ax.set_title('Segmentrichtungen')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def _plot_cable_with_critical_points(self, ax):
        """Plottet Kabel mit kritischen Punkten"""
        points = self.cable.ordered_points
        
        # Kabel
        x_coords = [p.x for p in points]
        y_coords = [p.y for p in points]
        z_coords = [p.z for p in points]
        ax.plot(x_coords, y_coords, z_coords, 'b-', linewidth=3, alpha=0.8)
        
        # Kritische Punkte
        critical_points = self.geometric_elements.get('critical_points', {})
        all_critical = []
        for point_type, points_list in critical_points.items():
            all_critical.extend(points_list)
        
        colors = {'X-Maximum': 'red', 'X-Minimum': 'darkred',
                 'Y-Maximum': 'green', 'Y-Minimum': 'darkgreen',
                 'Z-Maximum': 'blue', 'Z-Minimum': 'darkblue'}
        
        for cp in all_critical:
            p = cp['point']
            point_type = cp['type']
            color = colors.get(point_type, 'black')
            
            ax.scatter(p.x, p.y, p.z, c=color, s=100, alpha=0.8, marker='o')
            ax.text(p.x, p.y, p.z, f'  {point_type}', fontsize=8)
        
        ax.set_title('Kritische Punkte')
        ax.set_xlabel('X'); ax.set_ylabel('Y'); ax.set_zlabel('Z')
    
    def _visualize_plotly(self):
        """Interaktive Plotly-Visualisierung"""
        fig = go.Figure()
        
        # Kabel
        points = self.cable.ordered_points
        x_coords = [p.x for p in points]
        y_coords = [p.y for p in points]
        z_coords = [p.z for p in points]
        
        fig.add_trace(go.Scatter3d(
            x=x_coords, y=y_coords, z=z_coords,
            mode='lines+markers',
            line=dict(color='blue', width=6),
            marker=dict(size=4, color='blue'),
            name='Kabel',
            hovertemplate='Punkt %{pointNumber}<br>(%{x:.3f}, %{y:.3f}, %{z:.3f})<extra></extra>'
        ))
        
        # Tangentenvektoren
        tangents = self.geometric_elements.get('tangent_vectors', [])
        for i, tang in enumerate(tangents[::3]):
            p = tang['point']
            v = tang['vector']
            scale = 0.5
            
            fig.add_trace(go.Scatter3d(
                x=[p.x, p.x + v[0]*scale],
                y=[p.y, p.y + v[1]*scale],
                z=[p.z, p.z + v[2]*scale],
                mode='lines+markers',
                line=dict(color='red', width=4),
                marker=dict(size=[4, 8], color='red'),
                name=f'Tangente {i}' if i == 0 else '',
                showlegend=(i == 0),
                hovertemplate='Tangentenvektor<extra></extra>'
            ))
        
        # Kritische Punkte
        critical_points = self.geometric_elements.get('critical_points', {})
        all_critical = []
        for point_type, points_list in critical_points.items():
            all_critical.extend(points_list)
        
        if all_critical:
            cp_x = [cp['point'].x for cp in all_critical]
            cp_y = [cp['point'].y for cp in all_critical]
            cp_z = [cp['point'].z for cp in all_critical]
            cp_types = [cp['type'] for cp in all_critical]
            
            fig.add_trace(go.Scatter3d(
                x=cp_x, y=cp_y, z=cp_z,
                mode='markers',
                marker=dict(size=10, color='yellow', symbol='diamond'),
                name='Kritische Punkte',
                text=cp_types,
                hovertemplate='%{text}<br>(%{x:.3f}, %{y:.3f}, %{z:.3f})<extra></extra>'
            ))
        
        fig.update_layout(
            title='Interaktive Geometrische Elemente Validierung',
            scene=dict(
                xaxis_title='X',
                yaxis_title='Y',
                zaxis_title='Z',
                aspectmode='data'
            ),
            width=1000,
            height=800
        )
        
        fig.show()
    
    def print_validation_report(self):
        """Druckt einen detaillierten Validierungsbericht"""
        print("\n" + "="*60)
        print("GEOMETRISCHE ELEMENTE VALIDIERUNGSBERICHT")
        print("="*60)
        
        # Grunddaten
        print(f"📊 Grunddaten:")
        print(f"   Anzahl Punkte: {len(self.cable.ordered_points)}")
        print(f"   Anzahl Segmente: {len(self.cable.segments)}")
        print(f"   Gesamtlänge: {self.cable.total_length:.3f}")
        
        # Bounding Box
        bbox = self.geometric_elements.get('bounding_box')
        if bbox:
            print(f"\n📦 Bounding Box:")
            print(f"   Minimum: ({bbox['min'][0]:.3f}, {bbox['min'][1]:.3f}, {bbox['min'][2]:.3f})")
            print(f"   Maximum: ({bbox['max'][0]:.3f}, {bbox['max'][1]:.3f}, {bbox['max'][2]:.3f})")
            print(f"   Abmessungen: {bbox['dimensions'][0]:.3f} × {bbox['dimensions'][1]:.3f} × {bbox['dimensions'][2]:.3f}")
        
        # Tangentenvektoren
        tangents = self.geometric_elements.get('tangent_vectors', [])
        if tangents:
            print(f"\n📐 Tangentenvektoren:")
            print(f"   Anzahl: {len(tangents)}")
            magnitudes = [t['magnitude'] for t in tangents]
            print(f"   Durchschnittliche Magnitude: {np.mean(magnitudes):.3f}")
            print(f"   Min/Max Magnitude: {min(magnitudes):.3f} / {max(magnitudes):.3f}")
        
        # Normalenvektoren
        normals = self.geometric_elements.get('normal_vectors', [])
        if normals:
            print(f"\n🔄 Normalenvektoren (Krümmung):")
            print(f"   Anzahl: {len(normals)}")
            curvatures = [n['curvature_magnitude'] for n in normals]
            print(f"   Durchschnittliche Krümmung: {np.mean(curvatures):.3f}")
            print(f"   Max Krümmung: {max(curvatures):.3f}")
        
        # Krümmungskreise
        circles = self.geometric_elements.get('curvature_circles', [])
        if circles:
            print(f"\n⭕ Krümmungskreise:")
            print(f"   Anzahl: {len(circles)}")
            radii = [c['radius'] for c in circles]
            print(f"   Durchschnittlicher Radius: {np.mean(radii):.3f}")
            print(f"   Min/Max Radius: {min(radii):.3f} / {max(radii):.3f}")
        
        # Kritische Punkte
        critical_points = self.geometric_elements.get('critical_points', [])
        if critical_points:
            print(f"\n🎯 Kritische Punkte:")
            print(f"   Anzahl: {len(critical_points)}")
            types = {}
            for cp in critical_points:
                point_type = cp['type']
                types[point_type] = types.get(point_type, 0) + 1
            
            for point_type, count in types.items():
                print(f"   {point_type}: {count}")
        
        # Segmentrichtungen
        directions = self.geometric_elements.get('segment_directions', [])
        if directions:
            print(f"\n➡️ Segmentrichtungen:")
            print(f"   Anzahl Segmente: {len(directions)}")
            lengths = [d['length'] for d in directions]
            print(f"   Durchschnittliche Segmentlänge: {np.mean(lengths):.3f}")
            print(f"   Segmentlängen-Standardabweichung: {np.std(lengths):.3f}")
        
        print("\n" + "="*60)

def validate_cable_reconstruction(cable_name_or_file):
    """Hauptfunktion zur Validierung einer Kabel-Rekonstruktion"""
    
    print("🔍 GEOMETRISCHE ELEMENTE VALIDIERUNG")
    print("=" * 50)
    
    # Lade oder verwende Kabel
    if isinstance(cable_name_or_file, str) and cable_name_or_file.endswith('.csv'):
        # Datei laden
        interface = CableReconstructionInterface()
        success = interface.load_cable_from_file(cable_name_or_file, 'validation_cable')
        
        if not success:
            print("❌ Fehler beim Laden der Kabeldaten")
            return
        
        # Rekonstruiere
        print("🔄 Rekonstruiere Kabel...")
        interface.reconstruct_current_cable()
        cable = interface.cables['validation_cable']
        
    else:
        # Verwende vorhandenes Kabel-Objekt
        cable = cable_name_or_file
    
    # Erstelle Validator
    print("📐 Analysiere geometrische Elemente...")
    validator = GeometricElementsValidator(cable)
    
    # Zeige Bericht
    validator.print_validation_report()
    
    # Visualisierung
    print("🖼️ Erstelle Visualisierung...")
    validator.visualize_geometric_elements(interactive=True)
    
    return validator

if __name__ == "__main__":
    # Teste mit verschiedenen Kabeln
    test_files = [
        'power_cable_data.csv',
        'network_cable_data.csv', 
        'fiber_optic_data.csv'
    ]
    
    for file in test_files:
        try:
            print(f"\n🔌 Validiere {file}...")
            validator = validate_cable_reconstruction(file)
            input("Drücken Sie Enter für das nächste Kabel...")
        except Exception as e:
            print(f"❌ Fehler bei {file}: {e}")
