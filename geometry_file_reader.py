"""
Geometry File Reader
====================

Liest Geometriedaten aus verschiedenen Dateiformaten und konvertiert sie zu Raumvektoren.
Unterstützte Formate: CSV, JSON, TXT, OBJ, PLY, STL, XLSX (Excel, inkl. HE4-Profile)
"""

import numpy as np
import json
import csv
import re
from pathlib import Path
from typing import List, Tuple, Dict, Union

# Optionaler pandas Import für Excel-Support
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    print("⚠️  HINWEIS: pandas nicht installiert. Excel-Support deaktiviert.")
    print("   Installiere mit: pip install pandas openpyxl")

# Vector classes (lokale Definition falls Import fehlschlägt)
class Vector2D:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    
    def __repr__(self):
        return f"Vector2D({self.x}, {self.y})"
    
    def magnitude(self):
        return np.sqrt(self.x**2 + self.y**2)

class Vector3D:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z
    
    def __repr__(self):
        return f"Vector3D({self.x}, {self.y}, {self.z})"
    
    def magnitude(self):
        return np.sqrt(self.x**2 + self.y**2 + self.z**2)

class GeometryFileReader:
    """Klasse zum Lesen von Geometriedaten aus verschiedenen Dateiformaten"""
    
    def __init__(self):
        self.supported_formats = ['.csv', '.json', '.txt', '.obj', '.ply', '.stl', '.xlsx']  # Excel hinzugefügt
        self.vectors_3d = []
        self.vectors_2d = []
        self.faces = []
        self.normals = []
        
    def read_file(self, filepath: str) -> Dict:
        """
        Liest eine Geometriedatei und gibt die extrahierten Daten zurück
        
        Args:
            filepath: Pfad zur Eingabedatei
            
        Returns:
            Dictionary mit extrahierten Geometriedaten
        """
        path = Path(filepath)
        
        if not path.exists():
            raise FileNotFoundError(f"Datei nicht gefunden: {filepath}")
            
        extension = path.suffix.lower()
        
        if extension not in self.supported_formats:
            raise ValueError(f"Nicht unterstütztes Dateiformat: {extension}")
            
        # Zurücksetzen der Listen
        self.vectors_3d.clear()
        self.vectors_2d.clear()
        self.faces.clear()
        self.normals.clear()
        
        # Je nach Dateiformate verschiedene Reader aufrufen
        if extension == '.csv':
            return self._read_csv(filepath)
        elif extension == '.json':
            return self._read_json(filepath)
        elif extension == '.txt':
            return self._read_txt(filepath)
        elif extension == '.obj':
            return self._read_obj(filepath)
        elif extension == '.ply':
            return self._read_ply(filepath)
        elif extension == '.stl':
            return self._read_stl(filepath)
        elif extension == '.xlsx':
            return self._read_xlsx(filepath)  # Excel-Support
        else:
            return {
                'vectors_3d': [],
                'vectors_2d': [],
                'format': 'unknown',
                'count': 0
            }
            
    def _read_csv(self, filepath: str) -> Dict:
        """Liest CSV-Datei mit Vektordaten"""
        with open(filepath, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            
            for row in reader:
                # Versuche 3D-Koordinaten zu extrahieren
                if all(key in row for key in ['x', 'y', 'z']):
                    x, y, z = float(row['x']), float(row['y']), float(row['z'])
                    self.vectors_3d.append(Vector3D(x, y, z))
                # Fallback auf 2D
                elif all(key in row for key in ['x', 'y']):
                    x, y = float(row['x']), float(row['y'])
                    self.vectors_2d.append(Vector2D(x, y))
                    # Konvertiere zu 3D mit z=0
                    self.vectors_3d.append(Vector3D(x, y, 0))
                    
        return {
            'vectors_3d': self.vectors_3d,
            'vectors_2d': self.vectors_2d,
            'format': 'csv',
            'count': len(self.vectors_3d)
        }
        
    def _read_json(self, filepath: str) -> Dict:
        """Liest JSON-Datei mit Geometriedaten"""
        with open(filepath, 'r', encoding='utf-8') as file:
            data = json.load(file)
            
        # Verschiedene JSON-Strukturen unterstützen
        if 'vectors' in data:
            for vector_data in data['vectors']:
                if isinstance(vector_data, list):
                    if len(vector_data) >= 3:
                        x, y, z = vector_data[0], vector_data[1], vector_data[2]
                        self.vectors_3d.append(Vector3D(x, y, z))
                    elif len(vector_data) == 2:
                        x, y = vector_data[0], vector_data[1]
                        self.vectors_2d.append(Vector2D(x, y))
                        self.vectors_3d.append(Vector3D(x, y, 0))
                elif isinstance(vector_data, dict):
                    if all(key in vector_data for key in ['x', 'y', 'z']):
                        self.vectors_3d.append(Vector3D(
                            vector_data['x'], vector_data['y'], vector_data['z']
                        ))
                        
        # Alternative Struktur: direkte Koordinatenlisten
        elif 'points' in data:
            for point in data['points']:
                if len(point) >= 3:
                    self.vectors_3d.append(Vector3D(point[0], point[1], point[2]))
                elif len(point) == 2:
                    self.vectors_2d.append(Vector2D(point[0], point[1]))
                    self.vectors_3d.append(Vector3D(point[0], point[1], 0))
                    
        return {
            'vectors_3d': self.vectors_3d,
            'vectors_2d': self.vectors_2d,
            'format': 'json',
            'count': len(self.vectors_3d),
            'metadata': data.get('metadata', {})
        }
        
    def _read_txt(self, filepath: str) -> Dict:
        """Liest TXT-Datei mit Koordinaten"""
        with open(filepath, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
                
            # Versuche Zahlen zu extrahieren
            numbers = re.findall(r'-?\d+\.?\d*', line)
            numbers = [float(n) for n in numbers]
            
            if len(numbers) >= 3:
                self.vectors_3d.append(Vector3D(numbers[0], numbers[1], numbers[2]))
            elif len(numbers) == 2:
                self.vectors_2d.append(Vector2D(numbers[0], numbers[1]))
                self.vectors_3d.append(Vector3D(numbers[0], numbers[1], 0))
                
        return {
            'vectors_3d': self.vectors_3d,
            'vectors_2d': self.vectors_2d,
            'format': 'txt',
            'count': len(self.vectors_3d)
        }
        
    def _read_obj(self, filepath: str) -> Dict:
        """Liest OBJ-Datei (Wavefront 3D-Format)"""
        with open(filepath, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            
        for line in lines:
            line = line.strip()
            if line.startswith('v '):  # Vertex
                parts = line.split()
                if len(parts) >= 4:
                    x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                    self.vectors_3d.append(Vector3D(x, y, z))
            elif line.startswith('vn '):  # Vertex Normal
                parts = line.split()
                if len(parts) >= 4:
                    x, y, z = float(parts[1]), float(parts[2]), float(parts[3])
                    self.normals.append(Vector3D(x, y, z))
            elif line.startswith('f '):  # Face
                parts = line.split()[1:]
                face_indices = []
                for part in parts:
                    # OBJ-Indizes können verschiedene Formate haben (v, v/vt, v/vt/vn)
                    vertex_index = int(part.split('/')[0]) - 1  # OBJ ist 1-basiert
                    face_indices.append(vertex_index)
                self.faces.append(face_indices)
                
        return {
            'vectors_3d': self.vectors_3d,
            'normals': self.normals,
            'faces': self.faces,
            'format': 'obj',
            'count': len(self.vectors_3d)
        }
        
    def _read_ply(self, filepath: str) -> Dict:
        """Liest PLY-Datei (Polygon File Format)"""
        with open(filepath, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            
        # PLY Header parsen
        header_end = 0
        vertex_count = 0
        
        for i, line in enumerate(lines):
            line = line.strip()
            if line.startswith('element vertex'):
                vertex_count = int(line.split()[-1])
            elif line == 'end_header':
                header_end = i + 1
                break
                
        # Vertices lesen
        for i in range(header_end, header_end + vertex_count):
            if i < len(lines):
                parts = lines[i].strip().split()
                if len(parts) >= 3:
                    x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
                    self.vectors_3d.append(Vector3D(x, y, z))
                    
        return {
            'vectors_3d': self.vectors_3d,
            'format': 'ply',
            'count': len(self.vectors_3d)
        }
        
    def _read_stl(self, filepath: str) -> Dict:
        """Liest STL-Datei (Stereolithography Format)"""
        with open(filepath, 'r', encoding='utf-8') as file:
            content = file.read()
            
        # STL Vertices extrahieren
        vertex_pattern = r'vertex\s+(-?\d+\.?\d*)\s+(-?\d+\.?\d*)\s+(-?\d+\.?\d*)'
        matches = re.findall(vertex_pattern, content)
        
        for match in matches:
            x, y, z = float(match[0]), float(match[1]), float(match[2])
            self.vectors_3d.append(Vector3D(x, y, z))
            
        # Normale Vektoren extrahieren
        normal_pattern = r'facet normal\s+(-?\d+\.?\d*)\s+(-?\d+\.?\d*)\s+(-?\d+\.?\d*)'
        normal_matches = re.findall(normal_pattern, content)
        
        for match in normal_matches:
            x, y, z = float(match[0]), float(match[1]), float(match[2])
            self.normals.append(Vector3D(x, y, z))
            
        return {
            'vectors_3d': self.vectors_3d,
            'normals': self.normals,
            'format': 'stl',
            'count': len(self.vectors_3d)
        }

    def _read_xlsx(self, filepath: str) -> Dict:
        """Liest Excel-Datei mit Geometriedaten oder HE4-Profildaten"""
        try:
            # Prüfe pandas-Verfügbarkeit
            if not PANDAS_AVAILABLE:
                return {
                    'vectors_3d': [],
                    'vectors_2d': [],
                    'format': 'xlsx_error',
                    'count': 0,
                    'error': 'pandas not installed - use: pip install pandas openpyxl'
                }
            
            df = pd.read_excel(filepath)
            
            # Prüfe ob es eine HE4-Datei ist
            if 'HE4-S3-82-PL' in str(filepath) and ('_horizontal.xlsx' in str(filepath) or '_vertical.xlsx' in str(filepath)):
                return self._read_he4_profile(df, filepath)
            else:
                return self._read_generic_excel(df, filepath)
                
        except Exception as e:
            return {
                'vectors_3d': [],
                'vectors_2d': [],
                'format': 'xlsx_error',
                'count': 0,
                'error': str(e)
            }

    def _read_he4_profile(self, df, filepath: str) -> Dict:
        """Liest HE4-Profildaten korrekt"""
        try:
            # Bestimme Profiltyp aus Dateiname
            if '_horizontal.xlsx' in str(filepath):
                profile_type = "HORIZONTAL"
                deviation_col = 'Y_Coordinate'  # Korrekte horizontale Abweichung
            elif '_vertical.xlsx' in str(filepath):
                profile_type = "VERTIKAL"
                deviation_col = 'Profile_Height'  # Korrekte vertikale Abweichung
            else:
                profile_type = "UNKNOWN"
                deviation_col = None
            
            print(f"📊 HE4-PROFIL erkannt: {profile_type}")
            print(f"📋 Spalten: {list(df.columns)}")
            print(f"🎯 Abweichungsspalte: {deviation_col}")
            
            # Prüfe benötigte Spalten
            if 'Station' not in df.columns or deviation_col not in df.columns:
                print(f"❌ FEHLENDE SPALTEN! Benötigt: Station und {deviation_col}")
                return {
                    'vectors_3d': [],
                    'format': 'he4_error',
                    'count': 0,
                    'error': f'Missing columns: Station, {deviation_col}'
                }
            
            # Extrahiere gültige Daten
            stations = df['Station'].values
            deviations = df[deviation_col].values
            
            # Entferne NaN-Werte
            valid_mask = ~(pd.isna(stations) | pd.isna(deviations))
            stations = stations[valid_mask]
            deviations = deviations[valid_mask]
            
            print(f"✅ Geladene Datenpunkte: {len(stations)}")
            print(f"📏 Station-Bereich: {stations.min():.3f} - {stations.max():.3f} m")
            print(f"📐 Abweichungs-Bereich: {deviations.min():.6f} - {deviations.max():.6f} m")
            
            # Erstelle Vektoren für Visualisierung
            # Für Profile: Station = X-Achse, Abweichung = Y-Achse (horizontal) oder Z-Achse (vertikal)
            for i in range(len(stations)):
                if profile_type == "HORIZONTAL":
                    # Horizontale Abweichung: X=Station, Y=Abweichung, Z=0
                    vector = Vector3D(stations[i], deviations[i], 0.0)
                else:
                    # Vertikale Abweichung: X=Station, Y=0, Z=Abweichung
                    vector = Vector3D(stations[i], 0.0, deviations[i])
                
                self.vectors_3d.append(vector)
            
            return {
                'vectors_3d': self.vectors_3d,
                'format': 'he4',
                'count': len(self.vectors_3d),
                'profile_type': profile_type,
                'station_range': (stations.min(), stations.max()),
                'deviation_range': (deviations.min(), deviations.max()),
                'deviation_column': deviation_col
            }
            
        except Exception as e:
            print(f"❌ FEHLER beim HE4-Lesen: {e}")
            return {
                'vectors_3d': [],
                'format': 'he4_error',
                'count': 0,
                'error': str(e)
            }

    def _read_generic_excel(self, df, filepath: str) -> Dict:
        """Liest generische Excel-Datei mit Koordinaten"""
        try:
            # Versuche Standard-Koordinatenspalten zu finden
            coord_mappings = [
                ['x', 'y', 'z'],
                ['X', 'Y', 'Z'],
                ['X_Coordinate', 'Y_Coordinate', 'Z_Coordinate'],
                ['Point_X', 'Point_Y', 'Point_Z']
            ]
            
            used_columns = None
            for mapping in coord_mappings:
                if all(col in df.columns for col in mapping):
                    used_columns = mapping
                    break
            
            if used_columns:
                print(f"📊 Excel-Koordinaten gefunden: {used_columns}")
                for _, row in df.iterrows():
                    try:
                        x = float(row[used_columns[0]])
                        y = float(row[used_columns[1]])
                        z = float(row[used_columns[2]])
                        
                        if not (pd.isna(x) or pd.isna(y) or pd.isna(z)):
                            self.vectors_3d.append(Vector3D(x, y, z))
                    except (ValueError, TypeError):
                        continue
            else:
                # Fallback: Erste 3 numerische Spalten
                numeric_cols = df.select_dtypes(include=[np.number]).columns[:3]
                if len(numeric_cols) >= 3:
                    print(f"📊 Numerische Spalten verwendet: {list(numeric_cols)}")
                    for _, row in df.iterrows():
                        try:
                            x = float(row[numeric_cols[0]])
                            y = float(row[numeric_cols[1]])
                            z = float(row[numeric_cols[2]])
                            
                            if not (pd.isna(x) or pd.isna(y) or pd.isna(z)):
                                self.vectors_3d.append(Vector3D(x, y, z))
                        except (ValueError, TypeError):
                            continue
            
            return {
                'vectors_3d': self.vectors_3d,
                'format': 'xlsx',
                'count': len(self.vectors_3d)
            }
            
        except Exception as e:
            return {
                'vectors_3d': [],
                'format': 'xlsx_error',
                'count': 0,
                'error': str(e)
            }
        
    def create_sample_files(self):
        """Erstellt Beispieldateien zum Testen"""
        
        # CSV Beispiel
        csv_content = """x,y,z,label
1.0,2.0,3.0,Punkt1
-2.0,1.5,0.5,Punkt2
3.5,-1.0,2.0,Punkt3
0.0,0.0,1.0,Punkt4
2.0,2.0,-1.0,Punkt5"""
        
        with open('sample_vectors.csv', 'w', encoding='utf-8') as f:
            f.write(csv_content)
            
        # JSON Beispiel
        json_data = {
            "metadata": {
                "title": "Beispiel Geometrie",
                "created": "2025-06-11",
                "type": "3D Vektoren"
            },
            "vectors": [
                [1.0, 2.0, 3.0],
                [-2.0, 1.5, 0.5],
                [3.5, -1.0, 2.0],
                {"x": 0.0, "y": 0.0, "z": 1.0},
                {"x": 2.0, "y": 2.0, "z": -1.0}
            ]
        }
        
        with open('sample_vectors.json', 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)
            
        # TXT Beispiel
        txt_content = """# Beispiel Vektordaten
# Format: x y z
1.0 2.0 3.0
-2.0 1.5 0.5
3.5 -1.0 2.0
0.0 0.0 1.0
2.0 2.0 -1.0"""
        
        with open('sample_vectors.txt', 'w', encoding='utf-8') as f:
            f.write(txt_content)
            
        # OBJ Beispiel (einfacher Tetraeder)
        obj_content = """# Tetraeder
v 0.0 0.0 0.0
v 1.0 0.0 0.0
v 0.5 0.866 0.0
v 0.5 0.289 0.816
f 1 2 3
f 1 2 4
f 2 3 4
f 3 1 4"""
        
        with open('sample_tetrahedron.obj', 'w', encoding='utf-8') as f:
            f.write(obj_content)
            
        # Excel Beispiel
        import pandas as pd  # Für Excel-Support
        
        # Erstelle einige Beispieldaten
        excel_data = {
            "X-Koordinate": [1.0, -2.0, 3.5, 0.0, 2.0],
            "Y-Koordinate": [2.0, 1.5, -1.0, 0.0, 2.0],
            "Z-Koordinate": [3.0, 0.5, 2.0, 1.0, -1.0]
        }
        
        df = pd.DataFrame(excel_data)
        df.to_excel('sample_vectors.xlsx', index=False, engine='openpyxl')
            
        print("Beispieldateien erstellt:")
        print("- sample_vectors.csv")
        print("- sample_vectors.json") 
        print("- sample_vectors.txt")
        print("- sample_tetrahedron.obj")
        print("- sample_vectors.xlsx")

if __name__ == "__main__":
    reader = GeometryFileReader()
    reader.create_sample_files()
    
    # Teste alle Formate
    test_files = [
        'sample_vectors.csv',
        'sample_vectors.json',
        'sample_vectors.txt',
        'sample_tetrahedron.obj',
        'sample_vectors.xlsx'
    ]
    
    for filename in test_files:
        try:
            result = reader.read_file(filename)
            print(f"\n{filename}: {result['count']} Vektoren geladen")
            for i, vector in enumerate(result['vectors_3d'][:3]):  # Zeige erste 3
                print(f"  {i+1}: {vector}")
        except Exception as e:
            print(f"Fehler beim Lesen von {filename}: {e}")
