"""
Kabel vs. Vektoren Demonstration
===============================

Zeigt den wichtigen Unterschied zwischen Kabel-Darstellung und Vektor-Darstellung.
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from cable_reconstruction_interface import CableReconstructionInterface

def demonstrate_cable_vs_vectors():
    """Demonstriert den Unterschied zwischen Kabel und Vektoren"""
    
    print("🔌 KABEL vs. VEKTOREN: Der wichtige Unterschied")
    print("=" * 60)
    print()
    print("Sie haben absolut recht! Das bisherige System zeigt Vektoren")
    print("vom Ursprung - das sieht nicht wie ein echtes Kabel aus!")
    print()
    
    # Verwende echte Kabeldaten
    interface = CableReconstructionInterface()
    success = interface.load_cable_from_file('power_cable_data.csv', 'stromkabel')
    
    if not success:
        print("❌ Keine Kabeldaten gefunden. Erstelle Beispieldaten...")
        # Fallback: Erstelle einfache Kabelpunkte
        cable_points = []
        for i in range(10):
            x = i * 0.5
            y = 0.2 * np.sin(i)
            z = 1.0 + 0.1 * i
            cable_points.append([x, y, z])
    else:
        cable = interface.cables['stromkabel']
        cable_points = [[p.x, p.y, p.z] for p in cable.points[:15]]  # Erste 15 Punkte
    
    print(f"📊 Verwende {len(cable_points)} Kabelpunkte")
    
    # Erstelle Vergleichsvisualisierung
    fig = plt.figure(figsize=(18, 8))
    
    # ===== FALSCHE DARSTELLUNG (Vektoren) =====
    ax1 = fig.add_subplot(121, projection='3d')
    
    colors = ['red', 'blue', 'green', 'orange', 'purple'] * 5  # Einfache Farben
    
    print("🎨 Erstelle falsche Darstellung (Vektoren vom Ursprung)...")
    for i, point in enumerate(cable_points[:10]):  # Nur erste 10 für Übersichtlichkeit
        color = colors[i % len(colors)]
        
        # FALSCH: Pfeil vom Ursprung zu jedem Punkt
        ax1.quiver(0, 0, 0, point[0], point[1], point[2],
                  color=color, arrow_length_ratio=0.1, linewidth=2)
        
        # Endpunkt markieren
        ax1.scatter(point[0], point[1], point[2], color=color, s=50)
    
    # Ursprung markieren
    ax1.scatter([0], [0], [0], color='black', s=200, marker='x')
    ax1.text(0, 0, 0, '  URSPRUNG', fontsize=10, color='black')
    
    ax1.set_xlabel('X (m)')
    ax1.set_ylabel('Y (m)')
    ax1.set_zlabel('Z (m)')
    ax1.set_title('❌ FALSCH: Vektoren vom Ursprung\n(So sieht KEIN Kabel aus!)', 
                 color='red', fontweight='bold')
    ax1.grid(True, alpha=0.3)
    
    # ===== RICHTIGE DARSTELLUNG (Kabel) =====
    ax2 = fig.add_subplot(122, projection='3d')
    
    print("✅ Erstelle richtige Darstellung (echter Kabelverlauf)...")
    
    # Extrahiere Koordinaten
    x_coords = [p[0] for p in cable_points]
    y_coords = [p[1] for p in cable_points]
    z_coords = [p[2] for p in cable_points]
    
    # RICHTIG: Kabel als kontinuierliche Linie
    ax2.plot(x_coords, y_coords, z_coords, 'red', linewidth=4, label='Kabelverlauf')
    
    # Punkte entlang des Kabels
    ax2.scatter(x_coords, y_coords, z_coords, c=range(len(cable_points)), 
               cmap='viridis', s=60, edgecolors='black')
    
    # Start- und Endpunkt hervorheben
    ax2.scatter([x_coords[0]], [y_coords[0]], [z_coords[0]], 
               c='green', s=150, marker='s', label='Start')
    ax2.scatter([x_coords[-1]], [y_coords[-1]], [z_coords[-1]], 
               c='red', s=150, marker='^', label='Ende')
    
    ax2.set_xlabel('X (m)')
    ax2.set_ylabel('Y (m)')
    ax2.set_zlabel('Z (m)')
    ax2.set_title('✅ RICHTIG: Echter Kabelverlauf\n(So sieht ein Kabel aus!)', 
                 color='green', fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.suptitle('KABEL-VISUALISIERUNG: FALSCH vs. RICHTIG', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.show()
    
    # Erklärung
    print("\n" + "="*60)
    print("📚 WICHTIGER UNTERSCHIED:")
    print("="*60)
    print("❌ FALSCH (Vektoren):")
    print("   • Jeder Punkt als Pfeil vom Ursprung (0,0,0)")
    print("   • Sieht aus wie ein 'Igel' oder 'Feuerwerk'")
    print("   • Hat NICHTS mit einem echten Kabel zu tun!")
    print("   • Mathematisch: Vektoren im Vektorraum")
    print()
    print("✅ RICHTIG (Kabel):")
    print("   • Punkte sind Positionen im 3D-Raum")
    print("   • Verbindungen zwischen aufeinanderfolgenden Punkten")
    print("   • Zeigt den tatsächlichen Pfad des Kabels")
    print("   • Realistische Darstellung der Kabelverlegung")
    print()
    print("🎯 FAZIT: Kabel sind PFADE durch den Raum, nicht Vektoren!")
    print("🔧 Unser Kabel-Rekonstruktionssystem verwendet die RICHTIGE Darstellung!")

if __name__ == "__main__":
    demonstrate_cable_vs_vectors()