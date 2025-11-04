"""
Erstellt realistische Kabeldaten für Tests
==========================================
"""

import numpy as np
import json
import csv
from pathlib import Path

def create_power_cable_data():
    """Erstellt Daten für ein Stromkabel mit realistischer Führung"""
    points = []
    
    # Startet horizontal
    for i in range(10):
        x = i * 0.5
        y = 0
        z = 1.5  # 1.5m Höhe
        points.append([x, y, z])
    
    # Biegung nach unten (Wanddurchführung)
    for i in range(5):
        t = i / 4.0  # 0 bis 1
        x = 5 + 0.2 * i
        y = 0
        z = 1.5 - 1.0 * t  # Sinkt auf 0.5m
        points.append([x, y, z])
    
    # Horizontaler Verlauf entlang der Wand
    for i in range(15):
        x = 6 + i * 0.3
        y = 0.1 * np.sin(i * 0.5)  # Leichte Schwankungen
        z = 0.5
        points.append([x, y, z])
    
    # Biegung zur Seite
    for i in range(8):
        t = i / 7.0
        angle = t * np.pi / 2  # 90 Grad Biegung
        x = 10.5 + 0.5 * np.sin(angle)
        y = 0.5 * (1 - np.cos(angle))
        z = 0.5
        points.append([x, y, z])
    
    # Endstück nach oben zu einer Steckdose
    for i in range(6):
        t = i / 5.0
        x = 11.0
        y = 0.5
        z = 0.5 + 0.8 * t  # Steigt auf 1.3m
        points.append([x, y, z])
    
    return points

def create_network_cable_data():
    """Erstellt Daten für ein Netzwerkkabel"""
    points = []
    
    # Server-Rack Start
    points.append([0, 0, 2.0])
    points.append([0, 0.1, 1.9])
    points.append([0, 0.2, 1.8])
    
    # Kabelkanal entlang der Decke
    for i in range(20):
        x = i * 0.4
        y = 0.2 + 0.05 * np.sin(i * 0.3)
        z = 1.8
        points.append([x, y, z])
    
    # Abstieg zur Arbeitsplätzen
    for i in range(8):
        t = i / 7.0
        x = 8.0
        y = 0.2
        z = 1.8 - 1.0 * t
        points.append([x, y, z])
    
    # Verlauf unter dem Schreibtisch
    for i in range(6):
        x = 8.0 + i * 0.2
        y = 0.2 - i * 0.05
        z = 0.8
        points.append([x, y, z])
    
    return points

def create_fiber_optic_cable_data():
    """Erstellt Daten für ein Glasfaserkabel mit präziser Führung"""
    points = []
    
    # Sehr gerade Führung mit minimalen Biegungen
    # (Glasfaser ist empfindlich gegen scharfe Biegungen)
    
    # Startpunkt
    points.append([0, 0, 1.0])
    
    # Lange gerade Strecke
    for i in range(30):
        x = i * 0.5
        y = 0.01 * np.sin(i * 0.1)  # Sehr geringe Abweichungen
        z = 1.0
        points.append([x, y, z])
    
    # Sanfte Kurve (großer Biegeradius)
    for i in range(15):
        t = i / 14.0
        angle = t * np.pi / 4  # 45 Grad über große Distanz
        radius = 5.0  # Großer Biegeradius
        x = 15 + radius * np.sin(angle)
        y = radius * (1 - np.cos(angle))
        z = 1.0
        points.append([x, y, z])
    
    # Weiterer gerader Abschnitt
    for i in range(20):
        x = 18.5 + i * 0.3
        y = 1.5
        z = 1.0
        points.append([x, y, z])
    
    return points

def create_messy_cable_data():
    """Erstellt Daten für ein unordentlich verlegtes Kabel"""
    points = []
    
    # Zufällige, chaotische Verlegung
    np.random.seed(42)  # Für reproduzierbare Ergebnisse
    
    x, y, z = 0, 0, 1.0
    
    for i in range(40):
        # Zufällige kleine Bewegungen
        dx = np.random.normal(0.2, 0.1)
        dy = np.random.normal(0, 0.15)
        dz = np.random.normal(0, 0.05)
        
        x += dx
        y += dy
        z += dz
        
        # Beschränkungen
        z = max(0.1, min(2.0, z))  # Zwischen 10cm und 2m
        
        points.append([x, y, z])
    
    return points

def create_coiled_cable_data():
    """Erstellt Daten für ein aufgerolltes Kabel"""
    points = []
    
    # Spirale/Helix
    n_turns = 3
    points_per_turn = 20
    radius = 0.5
    height_per_turn = 0.3
    
    for i in range(n_turns * points_per_turn):
        t = i / points_per_turn  # Anzahl der Umdrehungen
        angle = 2 * np.pi * t
        
        x = radius * np.cos(angle)
        y = radius * np.sin(angle)
        z = height_per_turn * t
        
        points.append([x, y, z])
    
    return points

def save_cable_data():
    """Speichert alle Kabeldaten in verschiedenen Formaten"""
    
    cables = {
        'power_cable': create_power_cable_data(),
        'network_cable': create_network_cable_data(),
        'fiber_optic': create_fiber_optic_cable_data(),
        'messy_cable': create_messy_cable_data(),
        'coiled_cable': create_coiled_cable_data()
    }
    
    for cable_name, points in cables.items():
        
        # Als CSV speichern
        csv_filename = f"{cable_name}_data.csv"
        with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['x', 'y', 'z', 'label'])
            for i, (x, y, z) in enumerate(points):
                writer.writerow([f"{x:.6f}", f"{y:.6f}", f"{z:.6f}", f"point_{i}"])
        
        # Als JSON speichern
        json_filename = f"{cable_name}_data.json"
        json_data = {
            "metadata": {
                "cable_type": cable_name,
                "total_points": len(points),
                "description": f"Realistische {cable_name.replace('_', ' ')} Daten"
            },
            "points": [{"x": x, "y": y, "z": z} for x, y, z in points]
        }
        
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
        
        # Als TXT speichern (einfaches Format)
        txt_filename = f"{cable_name}_data.txt"
        with open(txt_filename, 'w', encoding='utf-8') as f:
            f.write(f"# {cable_name.replace('_', ' ').title()} Daten\n")
            f.write("# Format: x y z\n")
            for x, y, z in points:
                f.write(f"{x:.6f} {y:.6f} {z:.6f}\n")
        
        print(f"Erstellt: {csv_filename}, {json_filename}, {txt_filename}")
    
    print(f"\nInsgesamt {len(cables)} Kabeldatensätze erstellt.")
    return list(cables.keys())

if __name__ == "__main__":
    print("Erstelle realistische Kabeldaten...")
    created_cables = save_cable_data()
    
    print("\nErstellte Kabeldaten:")
    for cable in created_cables:
        print(f"  - {cable.replace('_', ' ').title()}")
    
    print("\nDie Daten können jetzt mit dem Kabelrekonstruktions-System verwendet werden:")
    print("  python cable_reconstruction_interface.py")
