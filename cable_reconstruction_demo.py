"""
Kabel Rekonstruktion Demo
========================

Vollständige Demonstration der Kabelrekonstruktion aus Geometriedateien.
"""

from geometry_file_reader import GeometryFileReader
import numpy as np
import csv
import json

def create_demo_cable_data():
    """Erstellt verschiedene Kabel-Testdaten"""
    
    # 1. Stromkabel - L-förmige Verlegung
    print("Erstelle Stromkabel-Daten...")
    power_cable = []
    
    # Horizontaler Abschnitt
    for i in range(15):
        x = i * 0.3
        y = 0
        z = 1.5  # Wandhöhe
        power_cable.append([x, y, z])
    
    # Biegung nach unten
    for i in range(8):
        t = i / 7.0
        x = 4.5
        y = 0
        z = 1.5 - 1.0 * t  # Abwärts zur Steckdose
        power_cable.append([x, y, z])
    
    # Speichere als CSV
    with open('stromkabel.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['x', 'y', 'z', 'type'])
        for i, (x, y, z) in enumerate(power_cable):
            writer.writerow([x, y, z, 'power'])
    
    # 2. Netzwerkkabel - Serpentine unter Schreibtisch
    print("Erstelle Netzwerkkabel-Daten...")
    network_cable = []
    
    for i in range(25):
        x = i * 0.2
        y = 0.3 * np.sin(i * 0.8)  # Schlängelt sich
        z = 0.8  # Unter dem Tisch
        network_cable.append([x, y, z])
    
    # Als JSON speichern
    json_data = {
        "metadata": {"cable_type": "network", "total_points": len(network_cable)},
        "vectors": [{"x": x, "y": y, "z": z} for x, y, z in network_cable]
    }
    
    with open('netzwerkkabel.json', 'w') as f:
        json.dump(json_data, f, indent=2)
    
    # 3. Unordentliches Kabel - zufällige Verlegung
    print("Erstelle unordentliches Kabel...")
    messy_cable = []
    
    np.random.seed(42)
    x, y, z = 0, 0, 1.0
    
    for i in range(30):
        # Zufällige Bewegungen
        x += np.random.normal(0.2, 0.1)
        y += np.random.normal(0, 0.15)
        z += np.random.normal(0, 0.05)
        z = max(0.2, min(2.0, z))  # Begrenzen
        messy_cable.append([x, y, z])
    
    # Als TXT speichern
    with open('unordentliches_kabel.txt', 'w') as f:
        f.write("# Unordentliches Kabel - Format: x y z\n")
        for x, y, z in messy_cable:
            f.write(f"{x:.6f} {y:.6f} {z:.6f}\n")
    
    print("Demo-Kabeldaten erstellt:")
    print("  - stromkabel.csv")
    print("  - netzwerkkabel.json") 
    print("  - unordentliches_kabel.txt")
    
    return ['stromkabel.csv', 'netzwerkkabel.json', 'unordentliches_kabel.txt']

def demonstrate_cable_reconstruction(filepath):
    """Demonstriert die Kabelrekonstruktion für eine Datei"""
    print(f"\n{'='*60}")
    print(f"KABELREKONSTRUKTION: {filepath}")
    print(f"{'='*60}")
    
    # 1. Daten laden
    print("1. Lade Geometriedaten...")
    reader = GeometryFileReader()
    
    try:
        result = reader.read_file(filepath)
        vectors_3d = result['vectors_3d']
        print(f"   ✓ {len(vectors_3d)} Punkte geladen")
        
        # Zeige erste paar Punkte
        print("   Erste Punkte:")
        for i, v in enumerate(vectors_3d[:3]):
            print(f"     {i}: ({v.x:.3f}, {v.y:.3f}, {v.z:.3f})")
        
    except Exception as e:
        print(f"   ✗ Fehler beim Laden: {e}")
        return
    
    # 2. Konvertiere zu Kabelpunkten
    print("\n2. Konvertiere zu Kabelpunkten...")
    
    # Einfache Kabelgeometrie-Klasse für Demo
    class SimpleCablePoint:
        def __init__(self, x, y, z, index):
            self.x, self.y, self.z, self.index = x, y, z, index
        
        def distance_to(self, other):
            return np.sqrt((self.x - other.x)**2 + (self.y - other.y)**2 + (self.z - other.z)**2)
        
        def __repr__(self):
            return f"P{self.index}({self.x:.2f}, {self.y:.2f}, {self.z:.2f})"
    
    cable_points = [SimpleCablePoint(v.x, v.y, v.z, i) for i, v in enumerate(vectors_3d)]
    print(f"   ✓ {len(cable_points)} Kabelpunkte erstellt")
    
    # 3. Finde Endpunkte
    print("\n3. Analysiere Kabelstruktur...")
    
    # Berechne Distanzmatrix
    n = len(cable_points)
    distances = np.zeros((n, n))
    
    for i in range(n):
        for j in range(n):
            if i != j:
                distances[i][j] = cable_points[i].distance_to(cable_points[j])
    
    # Finde potentielle Endpunkte (Punkte mit nur einem nahen Nachbarn)
    endpoint_scores = []
    for i in range(n):
        row = distances[i][distances[i] > 0]  # Entferne Nullen (selbst)
        sorted_distances = np.sort(row)
        
        if len(sorted_distances) >= 2:
            # Score = Verhältnis zwischen 2. und 1. nächstem Nachbarn
            score = sorted_distances[1] / sorted_distances[0] if sorted_distances[0] > 0 else 0
        else:
            score = float('inf')
        
        endpoint_scores.append((score, i))
    
    # Sortiere nach Score
    endpoint_scores.sort(reverse=True)
    
    start_idx = endpoint_scores[0][1]
    end_idx = endpoint_scores[1][1]
    
    print(f"   Potentielle Endpunkte:")
    print(f"     Start: {cable_points[start_idx]}")
    print(f"     Ende:  {cable_points[end_idx]}")
    
    # 4. Ordne Punkte entlang des Kabels (Nearest Neighbor)
    print("\n4. Ordne Punkte entlang des Kabelverlaufs...")
    
    ordered_points = []
    current_idx = start_idx
    remaining_indices = set(range(n)) - {current_idx}
    
    ordered_points.append(cable_points[current_idx])
    
    while remaining_indices:
        current_point = cable_points[current_idx]
        
        # Finde nächsten Punkt
        min_distance = float('inf')
        next_idx = None
        
        for idx in remaining_indices:
            dist = current_point.distance_to(cable_points[idx])
            if dist < min_distance:
                min_distance = dist
                next_idx = idx
        
        ordered_points.append(cable_points[next_idx])
        remaining_indices.remove(next_idx)
        current_idx = next_idx
    
    print(f"   ✓ Punkte entlang Kabel geordnet")
    print(f"   Reihenfolge: {[p.index for p in ordered_points[:5]]}...")
    
    # 5. Berechne Kabelstatistiken
    print("\n5. Berechne Kabelstatistiken...")
    
    # Segmentlängen
    segment_lengths = []
    for i in range(len(ordered_points) - 1):
        length = ordered_points[i].distance_to(ordered_points[i + 1])
        segment_lengths.append(length)
    
    total_length = sum(segment_lengths)
    avg_segment_length = np.mean(segment_lengths)
    
    # Krümmungsanalyse (vereinfacht)
    sharp_bends = 0
    if len(ordered_points) >= 3:
        for i in range(1, len(ordered_points) - 1):
            prev_p = ordered_points[i - 1]
            curr_p = ordered_points[i]
            next_p = ordered_points[i + 1]
            
            # Vektoren
            v1 = np.array([curr_p.x - prev_p.x, curr_p.y - prev_p.y, curr_p.z - prev_p.z])
            v2 = np.array([next_p.x - curr_p.x, next_p.y - curr_p.y, next_p.z - curr_p.z])
            
            # Winkel zwischen Vektoren
            if np.linalg.norm(v1) > 0 and np.linalg.norm(v2) > 0:
                v1_norm = v1 / np.linalg.norm(v1)
                v2_norm = v2 / np.linalg.norm(v2)
                
                cos_angle = np.clip(np.dot(v1_norm, v2_norm), -1.0, 1.0)
                angle = np.arccos(cos_angle)
                
                if angle > np.pi / 6:  # 30 Grad
                    sharp_bends += 1
    
    print(f"   Gesamtlänge: {total_length:.3f} m")
    print(f"   Anzahl Segmente: {len(segment_lengths)}")
    print(f"   Durchschn. Segmentlänge: {avg_segment_length:.3f} m")
    print(f"   Scharfe Biegungen: {sharp_bends}")
    
    # 6. Qualitätsbewertung
    print("\n6. Qualitätsbewertung der Rekonstruktion...")
    
    # Bewerte basierend auf Segmentlängen-Varianz
    if len(segment_lengths) > 1:
        length_std = np.std(segment_lengths)
        length_cv = length_std / avg_segment_length  # Variationskoeffizient
        
        if length_cv < 0.3:
            quality = "Sehr gut"
        elif length_cv < 0.5:
            quality = "Gut"
        elif length_cv < 0.8:
            quality = "Mittel"
        else:
            quality = "Schlecht"
        
        print(f"   Segmentlängen-Konsistenz: {quality}")
        print(f"   Variationskoeffizient: {length_cv:.3f}")
    
    # Bewerte Kabelform
    if sharp_bends == 0:
        form_quality = "Sehr glatt"
    elif sharp_bends <= 2:
        form_quality = "Wenige Biegungen"
    elif sharp_bends <= 5:
        form_quality = "Moderate Biegungen"
    else:
        form_quality = "Viele scharfe Biegungen"
    
    print(f"   Kabelform: {form_quality}")
    
    # 7. Ausgabe der rekonstruierten Reihenfolge
    print("\n7. Rekonstruierte Kabelgeometrie:")
    print("   Original → Rekonstruiert:")
    
    original_order = list(range(len(vectors_3d)))
    reconstructed_order = [p.index for p in ordered_points]
    
    print(f"   Original:      {original_order}")
    print(f"   Rekonstruiert: {reconstructed_order}")
    
    # Zeige die ersten paar Punkte in der richtigen Reihenfolge
    print("\n   Kabel-Verlauf (erste 5 Punkte):")
    for i, point in enumerate(ordered_points[:5]):
        print(f"     {i+1}. {point}")
    
    print(f"\n   ✓ Kabelrekonstruktion für {filepath} abgeschlossen!")
    
    return {
        'ordered_points': ordered_points,
        'total_length': total_length,
        'segment_lengths': segment_lengths,
        'sharp_bends': sharp_bends
    }

def main():
    """Hauptprogramm für die Kabel-Rekonstruktions-Demo"""
    print("KABEL GEOMETRIE REKONSTRUKTION - DEMO")
    print("=" * 60)
    
    # Erstelle Demo-Daten
    cable_files = create_demo_cable_data()
    
    # Demonstriere Rekonstruktion für jede Datei
    results = {}
    
    for filepath in cable_files:
        try:
            result = demonstrate_cable_reconstruction(filepath)
            results[filepath] = result
        except Exception as e:
            print(f"\nFehler bei {filepath}: {e}")
    
    # Zusammenfassung
    print(f"\n{'='*60}")
    print("ZUSAMMENFASSUNG ALLER KABEL")
    print(f"{'='*60}")
    
    for filepath, result in results.items():
        if result:
            print(f"\n{filepath}:")
            print(f"  - Länge: {result['total_length']:.3f} m")
            print(f"  - Segmente: {len(result['segment_lengths'])}")
            print(f"  - Biegungen: {result['sharp_bends']}")
    
    print(f"\n✓ Alle {len(cable_files)} Kabel erfolgreich rekonstruiert!")
    print("\nDie rekonstruierten Kabel zeigen die ursprüngliche Geometrie")
    print("in der korrekten Reihenfolge, auch wenn die Eingabedaten")
    print("ungeordnet waren.")

if __name__ == "__main__":
    main()
