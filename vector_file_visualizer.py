"""
Geometry from Input Files - 3D Vector Visualization
===================================================

Dieses Skript liest Geometriedaten aus Eingabedateien und stellt sie als Raumvektoren dar.
Unterstützte Formate: CSV, JSON, TXT, OBJ, PLY, STL
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import plotly.graph_objects as go
import plotly.express as px
from geometry_file_reader import GeometryFileReader
import os
from pathlib import Path
import matplotlib.cm as cm

# Vector classes
class Vector2D:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    
    def __repr__(self):
        return f"Vector2D({self.x}, {self.y})"
    
    def magnitude(self):
        return np.sqrt(self.x**2 + self.y**2)
    
    def normalize(self):
        mag = self.magnitude()
        if mag == 0:
            return Vector2D(0, 0)
        return Vector2D(self.x/mag, self.y/mag)

class Vector3D:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
    
    def __repr__(self):
        return f"Vector3D({self.x}, {self.y}, {self.z})"
    
    def magnitude(self):
        return np.sqrt(self.x**2 + self.y**2 + self.z**2)
    
    def normalize(self):
        mag = self.magnitude()
        if mag == 0:
            return Vector3D(0, 0, 0)
        return Vector3D(self.x/mag, self.y/mag, self.z/mag)

def visualize_geometry_from_file(file_path):
    """Visualisiere Geometrie aus einer Datei als Raumvektoren"""
    reader = GeometryFileReader()
    
    try:
        # Datei lesen
        result = reader.read_file(file_path)
        vectors_3d = result['vectors_3d']
        file_format = result['format']
        
        if not vectors_3d:
            print(f"Keine Vektoren in der Datei {file_path} gefunden.")
            return
            
        print(f"Geladen: {len(vectors_3d)} Raumvektoren aus {file_format.upper()}-Datei")
        
        # 3D Visualisierung mit matplotlib
        fig = plt.figure(figsize=(18, 6))
        
        # Plot 1: Vektoren als Pfeile vom Ursprung
        ax1 = fig.add_subplot(131, projection='3d')
        
        # Farbemap erstellen
        colors = cm.get_cmap('viridis')(np.linspace(0, 1, len(vectors_3d)))
        
        for i, vector in enumerate(vectors_3d):
            # Vektor als Pfeil vom Ursprung
            ax1.quiver(0, 0, 0, vector.x, vector.y, vector.z,
                      color=colors[i], arrow_length_ratio=0.1, 
                      linewidth=2, alpha=0.8)
            
            # Endpunkt markieren
            ax1.scatter([vector.x], [vector.y], [vector.z], 
                       color=colors[i], s=50, alpha=0.9)
        
        ax1.set_xlabel('X')
        ax1.set_ylabel('Y')
        ax1.set_zlabel('Z')
        ax1.set_title(f'Raumvektoren als Pfeile\n({file_format.upper()})')
        
        # Plot 2: Nur Endpunkte als 3D-Punktwolke
        ax2 = fig.add_subplot(132, projection='3d')
        
        x_coords = [v.x for v in vectors_3d]
        y_coords = [v.y for v in vectors_3d]
        z_coords = [v.z for v in vectors_3d]
        
        scatter = ax2.scatter(x_coords, y_coords, z_coords, 
                             c=range(len(vectors_3d)), cmap='viridis', 
                             s=100, alpha=0.8)
        
        # Verbindungslinien zwischen aufeinanderfolgenden Punkten
        if len(vectors_3d) > 1:
            ax2.plot(x_coords, y_coords, z_coords, 
                    'gray', alpha=0.5, linewidth=1, linestyle='--')
        
        ax2.set_xlabel('X')
        ax2.set_ylabel('Y') 
        ax2.set_zlabel('Z')
        ax2.set_title('3D Punktwolke\n(verbunden)')
        
        # Plot 3: Magnitude Visualisierung
        ax3 = fig.add_subplot(133, projection='3d')
        
        magnitudes = [v.magnitude() for v in vectors_3d]
        max_mag = max(magnitudes) if magnitudes else 1
        
        # Normalisierte Größen für die Darstellung
        normalized_sizes = [(mag/max_mag) * 200 + 50 for mag in magnitudes]
        
        scatter3 = ax3.scatter(x_coords, y_coords, z_coords,
                              s=normalized_sizes, c=magnitudes, 
                              cmap='plasma', alpha=0.8)
        
        # Colorbar für Magnitude
        plt.colorbar(scatter3, ax=ax3, shrink=0.5, label='Magnitude')
        
        ax3.set_xlabel('X')
        ax3.set_ylabel('Y')
        ax3.set_zlabel('Z')
        ax3.set_title('Magnitude Visualisierung')
        
        # Achsenlimits anpassen
        all_coords = x_coords + y_coords + z_coords
        if all_coords:
            coord_range = max(all_coords) - min(all_coords)
            center = (max(all_coords) + min(all_coords)) / 2
            limit = coord_range * 0.6
            
            for ax in [ax1, ax2, ax3]:
                ax.set_xlim(center - limit, center + limit)
                ax.set_ylim(center - limit, center + limit)
                ax.set_zlim(center - limit, center + limit)
        
        plt.tight_layout()
        plt.show()
        
        # Zusätzliche Statistiken ausgeben
        print(f"\nStatistiken der Raumvektoren:")
        print(f"Anzahl Vektoren: {len(vectors_3d)}")
        print(f"Durchschnittliche Magnitude: {np.mean(magnitudes):.3f}")
        print(f"Maximale Magnitude: {max(magnitudes):.3f}")
        print(f"Minimale Magnitude: {min(magnitudes):.3f}")
        
        # Koordinatenbereiche
        print(f"\nKoordinatenbereiche:")
        print(f"X: {min(x_coords):.3f} bis {max(x_coords):.3f}")
        print(f"Y: {min(y_coords):.3f} bis {max(y_coords):.3f}")
        print(f"Z: {min(z_coords):.3f} bis {max(z_coords):.3f}")
        
        return vectors_3d
        
    except Exception as e:
        print(f"Fehler beim Visualisieren der Datei {file_path}: {e}")
        return []

def visualize_multiple_files_comparison(file_paths):
    """Vergleichende Visualisierung mehrerer Geometriedateien"""
    reader = GeometryFileReader()
    all_datasets = []
    
    # Alle Dateien laden
    for file_path in file_paths:
        try:
            result = reader.read_file(file_path)
            if result['vectors_3d']:
                all_datasets.append({
                    'name': Path(file_path).name,
                    'vectors': result['vectors_3d'],
                    'format': result['format']
                })
        except Exception as e:
            print(f"Konnte {file_path} nicht laden: {e}")
    
    if not all_datasets:
        print("Keine gültigen Dateien gefunden.")
        return
    
    # Matplotlib Visualisierung
    fig = plt.figure(figsize=(15, 10))
    ax = fig.add_subplot(111, projection='3d')
    
    colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray']
    
    for i, dataset in enumerate(all_datasets):
        vectors = dataset['vectors']
        color = colors[i % len(colors)]
        
        # Vektoren als Pfeile
        for vector in vectors:
            ax.quiver(0, 0, 0, vector.x, vector.y, vector.z,
                     color=color, arrow_length_ratio=0.1, 
                     linewidth=2, alpha=0.7)
        
        # Endpunkte
        x_coords = [v.x for v in vectors]
        y_coords = [v.y for v in vectors]
        z_coords = [v.z for v in vectors]
        
        ax.scatter(x_coords, y_coords, z_coords,
                  color=color, s=60, alpha=0.8, label=dataset['name'])
    
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    ax.set_title('Vergleichende Raumvektor-Visualisierung')
    ax.legend()
    
    plt.show()
    
    # Zusätzlich: Interaktive Plotly Visualisierung
    fig_plotly = go.Figure()
    
    for i, dataset in enumerate(all_datasets):
        vectors = dataset['vectors']
        color = colors[i % len(colors)]
        
        # Vektoren als Pfeile
        for j, vector in enumerate(vectors):
            fig_plotly.add_trace(go.Scatter3d(
                x=[0, vector.x],
                y=[0, vector.y],
                z=[0, vector.z],
                mode='lines+markers',
                line=dict(color=color, width=4),
                marker=dict(size=[3, 8], color=color),
                name=f"{dataset['name']} V{j+1}" if j == 0 else "",
                showlegend=(j == 0),
                hovertemplate=f"Datei: {dataset['name']}<br>" +
                             f"Vektor {j+1}<br>" +
                             f"({vector.x:.2f}, {vector.y:.2f}, {vector.z:.2f})<br>" +
                             f"Magnitude: {vector.magnitude():.2f}<extra></extra>"
            ))
    
    fig_plotly.update_layout(
        title='Interaktive Raumvektor-Visualisierung aus mehreren Dateien',
        scene=dict(
            xaxis_title='X',
            yaxis_title='Y',
            zaxis_title='Z',
            aspectmode='cube'
        ),
        width=1000,
        height=800
    )
    
    fig_plotly.show()

def analyze_vector_relationships(file_path):
    """Analysiert Beziehungen zwischen Raumvektoren aus einer Datei"""
    reader = GeometryFileReader()
    
    try:
        result = reader.read_file(file_path)
        vectors_3d = result['vectors_3d']
        
        if len(vectors_3d) < 2:
            print("Mindestens 2 Vektoren für Beziehungsanalyse erforderlich.")
            return
            
        print(f"Analyse von {len(vectors_3d)} Raumvektoren:")
        print("=" * 50)
        
        # Paarweise Analyse
        for i in range(len(vectors_3d)):
            for j in range(i + 1, len(vectors_3d)):
                v1 = vectors_3d[i]
                v2 = vectors_3d[j]
                
                # Skalarprodukt
                dot_product = v1.x*v2.x + v1.y*v2.y + v1.z*v2.z
                
                # Winkel zwischen Vektoren
                mag1, mag2 = v1.magnitude(), v2.magnitude()
                if mag1 > 0 and mag2 > 0:
                    cos_angle = dot_product / (mag1 * mag2)
                    cos_angle = max(-1, min(1, cos_angle))  # Bereich [-1, 1]
                    angle_rad = np.arccos(cos_angle)
                    angle_deg = np.degrees(angle_rad)
                else:
                    angle_deg = 0
                
                # Kreuzprodukt (Vektor)
                cross_x = v1.y*v2.z - v1.z*v2.y
                cross_y = v1.z*v2.x - v1.x*v2.z
                cross_z = v1.x*v2.y - v1.y*v2.x
                cross_magnitude = np.sqrt(cross_x**2 + cross_y**2 + cross_z**2)
                
                print(f"\nVektor {i+1} zu Vektor {j+1}:")
                print(f"  V{i+1} = {v1}")
                print(f"  V{j+1} = {v2}")
                print(f"  Skalarprodukt: {dot_product:.3f}")
                print(f"  Winkel: {angle_deg:.1f}°")
                print(f"  Kreuzprodukt Magnitude: {cross_magnitude:.3f}")
                
                if abs(dot_product) < 1e-6:
                    print(f"  → Vektoren sind orthogonal!")
                elif abs(angle_deg) < 1:
                    print(f"  → Vektoren sind parallel!")
                elif abs(angle_deg - 180) < 1:
                    print(f"  → Vektoren sind antiparallel!")
        
        # Visualisierung der Beziehungen
        fig = plt.figure(figsize=(18, 6))
        
        # Plot 1: Alle Vektoren
        ax1 = fig.add_subplot(131, projection='3d')
        colors = cm.get_cmap('tab10')(np.linspace(0, 1, len(vectors_3d)))
        
        for i, vector in enumerate(vectors_3d):
            ax1.quiver(0, 0, 0, vector.x, vector.y, vector.z,
                      color=colors[i], arrow_length_ratio=0.1,
                      linewidth=3, label=f'V{i+1}')
            
        ax1.set_xlabel('X')
        ax1.set_ylabel('Y')
        ax1.set_zlabel('Z')
        ax1.set_title('Alle Raumvektoren')
        if len(vectors_3d) <= 10:  # Nur Legende zeigen wenn nicht zu viele Vektoren
            ax1.legend()
        
        # Plot 2: Magnitude Vergleich
        ax2 = fig.add_subplot(132)
        magnitudes = [v.magnitude() for v in vectors_3d]
        bars = ax2.bar(range(1, len(vectors_3d) + 1), magnitudes, 
                      color=colors[:len(vectors_3d)])
        ax2.set_xlabel('Vektor')
        ax2.set_ylabel('Magnitude')
        ax2.set_title('Vektor Magnitudes')
        ax2.set_xticks(range(1, len(vectors_3d) + 1))
        
        # Werte auf Balken anzeigen
        for i, bar in enumerate(bars):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                    f'{magnitudes[i]:.2f}', ha='center', va='bottom')
        
        # Plot 3: Winkel Matrix
        ax3 = fig.add_subplot(133)
        n = len(vectors_3d)
        angle_matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    v1 = vectors_3d[i]
                    v2 = vectors_3d[j]
                    dot_product = v1.x*v2.x + v1.y*v2.y + v1.z*v2.z
                    mag1, mag2 = v1.magnitude(), v2.magnitude()
                    if mag1 > 0 and mag2 > 0:
                        cos_angle = dot_product / (mag1 * mag2)
                        cos_angle = max(-1, min(1, cos_angle))
                        angle_matrix[i][j] = np.degrees(np.arccos(cos_angle))
        
        im = ax3.imshow(angle_matrix, cmap='viridis', interpolation='nearest')
        ax3.set_xlabel('Vektor')
        ax3.set_ylabel('Vektor')
        ax3.set_title('Winkel Matrix (Grad)')
        ax3.set_xticks(range(n))
        ax3.set_yticks(range(n))
        ax3.set_xticklabels([f'V{i+1}' for i in range(n)])
        ax3.set_yticklabels([f'V{i+1}' for i in range(n)])
        
        # Werte in Matrix anzeigen (nur wenn nicht zu viele Vektoren)
        if n <= 8:
            for i in range(n):
                for j in range(n):
                    if i != j:
                        ax3.text(j, i, f'{angle_matrix[i][j]:.0f}°',
                                ha='center', va='center', color='white', fontsize=8)
        
        plt.colorbar(im, ax=ax3)
        plt.tight_layout()
        plt.show()
        
    except Exception as e:
        print(f"Fehler bei der Vektoranalyse: {e}")

def interactive_file_browser():
    """Interaktiver Dateibrowser für Geometriedateien"""
    print("Interaktiver Geometriedatei-Browser")
    print("===================================")
    
    # Suche nach unterstützten Dateien im aktuellen Verzeichnis
    supported_extensions = ['.csv', '.json', '.txt', '.obj', '.ply', '.stl']
    current_dir = Path('.')
    
    found_files = []
    for ext in supported_extensions:
        found_files.extend(current_dir.glob(f'*{ext}'))
    
    if not found_files:
        print("Keine unterstützten Geometriedateien gefunden.")
        print(f"Unterstützte Formate: {', '.join(supported_extensions)}")
        return
    
    print(f"Gefundene Dateien:")
    for i, file in enumerate(found_files, 1):
        print(f"{i}: {file.name}")
    
    print("\nOptionen:")
    print("- Nummer eingeben für einzelne Datei")
    print("- 'all' für alle Dateien")
    print("- 'compare' für Vergleichsvisualisierung")
    print("- 'analyze' + Nummer für Beziehungsanalyse")
    print("- 'quit' zum Beenden")
    
    while True:
        choice = input("\nEingabe: ").strip().lower()
        
        if choice == 'quit':
            break
        elif choice == 'all':
            for file in found_files:
                print(f"\n--- Visualisiere {file.name} ---")
                visualize_geometry_from_file(str(file))
        elif choice == 'compare':
            visualize_multiple_files_comparison([str(f) for f in found_files])
        elif choice.startswith('analyze'):
            try:
                parts = choice.split()
                if len(parts) == 2:
                    file_num = int(parts[1]) - 1
                    if 0 <= file_num < len(found_files):
                        analyze_vector_relationships(str(found_files[file_num]))
                    else:
                        print("Ungültige Dateinummer.")
                else:
                    print("Format: 'analyze <nummer>'")
            except ValueError:
                print("Ungültige Eingabe.")
        elif choice.isdigit():
            file_num = int(choice) - 1
            if 0 <= file_num < len(found_files):
                visualize_geometry_from_file(str(found_files[file_num]))
            else:
                print("Ungültige Dateinummer.")
        else:
            print("Ungültige Eingabe.")

def demo_with_sample_files():
    """Demo mit Beispieldateien"""
    print("Erstelle Beispieldateien...")
    reader = GeometryFileReader()
    reader.create_sample_files()
    
    print("\nVisualisiere Beispieldateien als Raumvektoren:")
    print("=" * 50)
    
    sample_files = [
        'sample_vectors.csv',
        'sample_vectors.json', 
        'sample_vectors.txt',
        'sample_tetrahedron.obj'
    ]
    
    for filename in sample_files:
        if os.path.exists(filename):
            print(f"\n--- {filename} ---")
            vectors = visualize_geometry_from_file(filename)
            
            # Kurze Pause zwischen den Visualisierungen
            input("Drücken Sie Enter für die nächste Datei...")
    
    # Vergleichsvisualisierung
    print("\n--- Vergleichsvisualisierung aller Dateien ---")
    existing_files = [f for f in sample_files if os.path.exists(f)]
    if len(existing_files) > 1:
        visualize_multiple_files_comparison(existing_files)

if __name__ == "__main__":
    print("Geometrie aus Eingabedateien als Raumvektoren")
    print("=" * 50)
    print()
    
    print("Was möchten Sie tun?")
    print("1: Demo mit Beispieldateien")
    print("2: Interaktiver Dateibrowser")
    print("3: Spezifische Datei laden")
    
    choice = input("Wahl (1-3): ").strip()
    
    if choice == '1':
        demo_with_sample_files()
    elif choice == '2':
        interactive_file_browser()
    elif choice == '3':
        file_path = input("Dateipfad: ").strip()
        if os.path.exists(file_path):
            visualize_geometry_from_file(file_path)
        else:
            print(f"Datei nicht gefunden: {file_path}")
    else:
        print("Ungültige Wahl. Führe Demo aus...")
        demo_with_sample_files()
