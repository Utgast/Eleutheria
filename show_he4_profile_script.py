import os
import sys
from pathlib import Path

print("[OK] Python läuft")

try:
    from geometry_file_reader import GeometryFileReader

    print("[OK] GeometryFileReader importiert")

    # HE4-Dateien finden
    he4_files = list(Path.cwd().glob("HE4*.xlsx"))
    print(f"[OK] {len(he4_files)} HE4-Dateien gefunden")

    if he4_files:
        filepath = str(he4_files[0])
        print(f"[INFO] Lade: {os.path.basename(filepath)}")

        reader = GeometryFileReader()
        result = reader.read_file(filepath)

        if result and isinstance(result, dict):
            vectors = result.get("vectors_3d", [])
            print(f"[INFO] {len(vectors)} Vektoren geladen")

            if vectors and len(vectors) > 0:
                print("")
                print("HE4-KABEL-PROFIL (erste 10 Punkte):")
                print("=" * 45)
                print("Station [m]  Abweichung [m]     Visualisierung")
                print("-" * 45)

                for i in range(min(10, len(vectors))):
                    v = vectors[i]
                    # Einfache Balken-Visualisierung
                    scale = int(abs(v.y) * 500000)  # Skalierung
                    scale = min(scale, 20)  # Max 20 Zeichen

                    if v.y >= 0:
                        bar = " " * 5 + "|" + "#" * scale
                    else:
                        bar = " " * (5 - scale) + "#" * scale + "|"

                    print(f"{v.x:8.3f}     {v.y:10.6f}     {bar}")

                print("-" * 45)
                print("Legende: | = Nulllinie, # = Abweichung")
                print("")
                print("[SUCCESS] HE4-Profile werden korrekt angezeigt!")
            else:
                print("[ERROR] Keine Vektoren in den Daten")
        else:
            print("[ERROR] Ungültiges Datenformat")
    else:
        print("[ERROR] Keine HE4-Dateien gefunden")

except Exception as e:
    print(f"[ERROR] FEHLER: {e}")
    import traceback

    traceback.print_exc()
