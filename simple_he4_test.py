#!/usr/bin/env python3

print("🔌 HE4 SUPER-EINFACH TEST")
print("=" * 40)

try:
    from geometry_file_reader import GeometryFileReader
    print("✅ GeometryFileReader importiert")
    
    reader = GeometryFileReader()
    print("✅ Reader erstellt")
    
    filepath = "HE4-S3-82-PL-024-045_horizontal.xlsx"
    print(f"📁 Lade: {filepath}")
    
    result = reader.read_file(filepath)
    print(f"✅ Datei gelesen: {type(result)}")
    
    if isinstance(result, dict):
        print(f"📋 Dictionary-Schlüssel: {list(result.keys())}")
        
        vectors = result.get('vectors_3d', [])
        print(f"🎯 Anzahl Vektoren: {len(vectors)}")
        
        if vectors:
            print(f"📊 Erster Vektor: x={vectors[0].x}, y={vectors[0].y}, z={vectors[0].z}")
            print(f"📊 Letzter Vektor: x={vectors[-1].x}, y={vectors[-1].y}, z={vectors[-1].z}")
            
            # Einfacher Plot
            stations = [v.x for v in vectors]
            deviations = [v.y for v in vectors]
            
            print(f"\n📈 EINFACHER ASCII-PLOT:")
            print("=" * 50)
            
            # Nur die ersten 20 Punkte für Übersichtlichkeit
            for i in range(0, min(20, len(stations)), 2):
                station = stations[i]
                deviation = deviations[i]
                
                # Einfache Visualisierung
                bar_length = int(abs(deviation) * 1000000)  # Skalierung
                bar_length = min(bar_length, 30)  # Maximum 30 Zeichen
                
                if deviation >= 0:
                    bar = ' ' * 10 + '|' + '▓' * bar_length
                else:
                    bar = ' ' * (10 - bar_length) + '▓' * bar_length + '|'
                
                print(f"{station:6.2f}m {bar} {deviation:8.6f}m")
            
            print("=" * 50)
            print("✅ HE4-Profil erfolgreich angezeigt!")
    
except Exception as e:
    print(f"❌ FEHLER: {e}")
    import traceback
    traceback.print_exc()

print("\n🎉 Test abgeschlossen!")
