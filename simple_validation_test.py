#!/usr/bin/env python3
"""
Einfache geometrische Validierung - Test
"""

print("🔍 GEOMETRISCHE VALIDIERUNG - DIREKTER TEST")
print("=" * 50)

# Basis-Imports testen
try:
    import numpy as np
    print("✅ NumPy importiert")
except ImportError as e:
    print(f"❌ NumPy Fehler: {e}")
    exit(1)

try:
    import pandas as pd
    print("✅ Pandas importiert")
except ImportError as e:
    print(f"❌ Pandas Fehler: {e}")
    exit(1)

try:
    import matplotlib.pyplot as plt
    print("✅ Matplotlib importiert")
except ImportError as e:
    print(f"❌ Matplotlib Fehler: {e}")
    exit(1)

# Kabel-Module testen
try:
    from cable_geometry_reconstruction import CableGeometry
    print("✅ CableGeometry importiert")
except ImportError as e:
    print(f"❌ CableGeometry Fehler: {e}")
    exit(1)

# Testdaten laden
try:
    df = pd.read_csv('power_cable_data.csv')
    points = [(row['x'], row['y'], row['z']) for _, row in df.iterrows()]
    print(f"✅ {len(points)} Testpunkte geladen")
except Exception as e:
    print(f"❌ Datenladen Fehler: {e}")
    exit(1)

# Kabel rekonstruieren
try:
    cable = CableGeometry()
    cable.set_points(points)
    cable.reconstruct_cable()
    print(f"✅ Kabel rekonstruiert: {len(cable.ordered_points)} Punkte, {cable.total_length:.2f} Länge")
except Exception as e:
    print(f"❌ Rekonstruktions-Fehler: {e}")
    exit(1)

# Geometrische Elemente berechnen
print("\n📐 BERECHNE GEOMETRISCHE ELEMENTE...")

# 1. Tangentenvektoren
tangents = []
ordered_points = cable.ordered_points

for i in range(len(ordered_points)):
    if i == 0:
        dx = ordered_points[i+1].x - ordered_points[i].x
        dy = ordered_points[i+1].y - ordered_points[i].y
        dz = ordered_points[i+1].z - ordered_points[i].z
    elif i == len(ordered_points) - 1:
        dx = ordered_points[i].x - ordered_points[i-1].x
        dy = ordered_points[i].y - ordered_points[i-1].y
        dz = ordered_points[i].z - ordered_points[i-1].z
    else:
        dx = (ordered_points[i+1].x - ordered_points[i-1].x) / 2
        dy = (ordered_points[i+1].y - ordered_points[i-1].y) / 2
        dz = (ordered_points[i+1].z - ordered_points[i-1].z) / 2
    
    length = np.sqrt(dx**2 + dy**2 + dz**2)
    if length > 0:
        tangents.append({
            'point': ordered_points[i],
            'vector': (dx/length, dy/length, dz/length),
            'magnitude': length
        })

print(f"🔴 Tangentenvektoren: {len(tangents)} berechnet")

# 2. Bounding Box
x_coords = [p.x for p in ordered_points]
y_coords = [p.y for p in ordered_points]
z_coords = [p.z for p in ordered_points]

bbox = {
    'min': (min(x_coords), min(y_coords), min(z_coords)),
    'max': (max(x_coords), max(y_coords), max(z_coords)),
    'dimensions': (max(x_coords) - min(x_coords),
                   max(y_coords) - min(y_coords),
                   max(z_coords) - min(z_coords))
}

print(f"📦 Bounding Box: {bbox['dimensions'][0]:.2f} × {bbox['dimensions'][1]:.2f} × {bbox['dimensions'][2]:.2f}")

# 3. Segmentrichtungen
directions = []
for i in range(len(ordered_points) - 1):
    p1 = ordered_points[i]
    p2 = ordered_points[i + 1]
    
    dx = p2.x - p1.x
    dy = p2.y - p1.y
    dz = p2.z - p1.z
    
    length = np.sqrt(dx**2 + dy**2 + dz**2)
    
    if length > 0:
        directions.append({
            'direction': (dx/length, dy/length, dz/length),
            'length': length
        })

print(f"➡️ Segmentrichtungen: {len(directions)} berechnet")

# 4. Kritische Punkte
critical_points = []
for coord in ['x', 'y', 'z']:
    values = [getattr(p, coord) for p in ordered_points]
    
    for i in range(1, len(values) - 1):
        if values[i] > values[i-1] and values[i] > values[i+1]:
            critical_points.append({
                'point': ordered_points[i],
                'type': f'{coord.upper()}-Maximum',
                'value': values[i]
            })
        elif values[i] < values[i-1] and values[i] < values[i+1]:
            critical_points.append({
                'point': ordered_points[i],
                'type': f'{coord.upper()}-Minimum',
                'value': values[i]
            })

print(f"🎯 Kritische Punkte: {len(critical_points)} gefunden")

# Zusammenfassung
print(f"\n📊 VALIDIERUNGS-ZUSAMMENFASSUNG:")
print(f"   - Kabel-Punkte: {len(ordered_points)}")
print(f"   - Kabel-Länge: {cable.total_length:.2f}")
print(f"   - Qualitätsscore: {cable.quality_score:.3f}")
print(f"   - Tangentenvektoren: {len(tangents)}")
print(f"   - Segmentrichtungen: {len(directions)}")
print(f"   - Kritische Punkte: {len(critical_points)}")
print(f"   - Bounding Box Volume: {bbox['dimensions'][0] * bbox['dimensions'][1] * bbox['dimensions'][2]:.3f}")

# Erste Tangentenvektoren anzeigen
print(f"\n🔍 ERSTE 3 TANGENTENVEKTOREN:")
for i, tang in enumerate(tangents[:3]):
    point = tang['point']
    vector = tang['vector']
    print(f"   {i+1}: P({point.x:.2f}, {point.y:.2f}, {point.z:.2f}) -> V({vector[0]:.3f}, {vector[1]:.3f}, {vector[2]:.3f})")

# Kritische Punkte anzeigen
if critical_points:
    print(f"\n🎯 KRITISCHE PUNKTE:")
    types = {}
    for cp in critical_points:
        point_type = cp['type']
        types[point_type] = types.get(point_type, 0) + 1
    
    for point_type, count in types.items():
        print(f"   {point_type}: {count}")

print(f"\n✅ GEOMETRISCHE VALIDIERUNG ERFOLGREICH ABGESCHLOSSEN!")
