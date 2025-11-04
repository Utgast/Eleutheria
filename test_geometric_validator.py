# Test der geometrischen Elemente-Validierung
from geometric_elements_validator import GeometricElementsValidator
from cable_geometry_reconstruction import CableGeometry
import pandas as pd

def test_geometric_validation():
    """Teste die geometrische Elemente-Validierung"""
    
    print("=== Geometrische Elemente Validierung Test ===\n")
    
    # Lade Testdaten
    print("Lade Power Cable Daten...")
    df = pd.read_csv('power_cable_data.csv')
    points = [(row['x'], row['y'], row['z']) for _, row in df.iterrows()]
    
    # Rekonstruiere Kabel
    cable = CableGeometry()
    cable.add_points_manually(points)
    cable.order_points_along_cable(method="minimum_spanning_tree")
    cable.create_cable_segments()
    cable.calculate_curvature()
    
    print(f"Kabel rekonstruiert: {len(cable.ordered_points)} Punkte")
    print(f"Qualitätsscore: {cable.quality_score:.3f}")
    print(f"Gesamtlänge: {cable.total_length:.2f} Einheiten\n")
    
    # Validiere geometrische Elemente
    print("Analysiere geometrische Elemente...")
    validator = GeometricElementsValidator(cable)
    
    print("\nGeometrische Elemente analysiert:")
    for element_type, data in validator.geometric_elements.items():
        count = len(data) if isinstance(data, list) else "1"
        print(f"- {element_type}: {count} Elemente")
    
    # Zeige detaillierte Analyse
    print("\n=== Detaillierte Analyse ===")
    
    # Tangentenvektoren
    tangents = validator.geometric_elements.get('tangent_vectors', [])
    if tangents:
        print(f"\nTangentenvektoren: {len(tangents)}")
        print("Erste 3 Tangentenvektoren:")
        for i, tang in enumerate(tangents[:3]):
            point = tang['point']
            vector = tang['vector']
            print(f"  Point {i}: ({point.x:.2f}, {point.y:.2f}, {point.z:.2f})")
            print(f"  Vektor: ({vector[0]:.3f}, {vector[1]:.3f}, {vector[2]:.3f})")
    
    # Normalenvektoren
    normals = validator.geometric_elements.get('normal_vectors', [])
    if normals:
        print(f"\nNormalenvektoren: {len(normals)}")
        print("Erste 3 Normalenvektoren:")
        for i, norm in enumerate(normals[:3]):
            point = norm['point']
            vector = norm['vector']
            curvature = norm['curvature_magnitude']
            print(f"  Point {i}: ({point.x:.2f}, {point.y:.2f}, {point.z:.2f})")
            print(f"  Normal: ({vector[0]:.3f}, {vector[1]:.3f}, {vector[2]:.3f})")
            print(f"  Krümmung: {curvature:.3f}")
    
    # Krümmungskreise
    circles = validator.geometric_elements.get('curvature_circles', [])
    if circles:
        print(f"\nKrümmungskreise: {len(circles)}")
        print("Erste 3 Krümmungskreise:")
        for i, circle in enumerate(circles[:3]):
            center = circle['center']
            radius = circle['radius']
            print(f"  Kreis {i}: Radius {radius:.3f}")
            print(f"  Zentrum: ({center[0]:.2f}, {center[1]:.2f}, {center[2]:.2f})")
    
    # Bounding Box
    bbox = validator.geometric_elements.get('bounding_box', {})
    if bbox:
        print(f"\nBounding Box:")
        print(f"  Min: ({bbox['min'][0]:.2f}, {bbox['min'][1]:.2f}, {bbox['min'][2]:.2f})")
        print(f"  Max: ({bbox['max'][0]:.2f}, {bbox['max'][1]:.2f}, {bbox['max'][2]:.2f})")
        print(f"  Dimensionen: {bbox['dimensions'][0]:.2f} x {bbox['dimensions'][1]:.2f} x {bbox['dimensions'][2]:.2f}")
        print(f"  Volumen: {bbox['volume']:.2f}")
    
    # Kritische Punkte
    critical = validator.geometric_elements.get('critical_points', {})
    if critical:
        print(f"\nKritische Punkte:")
        for point_type, points_list in critical.items():
            print(f"  {point_type}: {len(points_list)} Punkte")
    
    print("\n=== Zeige Validierungs-Report ===")
    try:
        report = validator.get_validation_report()
        print(report)
    except Exception as e:
        print(f"Fehler beim Erstellen des Reports: {e}")
    
    print("\n=== Starte interaktive Visualisierung ===")
    try:
        # Matplotlib Visualisierung
        print("Öffne Matplotlib Visualisierung...")
        validator.visualize_geometric_elements(interactive=False)
        
        # Plotly Visualisierung
        print("Öffne Plotly Visualisierung...")
        validator.visualize_geometric_elements(interactive=True)
        
    except Exception as e:
        print(f"Fehler bei der Visualisierung: {e}")

if __name__ == "__main__":
    test_geometric_validation()
