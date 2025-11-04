import numpy as np
import csv
import json

# Einfache Kabeldaten erstellen
def create_simple_cable():
    points = []
    for i in range(20):
        x = i * 0.5
        y = 0.1 * np.sin(i * 0.5)
        z = 1.0 + 0.2 * np.cos(i * 0.3)
        points.append([x, y, z])
    return points

# Erstelle und speichere Daten
points = create_simple_cable()

# Als CSV speichern
with open('test_cable.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['x', 'y', 'z'])
    for x, y, z in points:
        writer.writerow([x, y, z])

# Als JSON speichern
data = {
    "vectors": [[x, y, z] for x, y, z in points]
}
with open('test_cable.json', 'w') as f:
    json.dump(data, f, indent=2)

print(f"Erstellt: {len(points)} Punkte in test_cable.csv und test_cable.json")
