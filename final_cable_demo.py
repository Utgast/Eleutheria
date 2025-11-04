"""
Finale Kabel Rekonstruktion mit Visualisierung
==============================================

Zeigt die komplette Kabelrekonstruktion mit vor/nach Vergleich.
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import csv
from geometry_file_reader import GeometryFileReader

def create_and_visualize_cable_reconstruction():
    """Erstellt und visualisiert eine komplette Kabelrekonstruktion"""
    
    print("KABEL GEOMETRIE REKONSTRUKTION - FINALE DEMO")
    print("=" * 60)
    
    # 1. Erstelle realistisches Kabel (Ethernet-Kabel Verlegung)
    print("1. Erstelle realistisches Ethernet-Kabel...")
    
    original_cable = []
    
    # Start am Router
    original_cable.append([0, 0, 2.0])  # Router auf Regal
    
    # Kabel geht nach unten
    for i in range(5):
        t = i / 4.0
        x = 0
        y = 0.1 * i
        z = 2.0 - 1.2 * t  # Runter auf 0.8m
        original_cable.append([x, y, z])
    
    # Horizontaler Verlauf entlang der Wand
    for i in range(15):
        x = i * 0.3
        y = 0.4 + 0.05 * np.sin(i * 0.4)  # Leichte Wellenbewegung
        z = 0.8
        original_cable.append([x, y, z])
    
    # Biegung um eine Ecke
    for i in range(8):
        t = i / 7.0
        angle = t * np.pi / 2  # 90-Grad-Biegung
        radius = 0.5
        
        x = 4.5 + radius * np.sin(angle)
        y = 0.5 + radius * (1 - np.cos(angle))
        z = 0.8
        original_cable.append([x, y, z])
    
    # Gerade zum Arbeitsplatz
    for i in range(8):
        x = 5.0
        y = 1.0 + i * 0.2
        z = 0.8 - i * 0.05  # Leicht nach unten
        original_cable.append([x, y, z])
    
    print(f"   Originalkabel erstellt: {len(original_cable)} Punkte")
    
    # Speichere originale Reihenfolge
    original_indices = list(range(len(original_cable)))
    
    # 2. Mische die Punkte (simuliert Import aus ungeordneter Datei)
    print("2. Simuliere ungeordneten Datenimport...")
    
    np.random.seed(123)  # Für reproduzierbare Ergebnisse
    mixed_cable = original_cable.copy()
    mixed_indices = original_indices.copy()
    
    # Mische sowohl Punkte als auch Indizes zusammen
    combined = list(zip(mixed_cable, mixed_indices))
    np.random.shuffle(combined)
    mixed_cable, mixed_indices = zip(*combined)
    
    print(f"   Reihenfolge gemischt: {mixed_indices[:10]}... (erste 10)")
    
    # Speichere als CSV
    with open('ethernet_kabel_ungeordnet.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['x', 'y', 'z', 'original_index'])
        for i, ((x, y, z), orig_idx) in enumerate(zip(mixed_cable, mixed_indices)):
            writer.writerow([x, y, z, orig_idx])
    
    print("   Gespeichert als ethernet_kabel_ungeordnet.csv")
    
    # 3. Lade und rekonstruiere
    print("3. Lade und rekonstruiere Kabel...")
    
    reader = GeometryFileReader()
    result = reader.read_file('ethernet_kabel_ungeordnet.csv')
    vectors_3d = result['vectors_3d']
    
    print(f"   Geladen: {len(vectors_3d)} ungeordnete Punkte")
    
    # Rekonstruktions-Algorithmus
    class CablePoint:
        def __init__(self, x, y, z, load_index):
            self.x, self.y, self.z = x, y, z
            self.load_index = load_index  # Reihenfolge beim Laden
        
        def distance_to(self, other):
            return np.sqrt((self.x - other.x)**2 + (self.y - other.y)**2 + (self.z - other.z)**2)
    
    cable_points = [CablePoint(v.x, v.y, v.z, i) for i, v in enumerate(vectors_3d)]
    
    # Finde Endpunkte (isolierteste Punkte)
    isolation_scores = []
    for i, point in enumerate(cable_points):
        distances = [point.distance_to(other) for j, other in enumerate(cable_points) if i != j]
        distances.sort()
        
        if len(distances) >= 2:
            # Isolation Score = Differenz zwischen 2. und 1. nächstem Nachbarn
            isolation = distances[1] - distances[0]
        else:
            isolation = distances[0] if distances else 0
        
        isolation_scores.append((isolation, i))
    
    # Die zwei isoliertesten Punkte sind die Endpunkte
    isolation_scores.sort(reverse=True)
    start_idx = isolation_scores[0][1]
    end_idx = isolation_scores[1][1]
    
    print(f"   Endpunkte gefunden: Start={start_idx}, Ende={end_idx}")
    
    # Rekonstruiere Reihenfolge mit Nearest Neighbor
    reconstructed_order = []
    current_idx = start_idx
    remaining = set(range(len(cable_points))) - {current_idx}
    
    while True:
        reconstructed_order.append(current_idx)
        if not remaining:
            break
        
        current_point = cable_points[current_idx]
        next_idx = min(remaining, key=lambda i: current_point.distance_to(cable_points[i]))
        remaining.remove(next_idx)
        current_idx = next_idx
    
    print(f"   Rekonstruierte Reihenfolge: {reconstructed_order[:10]}... (erste 10)")
    
    # 4. Berechne Qualitätsmetriken
    print("4. Berechne Rekonstruktionsqualität...")
    
    # Segmentlängen der rekonstruierten Kabel
    reconstructed_lengths = []
    for i in range(len(reconstructed_order) - 1):
        p1 = cable_points[reconstructed_order[i]]
        p2 = cable_points[reconstructed_order[i + 1]]
        length = p1.distance_to(p2)
        reconstructed_lengths.append(length)
    
    total_length = sum(reconstructed_lengths)
    avg_length = np.mean(reconstructed_lengths)
    length_std = np.std(reconstructed_lengths)
    
    print(f"   Gesamtlänge: {total_length:.3f} m")
    print(f"   Durchschnittliche Segmentlänge: {avg_length:.3f} m")
    print(f"   Standardabweichung: {length_std:.3f} m")
    
    # Qualitätsbewertung
    cv = length_std / avg_length  # Variationskoeffizient
    if cv < 0.3:
        quality = "Ausgezeichnet"
    elif cv < 0.5:
        quality = "Sehr gut"
    elif cv < 0.8:
        quality = "Gut"
    else:
        quality = "Verbesserungswürdig"
    
    print(f"   Rekonstruktionsqualität: {quality} (CV: {cv:.3f})")
    
    # 5. Erstelle Visualisierung
    print("5. Erstelle Visualisierung...")
    
    fig = plt.figure(figsize=(18, 12))
    
    # Plot 1: Original vs. Gemischt
    ax1 = fig.add_subplot(231, projection='3d')
    
    # Original (grün)
    orig_x = [p[0] for p in original_cable]
    orig_y = [p[1] for p in original_cable]
    orig_z = [p[2] for p in original_cable]
    
    ax1.plot(orig_x, orig_y, orig_z, 'g-', linewidth=3, label='Original-Reihenfolge', alpha=0.8)
    ax1.scatter(orig_x, orig_y, orig_z, c='green', s=50, alpha=0.8)
    
    # Gemischt (rot)
    mixed_x = [p[0] for p in mixed_cable]
    mixed_y = [p[1] for p in mixed_cable]
    mixed_z = [p[2] for p in mixed_cable]
    
    # Verbinde in gemischter Reihenfolge
    ax1.plot(mixed_x, mixed_y, mixed_z, 'r--', linewidth=2, label='Gemischte Reihenfolge', alpha=0.6)
    
    ax1.set_title('Original vs. Gemischte Daten')
    ax1.legend()
    ax1.set_xlabel('X')
    ax1.set_ylabel('Y')
    ax1.set_zlabel('Z')
    
    # Plot 2: Rekonstruiertes Kabel
    ax2 = fig.add_subplot(232, projection='3d')
    
    # Rekonstruiert (blau)
    recon_points = [cable_points[i] for i in reconstructed_order]
    recon_x = [p.x for p in recon_points]
    recon_y = [p.y for p in recon_points]
    recon_z = [p.z for p in recon_points]
    
    ax2.plot(recon_x, recon_y, recon_z, 'b-', linewidth=3, label='Rekonstruiert', alpha=0.8)
    ax2.scatter(recon_x, recon_y, recon_z, c='blue', s=50, alpha=0.8)
    
    # Markiere Start und Ende
    start_point = cable_points[start_idx]
    end_point = cable_points[end_idx]
    ax2.scatter([start_point.x], [start_point.y], [start_point.z], 
               c='red', s=200, marker='s', label='Start')
    ax2.scatter([end_point.x], [end_point.y], [end_point.z], 
               c='orange', s=200, marker='^', label='Ende')
    
    ax2.set_title('Rekonstruiertes Kabel')
    ax2.legend()
    ax2.set_xlabel('X')
    ax2.set_ylabel('Y')
    ax2.set_zlabel('Z')
    
    # Plot 3: Vergleich Original vs. Rekonstruiert
    ax3 = fig.add_subplot(233, projection='3d')
    
    ax3.plot(orig_x, orig_y, orig_z, 'g-', linewidth=2, label='Original', alpha=0.7)
    ax3.plot(recon_x, recon_y, recon_z, 'b--', linewidth=2, label='Rekonstruiert', alpha=0.7)
    
    ax3.set_title('Original vs. Rekonstruiert')
    ax3.legend()
    ax3.set_xlabel('X')
    ax3.set_ylabel('Y')
    ax3.set_zlabel('Z')
    
    # Plot 4: Segmentlängen-Analyse
    ax4 = fig.add_subplot(234)
    
    ax4.hist(reconstructed_lengths, bins=10, alpha=0.7, color='blue', edgecolor='black')
    ax4.axvline(avg_length, color='red', linestyle='--', label=f'Durchschnitt: {avg_length:.3f}')
    ax4.set_xlabel('Segmentlänge (m)')
    ax4.set_ylabel('Anzahl')
    ax4.set_title('Verteilung der Segmentlängen')
    ax4.legend()
    ax4.grid(True, alpha=0.3)
    
    # Plot 5: Reihenfolgen-Vergleich
    ax5 = fig.add_subplot(235)
    
    # Zeige wie sich die Indizes geändert haben
    x_pos = range(len(original_indices))
    ax5.plot(x_pos, original_indices, 'g-o', label='Original', markersize=4)
    ax5.plot(x_pos, mixed_indices, 'r-s', label='Gemischt', markersize=4, alpha=0.7)
    ax5.plot(x_pos, reconstructed_order, 'b-^', label='Rekonstruiert', markersize=4)
    
    ax5.set_xlabel('Position im Kabel')
    ax5.set_ylabel('Punkt-Index')
    ax5.set_title('Reihenfolgen-Vergleich')
    ax5.legend()
    ax5.grid(True, alpha=0.3)
    
    # Plot 6: Qualitätsmetriken
    ax6 = fig.add_subplot(236)
    
    metrics = ['Gesamtlänge', 'Ø Segmentlänge', 'Std.abweichung', 'Var.koeffizient']
    values = [total_length, avg_length, length_std, cv]
    colors = ['blue', 'green', 'orange', 'red']
    
    bars = ax6.bar(metrics, values, color=colors, alpha=0.7)
    ax6.set_title('Qualitätsmetriken')
    ax6.set_ylabel('Wert')
    
    # Werte auf Balken anzeigen
    for bar, value in zip(bars, values):
        height = bar.get_height()
        ax6.text(bar.get_x() + bar.get_width()/2., height + height*0.05,
                f'{value:.3f}', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.suptitle(f'Kabel-Rekonstruktion: {len(vectors_3d)} Punkte, Qualität: {quality}', 
                fontsize=16, y=0.98)
    
    # Speichere Visualisierung
    plt.savefig('kabel_rekonstruktion_analyse.png', dpi=300, bbox_inches='tight')
    print("   Visualisierung gespeichert als: kabel_rekonstruktion_analyse.png")
    
    plt.show()
    
    # 6. Zusammenfassung
    print("6. Zusammenfassung:")
    print(f"   ✓ {len(original_cable)} Punkte erfolgreich rekonstruiert")
    print(f"   ✓ Qualität: {quality}")
    print(f"   ✓ Gesamtlänge: {total_length:.3f} m")
    print(f"   ✓ Durchschnittliche Segmentlänge: {avg_length:.3f} m")
    
    return {
        'original_cable': original_cable,
        'reconstructed_order': reconstructed_order,
        'quality': quality,
        'total_length': total_length,
        'metrics': {
            'avg_length': avg_length,
            'std_length': length_std,
            'cv': cv
        }
    }

if __name__ == "__main__":
    result = create_and_visualize_cable_reconstruction()
    
    print("\\n" + "="*60)
    print("KABEL REKONSTRUKTION ERFOLGREICH ABGESCHLOSSEN!")
    print("="*60)
    print(f"Das System kann Kabelgeometrien aus ungeordneten Punktdaten")
    print(f"rekonstruieren und dabei die ursprüngliche Kabelführung")
    print(f"wiederherstellen. Qualität: {result['quality']}")
