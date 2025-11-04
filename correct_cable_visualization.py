"""
Korrekte Kabel-Visualisierung
============================

Zeigt den Unterschied zwischen falscher Vektor-Darstellung und echter Kabel-Darstellung.
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import plotly.graph_objects as go
from geometry_file_reader import GeometryFileReader
from pathlib import Path

def demonstrate_wrong_vs_correct_visualization():
    """Zeigt den krassen Unterschied zwischen falscher und richtiger Darstellung"""
    
    # Erstelle realistische Kabelpunkte (Ethernet-Kabel unter Schreibtisch)
    cable_points = []
    
    # Start: Router auf dem Schreibtisch
    cable_points.append([0, 0, 0.8])
    
    # Kabel hängt runter
    for i in range(5):
        t = i / 4.0
        x = 0.1 * i
        y = 0
        z = 0.8 - 0.6 * t  # Runter auf 0.2m
        cable_points.append([x, y, z])
    
    # Kabel verläuft unter dem Tisch
    for i in range(15):
        x = 0.5 + i * 0.2
        y = 0.1 * np.sin(i * 0.5)  # Leichte Schlängelung
        z = 0.2
        cable_points.append([x, y, z])
    
    # Kabel geht zum Laptop hoch
    for i in range(5):
        t = i / 4.0
        x = 3.5 + 0.1 * i
        y = 0
        z = 0.2 + 0.6 * t  # Hoch auf 0.8m
        cable_points.append([x, y, z])
    
    print(f"🔌 Erstellt: {len(cable_points)} realistische Kabelpunkte")
    
    # Erstelle Vergleichsvisualisierung
    fig = plt.figure(figsize=(20, 10))
    
    # ===== FALSCHE DARSTELLUNG (Vektoren vom Ursprung) =====
    ax1 = fig.add_subplot(121, projection='3d')
    
    colors = plt.cm.viridis(np.linspace(0, 1, len(cable_points)))
    
    for i, point in enumerate(cable_points):
        # FALSCH: Vektor vom Ursprung zu jedem Punkt
        ax1.quiver(0, 0, 0, point[0], point[1], point[2],
                  color=colors[i], arrow_length_ratio=0.05, 
                  linewidth=2, alpha=0.7)
        
        # Endpunkt markieren
        ax1.scatter(point[0], point[1], point[2], 
                   color=colors[i], s=30, alpha=0.8)
    
    ax1.set_xlabel('X (m)')
    ax1.set_ylabel('Y (m)')
    ax1.set_zlabel('Z (m)')
    ax1.set_title('❌ FALSCH: "Vektoren" vom Ursprung\n(So sieht KEIN Kabel aus!)', 
                 color='red', fontsize=14, fontweight='bold')
    
    # Ursprung hervorheben
    ax1.scatter([0], [0], [0], color='red', s=200, marker='x', linewidth=5)
    ax1.text(0, 0, 0, '  URSPRUNG\n  (0,0,0)', fontsize=10, color='red', fontweight='bold')
    
    # ===== RICHTIGE DARSTELLUNG (Echter Kabelverlauf) =====
    ax2 = fig.add_subplot(122, projection='3d')
    
    # Extrahiere Koordinaten
    x_coords = [p[0] for p in cable_points]
    y_coords = [p[1] for p in cable_points]
    z_coords = [p[2] for p in cable_points]
    
    # RICHTIG: Kabel als kontinuierliche Linie
    ax2.plot(x_coords, y_coords, z_coords, 'red', linewidth=6, alpha=0.9, label='Kabelverlauf')
    
    # Punkte mit Richtungsangabe (grün=Start, rot=Ende)
    point_colors = plt.cm.RdYlGn_r(np.linspace(0, 1, len(cable_points)))
    ax2.scatter(x_coords, y_coords, z_coords, 
               c=point_colors, s=80, alpha=0.9, edgecolors='black', linewidth=1)
    
    # Start- und Endpunkt besonders markieren
    ax2.scatter([x_coords[0]], [y_coords[0]], [z_coords[0]], 
               c='green', s=200, marker='s', label='Start: Router', 
               edgecolors='black', linewidth=2)
    ax2.scatter([x_coords[-1]], [y_coords[-1]], [z_coords[-1]], 
               c='red', s=200, marker='^', label='Ende: Laptop', 
               edgecolors='black', linewidth=2)
    
    # Beschriftungen für wichtige Punkte
    ax2.text(x_coords[0], y_coords[0], z_coords[0] + 0.1, 'Router', 
            fontsize=10, fontweight='bold', ha='center')
    ax2.text(x_coords[-1], y_coords[-1], z_coords[-1] + 0.1, 'Laptop', 
            fontsize=10, fontweight='bold', ha='center')
    
    # Tisch-Ebene andeuten
    xx, yy = np.meshgrid(np.linspace(-0.5, 4, 5), np.linspace(-0.5, 0.5, 3))
    zz = np.ones_like(xx) * 0.8
    ax2.plot_surface(xx, yy, zz, alpha=0.2, color='brown', label='Schreibtisch')
    
    ax2.set_xlabel('X (m)')
    ax2.set_ylabel('Y (m)')
    ax2.set_zlabel('Z (m)')
    ax2.set_title('✅ RICHTIG: Echter Kabelverlauf\n(So sieht ein Kabel aus!)', 
                 color='green', fontsize=14, fontweight='bold')
    ax2.legend()
    
    # Achsenlimits anpassen
    for ax in [ax1, ax2]:
        ax.set_xlim(-0.5, 4)
        ax.set_ylim(-0.5, 0.5)
        ax.set_zlim(0, 1)
        ax.grid(True, alpha=0.3)
    
    plt.suptitle('KABEL-VISUALISIERUNG: FALSCH vs. RICHTIG', fontsize=18, fontweight='bold')
    plt.tight_layout()
    plt.show()
    
    # Zusätzliche Erklärung
    print("\n" + "="*60)
    print("📚 ERKLÄRUNG DES UNTERSCHIEDS:")
    print("="*60)
    print("❌ FALSCH (Vektoren):")
    print("   • Jeder Punkt wird als Vektor vom Ursprung (0,0,0) dargestellt")
    print("   • Alle 'Pfeile' starten am gleichen Punkt")
    print("   • Sieht aus wie ein 'Igel' oder 'Stern'")
    print("   • Hat NICHTS mit einem echten Kabel zu tun!")
    print()
    print("✅ RICHTIG (Kabel):")
    print("   • Punkte werden als Positionen im Raum behandelt")
    print("   • Verbindung zwischen aufeinanderfolgenden Punkten")
    print("   • Zeigt den tatsächlichen Weg des Kabels")
    print("   • Realistische Darstellung der Kabelverlegung")
    print()
    print("🎯 FAZIT: Kabel sind WEGE durch den Raum, nicht Vektoren vom Ursprung!")

if __name__ == "__main__":
    print("🔌 KORREKTE KABEL-VISUALISIERUNG")
    print("=" * 50)
    print()
    print("Sie haben absolut recht! Vektoren vom Ursprung sehen nicht wie Kabel aus.")
    print("Hier ist die korrekte Darstellung:")
    print()
    
    demonstrate_wrong_vs_correct_visualization()