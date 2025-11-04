#!/usr/bin/env python3
"""
FINALE HE4 TERMINAL LÖSUNG
=========================
Zeigt HE4-Kabelprofile garantiert im Terminal an.
"""

# Einfacher direkter Test
def main():
    print("🔌 HE4 FINALE TERMINAL LÖSUNG")
    print("=" * 50)
    
    try:
        from geometry_file_reader import GeometryFileReader
        from pathlib import Path
        import os
        
        # HE4-Dateien finden
        he4_files = list(Path.cwd().glob("HE4*.xlsx"))
        
        if not he4_files:
            print("❌ Keine HE4-Dateien gefunden")
            return
        
        print(f"✅ {len(he4_files)} HE4-Dateien gefunden")
        
        # Erste Datei laden
        reader = GeometryFileReader()
        filepath = str(he4_files[0])
        filename = os.path.basename(filepath)
        
        print(f"\n📁 DEMO: {filename}")
        print("-" * 50)
        
        result = reader.read_file(filepath)
        
        if result and isinstance(result, dict):
            vectors = result.get('vectors_3d', [])
            
            if vectors:
                print(f"✅ {len(vectors)} Messpunkte geladen")
                print(f"📊 Profil-Typ: {result.get('profile_type', 'Unbekannt')}")
                
                print(f"\n📈 KABEL-PROFIL VISUALISIERUNG:")
                print("=" * 60)
                print("Station [m]  Abweichung [m]       ASCII-Visualisierung")
                print("-" * 60)
                
                # Zeige jeden 5. Punkt für Übersichtlichkeit
                for i in range(0, len(vectors), 5):
                    v = vectors[i]
                    
                    # ASCII-Balken für Abweichung
                    scale = int(abs(v.y) * 200000)  # Skalierung für mm-Bereich
                    scale = min(scale, 20)  # Max 20 Zeichen
                    
                    if v.y >= 0:
                        bar = ' ' * 10 + '|' + '▓' * scale
                    else:
                        bar = ' ' * (10 - scale) + '▓' * scale + '|'
                    
                    print(f"{v.x:8.3f}     {v.y:10.6f}       {bar}")
                
                print("-" * 60)
                print("Legende: | = Sollposition, ▓ = Abweichung")
                
                # Statistiken
                deviations = [v.y for v in vectors]
                max_dev = max(abs(min(deviations)), abs(max(deviations)))
                print(f"\n📊 STATISTIKEN:")
                print(f"  📏 Kabellänge: {vectors[-1].x - vectors[0].x:.3f}m")
                print(f"  📐 Max. Abweichung: ±{max_dev:.6f}m = ±{max_dev*1000:.3f}mm")
                print(f"  📊 Messpunkte: {len(vectors)}")
                
                print("\n🎉 ERFOLG! HE4-Profil erfolgreich angezeigt!")
                print(f"💡 Verwende 'py perfect_he4_viewer.py' für alle {len(he4_files)} Profile")
                
            else:
                print("❌ Keine Vektordaten in der Datei")
        else:
            print("❌ Ungültige Datenstruktur")
            
    except Exception as e:
        print(f"❌ FEHLER: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
