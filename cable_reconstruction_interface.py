"""
Kabel Import und Rekonstruktion Interface
=========================================

Benutzerfreundliches Interface zur Kabelrekonstruktion aus verschiedenen Dateiformaten.
"""

from cable_geometry_reconstruction import CableGeometry, CablePoint
from geometry_file_reader import GeometryFileReader
import os
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

class CableReconstructionInterface:
    """Benutzerfreundliches Interface für Kabelrekonstruktion"""
    
    def __init__(self):
        self.cables = {}  # Dictionary für mehrere Kabel
        self.current_cable_name = None
    
    def load_cable_from_file(self, filepath, cable_name=None):
        """Lädt Kabel aus einer Datei"""
        if cable_name is None:
            cable_name = Path(filepath).stem
            
        cable = CableGeometry()
        
        try:
            points_loaded = cable.load_from_file(filepath)
            if points_loaded > 0:
                self.cables[cable_name] = cable
                self.current_cable_name = cable_name
                print(f"Kabel '{cable_name}' erfolgreich geladen.")
                return True
            else:
                print(f"Keine Punkte in Datei {filepath} gefunden.")
                return False
        except Exception as e:
            print(f"Fehler beim Laden von {filepath}: {e}")
            return False
    
    def reconstruct_current_cable(self, method="minimum_spanning_tree"):
        """Rekonstruiert das aktuell geladene Kabel"""
        if not self.current_cable_name:
            print("Kein Kabel geladen. Verwenden Sie load_cable_from_file() zuerst.")
            return
            
        cable = self.cables[self.current_cable_name]
        
        print(f"Rekonstruiere Kabel '{self.current_cable_name}'...")
        
        # Ordne Punkte
        cable.order_points_along_cable(method=method)
        
        # Erstelle Segmente
        cable.create_cable_segments()
        
        # Berechne Krümmung
        cable.calculate_curvature()
        
        print("Rekonstruktion abgeschlossen!")
        return cable
    
    def compare_reconstruction_methods(self):
        """Vergleicht verschiedene Rekonstruktionsmethoden"""
        if not self.current_cable_name:
            print("Kein Kabel geladen.")
            return
            
        original_cable = self.cables[self.current_cable_name]
        methods = ["nearest_neighbor", "minimum_spanning_tree"]
        
        results = {}
        
        for method in methods:
            # Erstelle Kopie des Kabels
            cable_copy = CableGeometry()
            cable_copy.points = [CablePoint(p.x, p.y, p.z, p.index) for p in original_cable.points]
            
            # Rekonstruiere mit dieser Methode
            cable_copy.order_points_along_cable(method=method)
            cable_copy.create_cable_segments()
            cable_copy.calculate_curvature()
            
            # Sammle Statistiken
            stats = cable_copy.get_cable_statistics()
            results[method] = {
                'cable': cable_copy,
                'stats': stats
            }
        
        # Zeige Vergleich
        print("\nVergleich der Rekonstruktionsmethoden:")
        print("-" * 50)
        
        for method, data in results.items():
            stats = data['stats']
            print(f"\n{method.upper()}:")
            print(f"  Gesamtlänge: {stats.get('total_length', 0):.3f}")
            print(f"  Durchschn. Segmentlänge: {stats.get('avg_segment_length', 0):.3f}")
            print(f"  Krümmungspunkte: {stats.get('curvature_points', 0)}")
            if 'avg_curvature' in stats:
                print(f"  Durchschn. Krümmung: {stats['avg_curvature']:.3f}")
        
        return results
    
    def visualize_current_cable(self, interactive=True):
        """Visualisiert das aktuelle Kabel"""
        if not self.current_cable_name:
            print("Kein Kabel geladen.")
            return
            
        cable = self.cables[self.current_cable_name]
        
        if not cable.ordered_points:
            print("Kabel noch nicht rekonstruiert. Führen Sie reconstruct_current_cable() aus.")
            return
            
        cable.visualize_cable_reconstruction(interactive=interactive)
    
    def analyze_cable_quality(self):
        """Analysiert die Qualität der Kabelrekonstruktion"""
        if not self.current_cable_name:
            print("Kein Kabel geladen.")
            return
            
        cable = self.cables[self.current_cable_name]
        
        if not cable.ordered_points:
            print("Kabel noch nicht rekonstruiert.")
            return
            
        print(f"\nQualitätsanalyse für Kabel '{self.current_cable_name}':")
        print("=" * 50)
        
        # Grundstatistiken
        stats = cable.get_cable_statistics()
        
        print(f"Grundinformationen:")
        print(f"  - Anzahl Punkte: {stats['total_points']}")
        print(f"  - Anzahl Segmente: {stats['total_segments']}")
        print(f"  - Gesamtlänge: {stats['total_length']:.3f}")
        
        if 'avg_segment_length' in stats:
            print(f"\nSegmentanalyse:")
            print(f"  - Durchschnittliche Segmentlänge: {stats['avg_segment_length']:.3f}")
            print(f"  - Minimale Segmentlänge: {stats['min_segment_length']:.3f}")
            print(f"  - Maximale Segmentlänge: {stats['max_segment_length']:.3f}")
            print(f"  - Standardabweichung: {stats['segment_length_std']:.3f}")
            
            # Qualitätsbewertung basierend auf Segmentlängen
            length_ratio = stats['max_segment_length'] / stats['min_segment_length'] if stats['min_segment_length'] > 0 else float('inf')
            if length_ratio < 3:
                length_quality = "Sehr gut"
            elif length_ratio < 5:
                length_quality = "Gut"
            elif length_ratio < 10:
                length_quality = "Mittel"
            else:
                length_quality = "Schlecht"
            
            print(f"  - Längen-Gleichmäßigkeit: {length_quality} (Verhältnis: {length_ratio:.2f})")
        
        if 'avg_curvature' in stats:
            print(f"\nKrümmungsanalyse:")
            print(f"  - Krümmungspunkte: {stats['curvature_points']}")
            print(f"  - Durchschnittliche Krümmung: {stats['avg_curvature']:.3f}")
            print(f"  - Maximale Krümmung: {stats['max_curvature']:.3f}")
        
        # Erkenne problematische Bereiche
        features = cable.detect_cable_features()
        print(f"\nErkannte Merkmale:")
        print(f"  - Scharfe Biegungen: {len(features['sharp_bends'])}")
        print(f"  - Sanfte Kurven: {len(features['gentle_curves'])}")
        print(f"  - Gerade Abschnitte: {len(features['straight_sections'])}")
        
        # Gesamtbewertung
        if stats['total_points'] < 10:
            overall_quality = "Unzureichend (zu wenige Punkte)"
        elif length_quality in ["Sehr gut", "Gut"] and stats.get('curvature_points', 0) > 0:
            overall_quality = "Sehr gut"
        elif length_quality in ["Gut", "Mittel"]:
            overall_quality = "Gut"
        else:
            overall_quality = "Verbesserungswürdig"
        
        print(f"\nGesamtbewertung: {overall_quality}")
        
        return stats, features
    
    def export_current_cable(self, filepath=None):
        """Exportiert das aktuelle Kabel"""
        if not self.current_cable_name:
            print("Kein Kabel geladen.")
            return
            
        if filepath is None:
            filepath = f"{self.current_cable_name}_reconstructed.json"
            
        cable = self.cables[self.current_cable_name]
        cable.export_cable_data(filepath)
    
    def list_loaded_cables(self):
        """Listet alle geladenen Kabel auf"""
        if not self.cables:
            print("Keine Kabel geladen.")
            return
            
        print("Geladene Kabel:")
        for name, cable in self.cables.items():
            marker = " (aktuell)" if name == self.current_cable_name else ""
            points_count = len(cable.points)
            is_reconstructed = len(cable.ordered_points) > 0
            status = "rekonstruiert" if is_reconstructed else "nicht rekonstruiert"
            print(f"  - {name}: {points_count} Punkte, {status}{marker}")
    
    def switch_to_cable(self, cable_name):
        """Wechselt zu einem anderen geladenen Kabel"""
        if cable_name in self.cables:
            self.current_cable_name = cable_name
            print(f"Gewechselt zu Kabel '{cable_name}'.")
        else:
            print(f"Kabel '{cable_name}' nicht gefunden.")
            self.list_loaded_cables()

