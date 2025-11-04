"""
Kabel Geometrie Rekonstruktion
==============================

System zum Import und zur Rekonstruktion von Kabelgeometrien aus Punktdaten.
Die Elemente werden intelligent geordnet, um das ursprüngliche Kabel zu rekonstruieren.
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import plotly.graph_objects as go
from geometry_file_reader import GeometryFileReader
from pathlib import Path
from scipy.spatial.distance import cdist
from scipy.optimize import linear_sum_assignment
import networkx as nx

class CablePoint:
    """Repräsentiert einen Punkt im Kabel mit zusätzlichen Eigenschaften"""
    def __init__(self, x, y, z, index=None, properties=None):
        self.x = x
        self.y = y
        self.z = z
        self.index = index
        self.properties = properties or {}
        self.next_point = None
        self.prev_point = None
        
    def __repr__(self):
        return f"CablePoint({self.x:.3f}, {self.y:.3f}, {self.z:.3f}, idx={self.index})"
    
    def distance_to(self, other):
        """Berechnet Euklidische Distanz zu einem anderen Punkt"""
        return np.sqrt((self.x - other.x)**2 + (self.y - other.y)**2 + (self.z - other.z)**2)
    
    def vector_to(self, other):
        """Vektor von diesem Punkt zu einem anderen"""
        return np.array([other.x - self.x, other.y - self.y, other.z - self.z])

class CableSegment:
    """Repräsentiert ein Kabelsegment zwischen zwei Punkten"""
    def __init__(self, start_point, end_point):
        self.start = start_point
        self.end = end_point
        self.length = start_point.distance_to(end_point)
        self.direction = start_point.vector_to(end_point)
        if self.length > 0:
            self.direction = self.direction / self.length  # Normalisieren
        
    def __repr__(self):
        return f"CableSegment(length={self.length:.3f})"

class CableGeometry:
    """Hauptklasse für Kabelgeometrie-Rekonstruktion"""
    
    def __init__(self):
        self.points = []
        self.ordered_points = []
        self.segments = []
        self.total_length = 0
        self.curvature_points = []
        
    def load_from_file(self, filepath):
        """Lädt Geometriedaten aus einer Datei"""
        reader = GeometryFileReader()
        result = reader.read_file(filepath)
        
        # Konvertiere zu CablePoint-Objekten
        self.points = []
        for i, vector in enumerate(result['vectors_3d']):
            point = CablePoint(vector.x, vector.y, vector.z, index=i)
            self.points.append(point)
            
        print(f"Geladen: {len(self.points)} Kabelpunkte aus {filepath}")
        return len(self.points)
    
    def add_points_manually(self, point_data):
        """Fügt Punkte manuell hinzu"""
        self.points = []
        for i, (x, y, z) in enumerate(point_data):
            point = CablePoint(x, y, z, index=i)
            self.points.append(point)
    
    def find_cable_endpoints(self):
        """Findet die Start- und Endpunkte des Kabels"""
        if len(self.points) < 2:
            return None, None
            
        # Berechne für jeden Punkt die Summe der Distanzen zu allen anderen
        point_isolation_scores = []
        
        for point in self.points:
            # Finde die zwei nächsten Nachbarn
            distances = [point.distance_to(other) for other in self.points if other != point]
            distances.sort()
            
            # Score basiert auf der Distanz zu den nächsten Nachbarn
            # Endpunkte haben typischerweise nur einen nahen Nachbarn
            if len(distances) >= 2:
                isolation_score = distances[1] - distances[0]  # Differenz zu 1. und 2. nächstem Nachbarn
            else:
                isolation_score = distances[0] if distances else float('inf')
                
            point_isolation_scores.append((isolation_score, point))
        
        # Sortiere nach Isolation Score (höchster Score = wahrscheinlichster Endpunkt)
        point_isolation_scores.sort(key=lambda x: x[0], reverse=True)
        
        # Die zwei isoliertesten Punkte sind wahrscheinlich die Endpunkte
        endpoint1 = point_isolation_scores[0][1]
        endpoint2 = point_isolation_scores[1][1]
        
        return endpoint1, endpoint2
    
    def order_points_along_cable(self, method="nearest_neighbor"):
        """Ordnet die Punkte entlang des Kabelverlaufs"""
        if len(self.points) < 2:
            self.ordered_points = self.points.copy()
            return
        
        if method == "nearest_neighbor":
            self._order_by_nearest_neighbor()
        elif method == "minimum_spanning_tree":
            self._order_by_minimum_spanning_tree()
        elif method == "shortest_path":
            self._order_by_shortest_path()
        else:
            raise ValueError(f"Unbekannte Methode: {method}")
    
    def _order_by_nearest_neighbor(self):
        """Ordnet Punkte durch Nearest-Neighbor-Algorithmus"""
        start_point, end_point = self.find_cable_endpoints()
        
        if start_point is None:
            self.ordered_points = self.points.copy()
            return
            
        # Beginne mit dem Startpunkt
        current_point = start_point
        self.ordered_points = [current_point]
        remaining_points = [p for p in self.points if p != current_point]
        
        # Verlinke Punkte durch nächste Nachbarn
        while remaining_points:
            # Finde nächsten Punkt
            distances = [(current_point.distance_to(p), p) for p in remaining_points]
            distances.sort()
            
            next_point = distances[0][1]
            
            # Verlinke die Punkte
            current_point.next_point = next_point
            next_point.prev_point = current_point
            
            self.ordered_points.append(next_point)
            remaining_points.remove(next_point)
            current_point = next_point
    
    def _order_by_minimum_spanning_tree(self):
        """Ordnet Punkte durch Minimum Spanning Tree"""
        if len(self.points) < 2:
            self.ordered_points = self.points.copy()
            return
            
        # Erstelle Distanzmatrix
        n = len(self.points)
        distances = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    distances[i][j] = self.points[i].distance_to(self.points[j])
        
        # Erstelle Graph
        G = nx.Graph()
        for i in range(n):
            G.add_node(i)
            
        for i in range(n):
            for j in range(i+1, n):
                G.add_edge(i, j, weight=distances[i][j])
        
        # Finde Minimum Spanning Tree
        mst = nx.minimum_spanning_tree(G)
        
        # Finde Endpunkte (Knoten mit Grad 1)
        degrees = dict(mst.degree())
        endpoints = [node for node, degree in degrees.items() if degree == 1]
        
        if len(endpoints) >= 2:
            start_idx = endpoints[0]
        else:
            start_idx = 0
            
        # Durchlaufe den MST von einem Endpunkt aus
        visited = set()
        path = []
        
        def dfs_path(node):
            if node in visited:
                return
            visited.add(node)
            path.append(node)
            
            for neighbor in mst.neighbors(node):
                if neighbor not in visited:
                    dfs_path(neighbor)
        
        dfs_path(start_idx)
        
        # Ordne Punkte nach dem gefundenen Pfad
        self.ordered_points = [self.points[i] for i in path]
        
        # Verlinke die Punkte
        for i in range(len(self.ordered_points) - 1):
            self.ordered_points[i].next_point = self.ordered_points[i + 1]
            self.ordered_points[i + 1].prev_point = self.ordered_points[i]
    
    def _order_by_shortest_path(self):
        """Ordnet Punkte durch kürzesten Pfad-Algorithmus"""
        # Vereinfachte Version - nutzt nearest neighbor
        self._order_by_nearest_neighbor()
    
    def create_cable_segments(self):
        """Erstellt Kabelsegmente aus geordneten Punkten"""
        self.segments = []
        
        for i in range(len(self.ordered_points) - 1):
            segment = CableSegment(self.ordered_points[i], self.ordered_points[i + 1])
            self.segments.append(segment)
        
        self.total_length = sum(segment.length for segment in self.segments)
        print(f"Erstellt: {len(self.segments)} Kabelsegmente, Gesamtlänge: {self.total_length:.3f}")
    
    def calculate_curvature(self):
        """Berechnet Krümmung entlang des Kabels"""
        self.curvature_points = []
        
        if len(self.ordered_points) < 3:
            return
        
        for i in range(1, len(self.ordered_points) - 1):
            prev_point = self.ordered_points[i - 1]
            curr_point = self.ordered_points[i]
            next_point = self.ordered_points[i + 1]
            
            # Vektoren zu den Nachbarpunkten
            v1 = prev_point.vector_to(curr_point)
            v2 = curr_point.vector_to(next_point)
            
            # Normalisiere die Vektoren
            v1_norm = np.linalg.norm(v1)
            v2_norm = np.linalg.norm(v2)
            
            if v1_norm > 0 and v2_norm > 0:
                v1 = v1 / v1_norm
                v2 = v2 / v2_norm
                
                # Berechne Winkel zwischen den Vektoren
                cos_angle = np.clip(np.dot(v1, v2), -1.0, 1.0)
                angle = np.arccos(cos_angle)
                
                # Krümmung ist approximativ der Winkel geteilt durch die Segmentlänge
                avg_segment_length = (v1_norm + v2_norm) / 2
                curvature = angle / avg_segment_length if avg_segment_length > 0 else 0
                
                curr_point.properties['curvature'] = curvature
                curr_point.properties['angle'] = np.degrees(angle)
                
                if curvature > 0.1:  # Schwellwert für signifikante Krümmung
                    self.curvature_points.append(curr_point)
    
    def detect_cable_features(self):
        """Erkennt besondere Kabelmerkmale wie Biegungen, Wendepunkte"""
        features = {
            'sharp_bends': [],
            'gentle_curves': [],
            'straight_sections': []
        }
        
        if not self.ordered_points:
            return features
        
        # Analysiere Segmente auf Merkmale
        for i, point in enumerate(self.ordered_points):
            curvature = point.properties.get('curvature', 0)
            
            if curvature > 0.2:  # Scharfe Biegung
                features['sharp_bends'].append((i, point))
            elif curvature > 0.05:  # Sanfte Kurve
                features['gentle_curves'].append((i, point))
            else:  # Gerade Sektion
                features['straight_sections'].append((i, point))
        
        return features
    
    def visualize_cable_reconstruction(self, show_points=True, show_segments=True, 
                                     show_curvature=True, interactive=True):
        """Visualisiert die rekonstruierte Kabelgeometrie"""
        if not self.ordered_points:
            print("Keine geordneten Punkte verfügbar. Führen Sie zuerst order_points_along_cable() aus.")
            return
        
        if interactive:
            self._visualize_plotly(show_points, show_segments, show_curvature)
        else:
            self._visualize_matplotlib(show_points, show_segments, show_curvature)
    
    def _visualize_plotly(self, show_points, show_segments, show_curvature):
        """Interaktive Plotly-Visualisierung"""
        fig = go.Figure()
        
        # Kabelpunkte
        if show_points:
            x_coords = [p.x for p in self.ordered_points]
            y_coords = [p.y for p in self.ordered_points]
            z_coords = [p.z for p in self.ordered_points]
            
            # Farbe basierend auf Reihenfolge
            colors = list(range(len(self.ordered_points)))
            
            fig.add_trace(go.Scatter3d(
                x=x_coords, y=y_coords, z=z_coords,
                mode='markers',
                marker=dict(
                    size=8,
                    color=colors,
                    colorscale='Viridis',
                    colorbar=dict(title="Punkt-Reihenfolge"),
                    showscale=True
                ),
                name='Kabelpunkte',
                hovertemplate='Punkt %{text}<br>(%{x:.3f}, %{y:.3f}, %{z:.3f})<extra></extra>',
                text=[f"{i}" for i in range(len(self.ordered_points))]
            ))
        
        # Kabelverbindungen
        if show_segments and len(self.ordered_points) > 1:
            x_line = []
            y_line = []
            z_line = []
            
            for point in self.ordered_points:
                x_line.append(point.x)
                y_line.append(point.y)
                z_line.append(point.z)
            
            fig.add_trace(go.Scatter3d(
                x=x_line, y=y_line, z=z_line,
                mode='lines',
                line=dict(width=6, color='red'),
                name='Kabelverbindung',
                hoverinfo='skip'
            ))
        
        # Krümmungspunkte hervorheben
        if show_curvature and self.curvature_points:
            x_curv = [p.x for p in self.curvature_points]
            y_curv = [p.y for p in self.curvature_points]
            z_curv = [p.z for p in self.curvature_points]
            
            fig.add_trace(go.Scatter3d(
                x=x_curv, y=y_curv, z=z_curv,
                mode='markers',
                marker=dict(
                    size=12,
                    color='yellow',
                    symbol='diamond',
                    line=dict(width=2, color='black')
                ),
                name='Krümmungspunkte',
                hovertemplate='Krümmung: %{text:.3f}<extra></extra>',
                text=[f"{p.properties.get('curvature', 0):.3f}" for p in self.curvature_points]
            ))
        
        fig.update_layout(
            title='Rekonstruierte Kabelgeometrie',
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
    
    def _visualize_matplotlib(self, show_points, show_segments, show_curvature):
        """Matplotlib-Visualisierung"""
        fig = plt.figure(figsize=(15, 10))
        
        # 3D Plot
        ax1 = fig.add_subplot(221, projection='3d')
        
        if show_points:
            x_coords = [p.x for p in self.ordered_points]
            y_coords = [p.y for p in self.ordered_points]
            z_coords = [p.z for p in self.ordered_points]
            
            # Farbcodierung nach Reihenfolge
            colors = plt.cm.viridis(np.linspace(0, 1, len(self.ordered_points)))
            ax1.scatter(x_coords, y_coords, z_coords, c=colors, s=50, alpha=0.8)
            
            # Nummerierung der Punkte
            for i, point in enumerate(self.ordered_points[:10]):  # Zeige nur erste 10 Nummern
                ax1.text(point.x, point.y, point.z, f'{i}', fontsize=8)
        
        if show_segments and len(self.ordered_points) > 1:
            x_line = [p.x for p in self.ordered_points]
            y_line = [p.y for p in self.ordered_points]
            z_line = [p.z for p in self.ordered_points]
            ax1.plot(x_line, y_line, z_line, 'r-', linewidth=2, alpha=0.8)
        
        if show_curvature and self.curvature_points:
            x_curv = [p.x for p in self.curvature_points]
            y_curv = [p.y for p in self.curvature_points]
            z_curv = [p.z for p in self.curvature_points]
            ax1.scatter(x_curv, y_curv, z_curv, c='yellow', s=100, marker='D', 
                       edgecolors='black', alpha=0.9)
        
        ax1.set_xlabel('X')
        ax1.set_ylabel('Y')
        ax1.set_zlabel('Z')
        ax1.set_title('3D Kabelrekonstruktion')
        
        # Seitenansichten
        ax2 = fig.add_subplot(222)
        if show_points:
            ax2.scatter([p.x for p in self.ordered_points], [p.y for p in self.ordered_points], 
                       c=colors, s=30, alpha=0.8)
        if show_segments:
            ax2.plot([p.x for p in self.ordered_points], [p.y for p in self.ordered_points], 
                    'r-', linewidth=2, alpha=0.8)
        ax2.set_xlabel('X')
        ax2.set_ylabel('Y')
        ax2.set_title('XY-Ansicht')
        ax2.grid(True, alpha=0.3)
        
        ax3 = fig.add_subplot(223)
        if show_points:
            ax3.scatter([p.x for p in self.ordered_points], [p.z for p in self.ordered_points], 
                       c=colors, s=30, alpha=0.8)
        if show_segments:
            ax3.plot([p.x for p in self.ordered_points], [p.z for p in self.ordered_points], 
                    'r-', linewidth=2, alpha=0.8)
        ax3.set_xlabel('X')
        ax3.set_ylabel('Z')
        ax3.set_title('XZ-Ansicht')
        ax3.grid(True, alpha=0.3)
        
        # Krümmungsdiagramm
        ax4 = fig.add_subplot(224)
        if len(self.ordered_points) > 2:
            curvatures = [p.properties.get('curvature', 0) for p in self.ordered_points]
            ax4.plot(range(len(curvatures)), curvatures, 'b-', marker='o', markersize=4)
            ax4.set_xlabel('Punkt Index')
            ax4.set_ylabel('Krümmung')
            ax4.set_title('Krümmungsverlauf')
            ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()
    
    def export_cable_data(self, filepath):
        """Exportiert die rekonstruierten Kabeldaten"""
        if not self.ordered_points:
            print("Keine Daten zum Exportieren verfügbar.")
            return
        
        data = {
            'cable_info': {
                'total_points': len(self.ordered_points),
                'total_segments': len(self.segments),
                'total_length': self.total_length,
                'curvature_points': len(self.curvature_points)
            },
            'points': [],
            'segments': []
        }
        
        # Punkte exportieren
        for i, point in enumerate(self.ordered_points):
            point_data = {
                'index': i,
                'coordinates': [point.x, point.y, point.z],
                'properties': point.properties
            }
            data['points'].append(point_data)
        
        # Segmente exportieren
        for i, segment in enumerate(self.segments):
            segment_data = {
                'index': i,
                'start_point': self.ordered_points.index(segment.start),
                'end_point': self.ordered_points.index(segment.end),
                'length': segment.length,
                'direction': segment.direction.tolist()
            }
            data['segments'].append(segment_data)
        
        # Als JSON speichern
        import json
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"Kabeldaten exportiert nach: {filepath}")
    
    def get_cable_statistics(self):
        """Berechnet und gibt Kabelstatistiken zurück"""
        if not self.ordered_points:
            return {}
        
        stats = {
            'total_points': len(self.ordered_points),
            'total_segments': len(self.segments),
            'total_length': self.total_length,
            'curvature_points': len(self.curvature_points)
        }
        
        if self.segments:
            segment_lengths = [s.length for s in self.segments]
            stats.update({
                'avg_segment_length': np.mean(segment_lengths),
                'min_segment_length': np.min(segment_lengths),
                'max_segment_length': np.max(segment_lengths),
                'segment_length_std': np.std(segment_lengths)
            })
        
        if self.curvature_points:
            curvatures = [p.properties.get('curvature', 0) for p in self.curvature_points]
            stats.update({
                'avg_curvature': np.mean(curvatures),
                'max_curvature': np.max(curvatures),
                'curvature_std': np.std(curvatures)
            })
        
        return stats

def create_sample_cable_data():
    """Erstellt Beispiel-Kabeldaten für Tests"""
    # Helix-förmiges Kabel
    t = np.linspace(0, 4*np.pi, 50)
    x = 2 * np.cos(t)
    y = 2 * np.sin(t)
    z = 0.5 * t
    
    # Füge etwas Rauschen hinzu
    noise_level = 0.1
    x += np.random.normal(0, noise_level, len(x))
    y += np.random.normal(0, noise_level, len(y))
    z += np.random.normal(0, noise_level, len(z))
    
    # Mische die Reihenfolge der Punkte
    points = list(zip(x, y, z))
    np.random.shuffle(points)
    
    return points

if __name__ == "__main__":
    print("Kabel Geometrie Rekonstruktion")
    print("=" * 40)
    
    # Erstelle Beispieldaten
    print("Erstelle Beispiel-Kabeldaten...")
    sample_points = create_sample_cable_data()
    
    # Initialisiere Kabelgeometrie
    cable = CableGeometry()
    cable.add_points_manually(sample_points)
    
    print(f"Geladen: {len(cable.points)} ungeordnete Kabelpunkte")
    
    # Ordne Punkte entlang des Kabels
    print("Ordne Punkte entlang des Kabelverlaufs...")
    cable.order_points_along_cable(method="minimum_spanning_tree")
    
    # Erstelle Segmente
    print("Erstelle Kabelsegmente...")
    cable.create_cable_segments()
    
    # Berechne Krümmung
    print("Berechne Krümmung...")
    cable.calculate_curvature()
    
    # Erkenne Merkmale
    features = cable.detect_cable_features()
    print(f"Erkannte Merkmale:")
    print(f"  - Scharfe Biegungen: {len(features['sharp_bends'])}")
    print(f"  - Sanfte Kurven: {len(features['gentle_curves'])}")
    print(f"  - Gerade Abschnitte: {len(features['straight_sections'])}")
    
    # Statistiken
    stats = cable.get_cable_statistics()
    print(f"\nKabelstatistiken:")
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.3f}")
        else:
            print(f"  {key}: {value}")
    
    # Visualisierung
    print("\nVisualisiere rekonstruierte Kabelgeometrie...")
    cable.visualize_cable_reconstruction(interactive=True)
    
    # Export
    cable.export_cable_data("reconstructed_cable.json")
    
    print("Kabelrekonstruktion abgeschlossen!")
