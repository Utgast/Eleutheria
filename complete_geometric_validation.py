# Vollständige geometrische Elemente-Validierung
from geometric_elements_validator import GeometricElementsValidator
from cable_geometry_reconstruction import CableGeometry
import pandas as pd
import sys

def run_complete_geometric_validation():
    """Führt eine vollständige geometrische Validierung durch"""
    
    print("🔍 GEOMETRISCHE ELEMENTE VALIDIERUNG - VOLLSTÄNDIGER TEST")
    print("=" * 70)
    
    # Test mit Power Cable Daten
    print("\n📊 Lade Power Cable Testdaten...")
    try:
        df = pd.read_csv('power_cable_data.csv')
        points = [(row['x'], row['y'], row['z']) for _, row in df.iterrows()]
        print(f"✓ {len(points)} Punkte geladen")
    except Exception as e:
        print(f"❌ Fehler beim Laden: {e}")
        return
    
    # Erstelle und rekonstruiere Kabel
    print("\n🔧 Rekonstruiere Kabel...")
    cable = CableGeometry()
    cable.set_points(points)
    cable.reconstruct_cable()
    
    print(f"✓ Kabel rekonstruiert:")
    print(f"   - {len(cable.ordered_points)} Punkte")
    print(f"   - {len(cable.segments)} Segmente")
    print(f"   - Länge: {cable.total_length:.2f} Einheiten")
    print(f"   - Qualitätsscore: {cable.quality_score:.3f}")
    
    # Erstelle geometrische Validierung
    print("\n📐 Analysiere geometrische Elemente...")
    try:
        validator = GeometricElementsValidator(cable)
        print("✓ Geometrische Analyse abgeschlossen")
    except Exception as e:
        print(f"❌ Fehler bei der Analyse: {e}")
        return
    
    # Zeige detaillierte Ergebnisse
    print("\n📋 DETAILLIERTE ERGEBNISSE:")
    print("-" * 50)
    
    for element_type, data in validator.geometric_elements.items():
        if isinstance(data, list):
            count = len(data)
        elif isinstance(data, dict):
            count = "1 Objekt"
        else:
            count = "Unbekannt"
        
        print(f"📌 {element_type.replace('_', ' ').title()}: {count}")
    
    # Tangentenvektoren Details
    tangents = validator.geometric_elements.get('tangent_vectors', [])
    if tangents:
        print(f"\n🔴 Tangentenvektoren-Details:")
        magnitudes = [t['magnitude'] for t in tangents]
        print(f"   - Anzahl: {len(tangents)}")
        print(f"   - Durchschnittliche Magnitude: {sum(magnitudes)/len(magnitudes):.3f}")
        print(f"   - Min Magnitude: {min(magnitudes):.3f}")
        print(f"   - Max Magnitude: {max(magnitudes):.3f}")
        
        # Zeige erste 3 Tangentenvektoren
        print("   - Erste 3 Tangentenvektoren:")
        for i, tang in enumerate(tangents[:3]):
            point = tang['point']
            vector = tang['vector']
            print(f"     {i+1}: P({point.x:.2f}, {point.y:.2f}, {point.z:.2f}) -> V({vector[0]:.3f}, {vector[1]:.3f}, {vector[2]:.3f})")
    
    # Normalenvektoren Details
    normals = validator.geometric_elements.get('normal_vectors', [])
    if normals:
        print(f"\n🟢 Normalenvektoren-Details:")
        curvatures = [n['curvature_magnitude'] for n in normals]
        print(f"   - Anzahl: {len(normals)}")
        print(f"   - Durchschnittliche Krümmung: {sum(curvatures)/len(curvatures):.3f}")
        print(f"   - Max Krümmung: {max(curvatures):.3f}")
    
    # Krümmungskreise Details
    circles = validator.geometric_elements.get('curvature_circles', [])
    if circles:
        print(f"\n🔵 Krümmungskreise-Details:")
        radii = [c['radius'] for c in circles]
        print(f"   - Anzahl: {len(circles)}")
        print(f"   - Durchschnittlicher Radius: {sum(radii)/len(radii):.3f}")
        print(f"   - Min/Max Radius: {min(radii):.3f} / {max(radii):.3f}")
    
    # Bounding Box Details
    bbox = validator.geometric_elements.get('bounding_box')
    if bbox:
        print(f"\n📦 Bounding Box Details:")
        print(f"   - Min: ({bbox['min'][0]:.2f}, {bbox['min'][1]:.2f}, {bbox['min'][2]:.2f})")
        print(f"   - Max: ({bbox['max'][0]:.2f}, {bbox['max'][1]:.2f}, {bbox['max'][2]:.2f})")
        print(f"   - Dimensionen: {bbox['dimensions'][0]:.2f} × {bbox['dimensions'][1]:.2f} × {bbox['dimensions'][2]:.2f}")
        print(f"   - Volumen: {bbox['volume']:.3f}")
    
    # Kritische Punkte Details
    critical = validator.geometric_elements.get('critical_points', {})
    if critical:
        print(f"\n🎯 Kritische Punkte Details:")
        total_critical = 0
        for point_type, points_list in critical.items():
            print(f"   - {point_type.title()}: {len(points_list)} Punkte")
            total_critical += len(points_list)
        print(f"   - Gesamt: {total_critical} kritische Punkte")
    
    # Segmentrichtungen Details
    directions = validator.geometric_elements.get('segment_directions', [])
    if directions:
        print(f"\n➡️ Segmentrichtungen Details:")
        lengths = [d['length'] for d in directions]
        print(f"   - Anzahl Segmente: {len(directions)}")
        print(f"   - Durchschnittliche Länge: {sum(lengths)/len(lengths):.3f}")
        print(f"   - Längenvarianz: {(sum([(l - sum(lengths)/len(lengths))**2 for l in lengths])/len(lengths))**0.5:.3f}")
    
    # Qualitätsbewertung
    print(f"\n⭐ QUALITÄTSBEWERTUNG:")
    print("-" * 30)
    
    quality_score = 0
    max_score = 0
    
    # Bewerte Tangentenvektoren
    if tangents:
        tangent_score = min(len(tangents) / len(cable.ordered_points), 1.0) * 20
        quality_score += tangent_score
        print(f"📐 Tangentenvektoren: {tangent_score:.1f}/20 Punkte")
    max_score += 20
    
    # Bewerte Krümmungsanalyse
    if normals:
        curvature_score = min(len(normals) / max(1, len(tangents)-1), 1.0) * 20
        quality_score += curvature_score
        print(f"🔄 Krümmungsanalyse: {curvature_score:.1f}/20 Punkte")
    max_score += 20
    
    # Bewerte Bounding Box
    if bbox:
        bbox_score = 15
        quality_score += bbox_score
        print(f"📦 Bounding Box: {bbox_score:.1f}/15 Punkte")
    max_score += 15
    
    # Bewerte kritische Punkte
    if critical:
        critical_score = min(total_critical / 5, 1.0) * 15
        quality_score += critical_score
        print(f"🎯 Kritische Punkte: {critical_score:.1f}/15 Punkte")
    max_score += 15
    
    # Bewerte Segmentanalyse
    if directions:
        segment_score = min(len(directions) / max(1, len(cable.ordered_points)-1), 1.0) * 30
        quality_score += segment_score
        print(f"➡️ Segmentanalyse: {segment_score:.1f}/30 Punkte")
    max_score += 30
    
    final_score = (quality_score / max_score) * 100 if max_score > 0 else 0
    print(f"\n🏆 GESAMTQUALITÄT: {final_score:.1f}% ({quality_score:.1f}/{max_score})")
    
    if final_score >= 90:
        print("🟢 AUSGEZEICHNET - Alle geometrischen Elemente vollständig validiert")
    elif final_score >= 75:
        print("🟡 GUT - Die meisten geometrischen Elemente erfolgreich analysiert")
    elif final_score >= 50:
        print("🟠 BEFRIEDIGEND - Grundlegende geometrische Validierung erfolgreich")
    else:
        print("🔴 VERBESSERUNGSBEDARF - Geometrische Validierung unvollständig")
    
    print("\n" + "=" * 70)
    print("✅ GEOMETRISCHE VALIDIERUNG ABGESCHLOSSEN")
    
    # Frage nach Visualisierung
    try:
        show_viz = input("\n🖼️ Visualisierung anzeigen? (j/n): ").lower().strip()
        if show_viz in ['j', 'ja', 'y', 'yes', '']:
            print("📊 Starte Matplotlib-Visualisierung...")
            validator.visualize_geometric_elements(interactive=False)
            
            show_plotly = input("\n🌐 Interaktive Plotly-Visualisierung anzeigen? (j/n): ").lower().strip()
            if show_plotly in ['j', 'ja', 'y', 'yes', '']:
                print("🚀 Starte interaktive Plotly-Visualisierung...")
                validator.visualize_geometric_elements(interactive=True)
    except KeyboardInterrupt:
        print("\n👋 Visualisierung übersprungen.")
    
    return validator

if __name__ == "__main__":
    run_complete_geometric_validation()