def interactive_cable_reconstruction():
    """Interaktive Kabelrekonstruktion"""
    interface = CableReconstructionInterface()
    
    print("Interaktive Kabelrekonstruktion")
    print("=" * 40)
    print()
    
    # Suche nach verfügbaren Dateien
    current_dir = Path('.')
    supported_files = []
    for ext in ['.csv', '.json', '.txt', '.obj']:
        supported_files.extend(current_dir.glob(f'*{ext}'))
    
    if supported_files:
        print("Verfügbare Geometriedateien:")
        for i, file in enumerate(supported_files, 1):
            print(f"  {i}: {file.name}")
    else:
        print("Keine unterstützten Dateien gefunden.")
        return
    
    print("\nOptionen:")
    print("  <nummer>: Datei laden")
    print("  'reconstruct': Aktuelles Kabel rekonstruieren")
    print("  'compare': Rekonstruktionsmethoden vergleichen")
    print("  'visualize': Kabel visualisieren")
    print("  'analyze': Qualität analysieren")
    print("  'export': Kabel exportieren")
    print("  'list': Geladene Kabel auflisten")
    print("  'quit': Beenden")
    
    while True:
        try:
            command = input("\nEingabe: ").strip().lower()
            
            if command == 'quit':
                break
            elif command.isdigit():
                file_num = int(command) - 1
                if 0 <= file_num < len(supported_files):
                    file_path = supported_files[file_num]
                    interface.load_cable_from_file(str(file_path))
                else:
                    print("Ungültige Dateinummer.")
            elif command == 'reconstruct':
                print("Wählen Sie Rekonstruktionsmethode:")
                print("  1: Nearest Neighbor (schnell)")
                print("  2: Minimum Spanning Tree (genauer)")
                method_choice = input("Methode (1-2): ").strip()
                
                if method_choice == '1':
                    method = "nearest_neighbor"
                elif method_choice == '2':
                    method = "minimum_spanning_tree"
                else:
                    method = "minimum_spanning_tree"
                    print("Verwende Standard-Methode: Minimum Spanning Tree")
                
                interface.reconstruct_current_cable(method=method)
            elif command == 'compare':
                interface.compare_reconstruction_methods()
            elif command == 'visualize':
                interactive_choice = input("Interaktive Visualisierung? (j/n): ").strip().lower()
                interactive = interactive_choice in ['j', 'ja', 'y', 'yes', '']
                interface.visualize_current_cable(interactive=interactive)
            elif command == 'analyze':
                interface.analyze_cable_quality()
            elif command == 'export':
                filename = input("Exportdateiname (Enter für Standard): ").strip()
                if filename:
                    interface.export_current_cable(filename)
                else:
                    interface.export_current_cable()
            elif command == 'list':
                interface.list_loaded_cables()
            else:
                print("Unbekannter Befehl.")
        
        except KeyboardInterrupt:
            print("\nProgramm beendet.")
            break
        except Exception as e:
            print(f"Fehler: {e}")

if __name__ == "__main__":
    interactive_cable_reconstruction()
