"""
Geometrie und Vektor Visualisierung
===================================

Dieses Skript zeigt verschiedene Möglichkeiten, wie man Geometrie aus Importen darstellen kann,
insbesondere Vektoren.
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import plotly.graph_objects as go
import plotly.express as px
from geometry_file_reader import GeometryFileReader
import os
from pathlib import Path

# Klasse für 2D Vektoren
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

# Klasse für 3D Vektoren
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

def visualize_2d_vectors_matplotlib():
    """2D Vektoren mit matplotlib visualisieren"""
    # Vektoren erstellen
    vectors = [
        Vector2D(3, 2),
        Vector2D(-2, 4),
        Vector2D(1, -3),
        Vector2D(-1, -2)
    ]
    
    # Plot erstellen
    fig, ax = plt.subplots(figsize=(10, 8))
    
    # Ursprung
    origin = [0, 0]
    
    # Farben für verschiedene Vektoren
    colors = ['red', 'blue', 'green', 'orange']
    
    for i, vector in enumerate(vectors):
        # Vektor als Pfeil zeichnen
        ax.quiver(origin[0], origin[1], vector.x, vector.y, 
                 angles='xy', scale_units='xy', scale=1, 
                 color=colors[i], width=0.003, label=f'V{i+1}: {vector}')
        
        # Endpunkt markieren
        ax.plot(vector.x, vector.y, 'o', color=colors[i], markersize=8)
        
        # Koordinaten anzeigen
        ax.text(vector.x + 0.1, vector.y + 0.1, f'({vector.x}, {vector.y})', 
                fontsize=10, color=colors[i])
    
    # Plot konfigurieren
    ax.set_xlim(-5, 5)
    ax.set_ylim(-5, 5)
    ax.grid(True, alpha=0.3)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_title('2D Vektor Visualisierung mit matplotlib')
    ax.legend()
    ax.set_aspect('equal')
    
    # Achsen durch den Ursprung
    ax.axhline(y=0, color='k', linewidth=0.5)
    ax.axvline(x=0, color='k', linewidth=0.5)
    
    plt.tight_layout()
    plt.show()

def visualize_3d_vectors_matplotlib():
    """3D Vektoren mit matplotlib visualisieren"""
    # 3D Vektoren erstellen
    vectors = [
        Vector3D(3, 2, 1),
        Vector3D(-2, 4, 3),
        Vector3D(1, -3, 2),
        Vector3D(-1, -2, -1)
    ]
    
    # 3D Plot erstellen
    fig = plt.figure(figsize=(12, 10))
    ax = fig.add_subplot(111, projection='3d')
    
    # Ursprung
    origin = [0, 0, 0]
    
    # Farben
    colors = ['red', 'blue', 'green', 'orange']
    
    for i, vector in enumerate(vectors):
        # 3D Vektor als Pfeil
        ax.quiver(origin[0], origin[1], origin[2], 
                 vector.x, vector.y, vector.z,
                 color=colors[i], arrow_length_ratio=0.1, 
                 linewidth=3, label=f'V{i+1}: {vector}')
        
        # Endpunkt markieren
        ax.scatter(vector.x, vector.y, vector.z, 
                  color=colors[i], s=100)
        
        # Koordinaten anzeigen
        ax.text(vector.x, vector.y, vector.z, 
               f'  ({vector.x}, {vector.y}, {vector.z})', 
               fontsize=9, color=colors[i])
    
    # Plot konfigurieren
    ax.set_xlim(-5, 5)
    ax.set_ylim(-5, 5)
    ax.set_zlim(-5, 5)
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    ax.set_title('3D Vektor Visualisierung mit matplotlib')
    ax.legend()
    
    plt.tight_layout()
    plt.show()

def visualize_vectors_plotly():
    """Interaktive Vektor Visualisierung mit plotly"""
    # 3D Vektoren
    vectors = [
        Vector3D(3, 2, 1),
        Vector3D(-2, 4, 3),
        Vector3D(1, -3, 2),
        Vector3D(-1, -2, -1)
    ]
    
    fig = go.Figure()
    
    colors = ['red', 'blue', 'green', 'orange']
    
    for i, vector in enumerate(vectors):
        # Vektor als Linie vom Ursprung zum Endpunkt
        fig.add_trace(go.Scatter3d(
            x=[0, vector.x],
            y=[0, vector.y], 
            z=[0, vector.z],
            mode='lines+markers',
            line=dict(color=colors[i], width=8),
            marker=dict(size=[5, 10], color=colors[i]),
            name=f'Vector {i+1}',
            text=[f'Origin', f'({vector.x}, {vector.y}, {vector.z})'],
            hovertemplate='%{text}<extra></extra>'
        ))
    
    # Layout konfigurieren
    fig.update_layout(
        title='Interaktive 3D Vektor Visualisierung mit plotly',
        scene=dict(
            xaxis_title='X',
            yaxis_title='Y', 
            zaxis_title='Z',
            aspectmode='cube',
            xaxis=dict(range=[-5, 5]),
            yaxis=dict(range=[-5, 5]),
            zaxis=dict(range=[-5, 5])
        ),
        width=800,
        height=600
    )
    
    fig.show()

def vector_operations_demo():
    """Demonstriere Vektor-Operationen visuell"""
    # Zwei Vektoren definieren
    v1 = Vector2D(3, 2)
    v2 = Vector2D(1, 3)
    
    # Vektoraddition
    v_sum = Vector2D(v1.x + v2.x, v1.y + v2.y)
    
    # Plot erstellen
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Einzelne Vektoren
    ax1.quiver(0, 0, v1.x, v1.y, angles='xy', scale_units='xy', scale=1, 
              color='red', width=0.005, label=f'v1: {v1}')
    ax1.quiver(0, 0, v2.x, v2.y, angles='xy', scale_units='xy', scale=1, 
              color='blue', width=0.005, label=f'v2: {v2}')
    
    ax1.set_xlim(-1, 5)
    ax1.set_ylim(-1, 5)
    ax1.grid(True, alpha=0.3)
    ax1.set_xlabel('X')
    ax1.set_ylabel('Y')
    ax1.set_title('Ursprüngliche Vektoren')
    ax1.legend()
    ax1.set_aspect('equal')
    ax1.axhline(y=0, color='k', linewidth=0.5)
    ax1.axvline(x=0, color='k', linewidth=0.5)
    
    # Vektoraddition visualisieren
    ax2.quiver(0, 0, v1.x, v1.y, angles='xy', scale_units='xy', scale=1, 
              color='red', width=0.005, label=f'v1: {v1}')
    ax2.quiver(v1.x, v1.y, v2.x, v2.y, angles='xy', scale_units='xy', scale=1, 
              color='blue', width=0.005, label=f'v2: {v2}')
    ax2.quiver(0, 0, v_sum.x, v_sum.y, angles='xy', scale_units='xy', scale=1, 
              color='green', width=0.007, label=f'v1 + v2: {v_sum}')
    
    # Parallelogramm zeichnen
    ax2.plot([0, v1.x, v_sum.x, v2.x, 0], [0, v1.y, v_sum.y, v2.y, 0], 
            'k--', alpha=0.5, linewidth=1)
    
    ax2.set_xlim(-1, 6)
    ax2.set_ylim(-1, 6)
    ax2.grid(True, alpha=0.3)
    ax2.set_xlabel('X')
    ax2.set_ylabel('Y')
    ax2.set_title('Vektoraddition (Parallelogramm-Regel)')
    ax2.legend()
    ax2.set_aspect('equal')
    ax2.axhline(y=0, color='k', linewidth=0.5)
    ax2.axvline(x=0, color='k', linewidth=0.5)
    
    plt.tight_layout()
    plt.show()

def geometric_shapes_demo():
    """Zeige verschiedene geometrische Formen"""
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Dreieck aus Vektoren
    triangle_points = np.array([[0, 0], [3, 1], [1, 4], [0, 0]])
    ax1.plot(triangle_points[:, 0], triangle_points[:, 1], 'b-o', linewidth=2, markersize=8)
    ax1.fill(triangle_points[:-1, 0], triangle_points[:-1, 1], alpha=0.3, color='blue')
    ax1.set_title('Dreieck aus Vektoren')
    ax1.grid(True, alpha=0.3)
    ax1.set_aspect('equal')
    
    # 2. Kreis
    theta = np.linspace(0, 2*np.pi, 100)
    radius = 2
    x_circle = radius * np.cos(theta)
    y_circle = radius * np.sin(theta)
    ax2.plot(x_circle, y_circle, 'r-', linewidth=2)
    ax2.fill(x_circle, y_circle, alpha=0.3, color='red')
    ax2.set_title('Kreis')
    ax2.grid(True, alpha=0.3)
    ax2.set_aspect('equal')
    
    # 3. Rechteck
    rect_points = np.array([[0, 0], [4, 0], [4, 2], [0, 2], [0, 0]])
    ax3.plot(rect_points[:, 0], rect_points[:, 1], 'g-o', linewidth=2, markersize=8)
    ax3.fill(rect_points[:-1, 0], rect_points[:-1, 1], alpha=0.3, color='green')
    ax3.set_title('Rechteck')
    ax3.grid(True, alpha=0.3)
    ax3.set_aspect('equal')
    
    # 4. Polygon (Pentagramm)
    n_points = 5
    angles = np.linspace(0, 2*np.pi, n_points, endpoint=False)
    # Äußere Punkte
    outer_radius = 3
    outer_x = outer_radius * np.cos(angles)
    outer_y = outer_radius * np.sin(angles)
    
    # Innere Punkte (zwischen den äußeren)
    inner_angles = angles + np.pi/n_points
    inner_radius = 1.2
    inner_x = inner_radius * np.cos(inner_angles)
    inner_y = inner_radius * np.sin(inner_angles)
    
    # Stern-Form erstellen
    star_x = []
    star_y = []
    for i in range(n_points):
        star_x.extend([outer_x[i], inner_x[i]])
        star_y.extend([outer_y[i], inner_y[i]])
    star_x.append(star_x[0])  # Schließen
    star_y.append(star_y[0])
    
    ax4.plot(star_x, star_y, 'm-o', linewidth=2, markersize=6)
    ax4.fill(star_x[:-1], star_y[:-1], alpha=0.3, color='magenta')
    ax4.set_title('Stern (Polygon)')
    ax4.grid(True, alpha=0.3)
    ax4.set_aspect('equal')
    
    # Alle Subplots konfigurieren
    for ax in [ax1, ax2, ax3, ax4]:
        ax.set_xlim(-4, 5)
        ax.set_ylim(-4, 5)
        ax.axhline(y=0, color='k', linewidth=0.5, alpha=0.5)
        ax.axvline(x=0, color='k', linewidth=0.5, alpha=0.5)
    
    plt.suptitle('Verschiedene geometrische Formen', fontsize=16)
    plt.tight_layout()
    plt.show()

def visualize_geometry_from_file(file_path):
    """Visualisiere Geometrie aus einer Datei - zeigt echte Kabelgeometrie"""
    reader = GeometryFileReader()
    
    try:
        # Datei lesen
        result = reader.read_file(file_path)
        vectors_3d = result['vectors_3d']
        file_format = result['format']
        
        if not vectors_3d:
            print(f"Keine Punkte in der Datei {file_path} gefunden.")
            return
            
        print(f"Geladen: {len(vectors_3d)} Punkte aus {file_format.upper()}-Datei")
        
        # WICHTIG: Das sind KABEL-PUNKTE, nicht Vektoren vom Ursprung!
        print(f"⚠️  WARNUNG: Diese Punkte repräsentieren KABEL-POSITIONEN, nicht Vektoren!")
        
        # 3D Visualisierung mit matplotlib
        fig = plt.figure(figsize=(18, 6))
        
        # Plot 1: FALSCHE Darstellung (als Warnung)
        ax1 = fig.add_subplot(131, projection='3d')
        
        colors = plt.cm.viridis(np.linspace(0, 1, len(vectors_3d)))
        
        for i, vector in enumerate(vectors_3d):
            # Vektor als Pfeil vom Ursprung (FALSCH für Kabel!)
            ax1.quiver(0, 0, 0, vector.x, vector.y, vector.z,
                      color=colors[i], arrow_length_ratio=0.1, 
                      linewidth=1, alpha=0.5)
            
            # Endpunkt markieren
            ax1.scatter(vector.x, vector.y, vector.z, 
                       color=colors[i], s=30, alpha=0.7)
        
        ax1.set_xlabel('X')
        ax1.set_ylabel('Y')
        ax1.set_zlabel('Z')
        ax1.set_title('❌ FALSCH: Vektoren vom Ursprung\n(So sieht KEIN Kabel aus!)', color='red')
        
        # Plot 2: RICHTIGE Kabel-Darstellung
        ax2 = fig.add_subplot(132, projection='3d')
        
        x_coords = [v.x for v in vectors_3d]
        y_coords = [v.y for v in vectors_3d]
        z_coords = [v.z for v in vectors_3d]
        
        # Kabel als kontinuierliche Linie
        ax2.plot(x_coords, y_coords, z_coords, 'red', linewidth=4, alpha=0.9, label='Kabelverlauf')
        
        # Punkte mit Farbverlauf (grün=Start, rot=Ende)
        point_colors = plt.cm.RdYlGn_r(np.linspace(0, 1, len(vectors_3d)))
        ax2.scatter(x_coords, y_coords, z_coords, 
                   c=point_colors, s=60, alpha=0.8, edgecolors='black', linewidth=0.5)
        
        # Start- und Endpunkt hervorheben
        if len(vectors_3d) >= 2:
            ax2.scatter([x_coords[0]], [y_coords[0]], [z_coords[0]], 
                       c='green', s=120, marker='s', label='Start', edgecolors='black')
            ax2.scatter([x_coords[-1]], [y_coords[-1]], [z_coords[-1]], 
                       c='red', s=120, marker='^', label='Ende', edgecolors='black')
        
        ax2.set_xlabel('X')
        ax2.set_ylabel('Y') 
        ax2.set_zlabel('Z')
        ax2.set_title('✅ RICHTIG: Echter Kabelverlauf', color='green')
        ax2.legend()
        
        # Plot 3: Kabeleigenschaften
        ax3 = fig.add_subplot(133, projection='3d')
        
        # Berechne Segmentlängen
        segment_lengths = []
        for i in range(len(vectors_3d) - 1):
            v1 = vectors_3d[i]
            v2 = vectors_3d[i + 1]
            length = np.sqrt((v2.x - v1.x)**2 + (v2.y - v1.y)**2 + (v2.z - v1.z)**2)
            segment_lengths.append(length)
        
        if segment_lengths:
            # Kabel mit variabler Dicke basierend auf Segmentlänge
            max_length = max(segment_lengths)
            for i in range(len(segment_lengths)):
                thickness = (segment_lengths[i] / max_length) * 8 + 2
                start_idx = i
                end_idx = i + 1
                
                ax3.plot([x_coords[start_idx], x_coords[end_idx]], 
                        [y_coords[start_idx], y_coords[end_idx]], 
                        [z_coords[start_idx], z_coords[end_idx]], 
                        color=plt.cm.plasma(segment_lengths[i] / max_length), 
                        linewidth=thickness, alpha=0.8)
        
        # Punkte
        ax3.scatter(x_coords, y_coords, z_coords, c=range(len(vectors_3d)), 
                   cmap='viridis', s=50, alpha=0.9, edgecolors='black')
        
        ax3.set_xlabel('X')
        ax3.set_ylabel('Y')
        ax3.set_zlabel('Z')
        ax3.set_title('Segmentlängen-Analyse')
        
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
        
        # Berechne Magnitudes für die Statistiken
        magnitudes = [v.magnitude() for v in vectors_3d]
        
        # DETAILLIERTE TERMINAL-AUSGABE FÜR VALIDIERUNG
        print("\n" + "="*80)
        print(f"🔍 VECTOR DATA ANALYSIS FOR: {Path(file_path).name}")
        print("="*80)
        
        # Ausgabe aller Vektoren im Terminal
        print(f"\n📊 ALLE {len(vectors_3d)} VEKTOREN IM DETAIL:")
        print("-" * 60)
        for i, vector in enumerate(vectors_3d):
            mag = vector.magnitude()
            print(f"Vector {i+1:3d}: ({vector.x:8.3f}, {vector.y:8.3f}, {vector.z:8.3f}) | Mag: {mag:8.3f}")
        
        # Zusätzliche Statistiken ausgeben
        print(f"\n📈 STATISTISCHE ANALYSE:")
        print("-" * 30)
        print(f"Anzahl Vektoren: {len(vectors_3d)}")
        print(f"Durchschnittliche Magnitude: {np.mean(magnitudes):.3f}")
        print(f"Maximale Magnitude: {max(magnitudes):.3f}")
        print(f"Minimale Magnitude: {min(magnitudes):.3f}")
        print(f"Standardabweichung: {np.std(magnitudes):.3f}")
        
        # Koordinatenbereiche
        print(f"\n📐 KOORDINATENBEREICHE:")
        print("-" * 25)
        print(f"X: {min(x_coords):8.3f} bis {max(x_coords):8.3f} (Spanne: {max(x_coords)-min(x_coords):8.3f})")
        print(f"Y: {min(y_coords):8.3f} bis {max(y_coords):8.3f} (Spanne: {max(y_coords)-min(y_coords):8.3f})")
        print(f"Z: {min(z_coords):8.3f} bis {max(z_coords):8.3f} (Spanne: {max(z_coords)-min(z_coords):8.3f})")
        
        # Segmentlängen-Analyse (für Kabelverlauf)
        total_length = 0  # Initialize here
        if len(vectors_3d) > 1:
            print(f"\n🔗 SEGMENT-ANALYSE (Kabelverlauf):")
            print("-" * 35)
            for i in range(len(vectors_3d) - 1):
                v1 = vectors_3d[i]
                v2 = vectors_3d[i + 1]
                segment_length = np.sqrt((v2.x - v1.x)**2 + (v2.y - v1.y)**2 + (v2.z - v1.z)**2)
                total_length += segment_length
                print(f"Segment {i+1:2d}→{i+2:2d}: {segment_length:8.3f} | Richtung: ({v2.x-v1.x:6.2f}, {v2.y-v1.y:6.2f}, {v2.z-v1.z:6.2f})")
            
            print(f"\nGESAMTLÄNGE DES KABELS: {total_length:.3f}")
            print(f"DURCHSCHNITTLICHE SEGMENTLÄNGE: {total_length/(len(vectors_3d)-1):.3f}")
        
        # Erste und letzte Punkte hervorheben
        print(f"\n🎯 START- UND ENDPUNKTE:")
        print("-" * 25)
        print(f"START-Punkt: ({vectors_3d[0].x:8.3f}, {vectors_3d[0].y:8.3f}, {vectors_3d[0].z:8.3f})")
        print(f"END-Punkt:   ({vectors_3d[-1].x:8.3f}, {vectors_3d[-1].y:8.3f}, {vectors_3d[-1].z:8.3f})")
        
        if len(vectors_3d) >= 2:
            start_to_end = Vector3D(
                vectors_3d[-1].x - vectors_3d[0].x,
                vectors_3d[-1].y - vectors_3d[0].y,
                vectors_3d[-1].z - vectors_3d[0].z
            )
            print(f"Direkte Verbindung Start→End: {start_to_end.magnitude():.3f}")
            if total_length > 0:
                print(f"Verhältnis Kabellänge/Direkte: {total_length/start_to_end.magnitude():.3f}")
        
        print("="*80)
        
    except Exception as e:
        print(f"Fehler beim Visualisieren der Datei {file_path}: {e}")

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
    
    # Interaktive Plotly Visualisierung
    fig = go.Figure()
    
    colors = ['red', 'blue', 'green', 'orange', 'purple', 'brown', 'pink', 'gray']
    
    for i, dataset in enumerate(all_datasets):
        vectors = dataset['vectors']
        color = colors[i % len(colors)]
        
        # Vektoren als Pfeile
        for j, vector in enumerate(vectors):
            fig.add_trace(go.Scatter3d(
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
    
    fig.update_layout(
        title='Vergleichende Raumvektor-Visualisierung aus mehreren Dateien',
        scene=dict(
            xaxis_title='X',
            yaxis_title='Y',
            zaxis_title='Z',
            aspectmode='cube'
        ),
        width=1000,
        height=800
    )
    
    fig.show()

def create_vector_animation(file_path, save_gif=False):
    """Erstellt eine Animation der Raumvektoren"""
    reader = GeometryFileReader()
    
    try:
        result = reader.read_file(file_path)
        vectors_3d = result['vectors_3d']
        
        if not vectors_3d:
            print("Keine Vektoren zum Animieren gefunden.")
            return
            
        # Animation mit matplotlib
        fig = plt.figure(figsize=(10, 8))
        ax = fig.add_subplot(111, projection='3d')
        
        def animate_frame(frame):
            ax.clear()
            
            # Zeige Vektoren bis zum aktuellen Frame
            colors = plt.cm.viridis(np.linspace(0, 1, len(vectors_3d)))
            
            for i in range(min(frame + 1, len(vectors_3d))):
                vector = vectors_3d[i]
                alpha = 0.3 if i < frame else 1.0  # Aktuelle Vektor hervorheben
                
                ax.quiver(0, 0, 0, vector.x, vector.y, vector.z,
                         color=colors[i], arrow_length_ratio=0.1,
                         linewidth=3, alpha=alpha)
                
                ax.scatter(vector.x, vector.y, vector.z,
                          color=colors[i], s=100, alpha=alpha)
            
            # Titel mit aktuellem Vektor
            if frame < len(vectors_3d):
                current_vector = vectors_3d[frame]
                ax.set_title(f'Raumvektor {frame + 1}/{len(vectors_3d)}\n' +
                           f'V = ({current_vector.x:.2f}, {current_vector.y:.2f}, {current_vector.z:.2f})\n' +
                           f'|V| = {current_vector.magnitude():.2f}')
            
            ax.set_xlabel('X')
            ax.set_ylabel('Y')
            ax.set_zlabel('Z')
            
            # Achsenlimits konsistent halten
            all_coords = []
            for v in vectors_3d:
                all_coords.extend([v.x, v.y, v.z])
            
            if all_coords:
                coord_range = max(all_coords) - min(all_coords)
                center = (max(all_coords) + min(all_coords)) / 2
                limit = coord_range * 0.6
                
                ax.set_xlim(center - limit, center + limit)
                ax.set_ylim(center - limit, center + limit)
                ax.set_zlim(center - limit, center + limit)
        
        # Animation erstellen
        from matplotlib.animation import FuncAnimation
        
        anim = FuncAnimation(fig, animate_frame, frames=len(vectors_3d) + 5,
                           interval=1000, repeat=True)
        
        if save_gif:
            anim.save('vector_animation.gif', writer='pillow', fps=1)
            print("Animation als 'vector_animation.gif' gespeichert.")
        
        plt.show()
        
    except Exception as e:
        print(f"Fehler bei der Animation: {e}")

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
                cos_angle = dot_product / (v1.magnitude() * v2.magnitude())
                cos_angle = max(-1, min(1, cos_angle))  # Bereich [-1, 1]
                angle_rad = np.arccos(cos_angle)
                angle_deg = np.degrees(angle_rad)
                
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
        fig = plt.figure(figsize=(15, 5))
        
        # Plot 1: Alle Vektoren
        ax1 = fig.add_subplot(131, projection='3d')
        colors = plt.cm.tab10(np.linspace(0, 1, len(vectors_3d)))
        
        for i, vector in enumerate(vectors_3d):
            ax1.quiver(0, 0, 0, vector.x, vector.y, vector.z,
                      color=colors[i], arrow_length_ratio=0.1,
                      linewidth=3, label=f'V{i+1}')
            
        ax1.set_xlabel('X')
        ax1.set_ylabel('Y')
        ax1.set_zlabel('Z')
        ax1.set_title('Alle Raumvektoren')
        ax1.legend()
        
        # Plot 2: Magnitude Vergleich
        ax2 = fig.add_subplot(132)
        magnitudes = [v.magnitude() for v in vectors_3d]
        bars = ax2.bar(range(1, len(vectors_3d) + 1), magnitudes, color=colors)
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
                    cos_angle = dot_product / (v1.magnitude() * v2.magnitude())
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
        
        # Werte in Matrix anzeigen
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

if __name__ == "__main__":
    print("🔌 HE4 Profil-Visualisierung (DIREKT)")
    print("===================================")
    
    # Finde HE4-Dateien
    he4_files = [f for f in os.listdir('.') if f.startswith('HE4-S3-82-PL-') and f.endswith('.xlsx')]
    he4_files.sort()
    
    if not he4_files:
        print("❌ Keine HE4-Dateien gefunden!")
        print("\nFallback: Demos...")
        print("1. 2D Vektoren mit matplotlib...")
        visualize_2d_vectors_matplotlib()
    else:
        print(f"✅ {len(he4_files)} HE4-Dateien gefunden")
        print("\n🎯 ZEIGE HE4-PROFILE:")
        
        # Zeige erste paar Profile
        for i, file in enumerate(he4_files[:4]):  # Erste 4 Dateien
            print(f"\n📊 {i+1}. Visualisiere: {file}")
            visualize_geometry_from_file(file)
            
        if len(he4_files) > 4:
            print(f"\n... und {len(he4_files)-4} weitere Profile")
            
        print("\n✅ HE4-Profile abgeschlossen!")
    
    print("Fertig!")
