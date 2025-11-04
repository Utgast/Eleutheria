"""
HE4-S3-82-PL KABEL PROFIL ANALYZER
==================================

Speziell für die Analyse und chronologische Einordnung von
HE4-S3-82-PL Kabel-Profildateien mit vertikaler und horizontaler Paarung.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import re
from datetime import datetime
import os

class HE4ProfileAnalyzer:
    """Analyzer für HE4-S3-82-PL Kabel-Profildateien"""
    
    def __init__(self, base_path="."):
        self.base_path = Path(base_path)
        self.profiles = {}
        self.profile_pairs = {}
        self.chronological_order = []
        
    def scan_profile_files(self, pattern="HE4-S3-82-PL-*.xlsx"):
        """Scannt und kategorisiert alle Profildateien"""
        print("🔍 SCANNE HE4-S3-82-PL PROFILDATEIEN")
        print("=" * 50)
        
        # Finde alle passenden Dateien
        files = list(self.base_path.glob(pattern))
        if not files:
            # Fallback für andere Extensions
            extensions = ["*.xls", "*.csv", "*.xlsx"]
            for ext in extensions:
                files.extend(self.base_path.glob(f"HE4-S3-82-PL-*{ext}"))
        
        print(f"Gefundene Dateien: {len(files)}")
        
        for file_path in files:
            self._parse_profile_filename(file_path)
        
        self._build_chronological_order()
        self._build_profile_pairs()
        
        return len(files)
    
    def _parse_profile_filename(self, file_path):
        """Parst Dateinamen und extrahiert Profil-Informationen"""
        filename = file_path.name
        
        # Pattern: HE4-S3-82-PL-XXX-YYY_orientation
        pattern = r'HE4-S3-82-PL-(\d+)-(\d+)_?(horizontal|vertical)'
        match = re.search(pattern, filename)
        
        if match:
            start_point = int(match.group(1))
            end_point = int(match.group(2))
            orientation = match.group(3)
            
            # Erstelle Profil-ID
            profile_id = f"{start_point:03d}-{end_point:03d}"
            
            # Extrahiere Datei-Informationen
            file_stats = file_path.stat()
            
            profile_info = {
                'file_path': file_path,
                'filename': filename,
                'start_point': start_point,
                'end_point': end_point,
                'orientation': orientation,
                'profile_id': profile_id,
                'file_size': file_stats.st_size,
                'modified_date': datetime.fromtimestamp(file_stats.st_mtime),
                'segment_length': abs(end_point - start_point)
            }
            
            # Speichere in Dictionary
            if profile_id not in self.profiles:
                self.profiles[profile_id] = {}
            
            self.profiles[profile_id][orientation] = profile_info
            
            print(f"✓ {filename}: {profile_id} ({orientation})")
        else:
            print(f"⚠️  Unbekanntes Format: {filename}")
    
    def _build_chronological_order(self):
        """Erstellt chronologische Reihenfolge basierend auf Punkt-IDs"""
        print(f"\n📊 CHRONOLOGISCHE ANALYSE")
        print("-" * 30)
        
        # Sammle alle Start/End-Punkte
        all_points = set()
        for profile_id, orientations in self.profiles.items():
            for orientation, info in orientations.items():
                all_points.add(info['start_point'])
                all_points.add(info['end_point'])
        
        # Sortiere chronologisch
        sorted_points = sorted(all_points)
        print(f"Punkt-Bereich: {min(sorted_points)} bis {max(sorted_points)}")
        
        # Erstelle chronologische Segmente
        segments = []
        for profile_id in self.profiles.keys():
            # Extrahiere Start/End aus profile_id
            start, end = map(int, profile_id.split('-'))
            segments.append((start, end, profile_id))
        
        # Sortiere nach Start-Punkt, dann nach End-Punkt
        segments.sort(key=lambda x: (x[0], x[1]))
        self.chronological_order = segments
        
        print(f"Chronologische Reihenfolge:")
        for i, (start, end, profile_id) in enumerate(segments):
            print(f"  {i+1:2d}. {profile_id} (Punkte {start} → {end})")
    
    def _build_profile_pairs(self):
        """Erstellt Paare aus horizontalen und vertikalen Profilen"""
        print(f"\n🔄 VERTIKAL/HORIZONTAL PAARUNG")
        print("-" * 35)
        
        complete_pairs = 0
        incomplete_pairs = 0
        
        for profile_id, orientations in self.profiles.items():
            has_horizontal = 'horizontal' in orientations
            has_vertical = 'vertical' in orientations
            
            self.profile_pairs[profile_id] = {
                'has_horizontal': has_horizontal,
                'has_vertical': has_vertical,
                'is_complete': has_horizontal and has_vertical,
                'horizontal_info': orientations.get('horizontal'),
                'vertical_info': orientations.get('vertical')
            }
            
            if has_horizontal and has_vertical:
                complete_pairs += 1
                status = "✅ VOLLSTÄNDIG"
            else:
                incomplete_pairs += 1
                missing = []
                if not has_horizontal:
                    missing.append("horizontal")
                if not has_vertical:
                    missing.append("vertikal")
                status = f"❌ FEHLT: {', '.join(missing)}"
            
            print(f"  {profile_id}: {status}")
        
        print(f"\nZusammenfassung:")
        print(f"  ✅ Vollständige Paare: {complete_pairs}")
        print(f"  ❌ Unvollständige Paare: {incomplete_pairs}")
        print(f"  📊 Gesamt Profile: {len(self.profiles)}")
    
    def validate_chronological_sequence(self):
        """Validiert die chronologische Sequenz auf Lücken"""
        print(f"\n🔍 SEQUENZ-VALIDIERUNG")
        print("-" * 25)
        
        # Prüfe auf Lücken
        all_points = set()
        for start, end, profile_id in self.chronological_order:
            all_points.update(range(start, end + 1))
        
        min_point = min(all_points)
        max_point = max(all_points)
        expected_points = set(range(min_point, max_point + 1))
        missing_points = expected_points - all_points
        
        if missing_points:
            print(f"⚠️  Fehlende Punkte: {sorted(missing_points)}")
        else:
            print("✅ Keine Lücken in der Punkt-Sequenz")
        
        # Prüfe auf Überlappungen
        overlaps = []
        for i, (start1, end1, id1) in enumerate(self.chronological_order):
            for j, (start2, end2, id2) in enumerate(self.chronological_order[i+1:], i+1):
                # Prüfe auf Überlappung
                if start1 <= end2 and start2 <= end1:
                    overlap_start = max(start1, start2)
                    overlap_end = min(end1, end2)
                    if overlap_start <= overlap_end:
                        overlaps.append((id1, id2, overlap_start, overlap_end))
        
        if overlaps:
            print(f"⚠️  Überlappungen gefunden:")
            for id1, id2, start, end in overlaps:
                print(f"    {id1} ↔ {id2}: Punkte {start}-{end}")
        else:
            print("✅ Keine Überlappungen gefunden")
        
        return len(missing_points) == 0 and len(overlaps) == 0
    
    def create_profile_overview(self):
        """Erstellt eine umfassende Übersicht aller Profile"""
        print(f"\n📋 PROFIL-ÜBERSICHT")
        print("=" * 50)
        
        # Sortiere nach chronologischer Reihenfolge
        for i, (start, end, profile_id) in enumerate(self.chronological_order):
            pair_info = self.profile_pairs[profile_id]
            
            print(f"\n{i+1:2d}. PROFIL {profile_id} (Punkte {start} → {end})")
            print(f"    Segmentlänge: {end - start} Punkte")
            
            if pair_info['has_horizontal']:
                h_info = pair_info['horizontal_info']
                print(f"    📏 Horizontal: {h_info['filename']}")
                print(f"        Größe: {h_info['file_size']:,} Bytes")
                print(f"        Datum: {h_info['modified_date'].strftime('%d.%m.%Y %H:%M')}")
            else:
                print(f"    📏 Horizontal: ❌ FEHLT")
            
            if pair_info['has_vertical']:
                v_info = pair_info['vertical_info']
                print(f"    📐 Vertikal:   {v_info['filename']}")
                print(f"        Größe: {v_info['file_size']:,} Bytes")
                print(f"        Datum: {v_info['modified_date'].strftime('%d.%m.%Y %H:%M')}")
            else:
                print(f"    📐 Vertikal:   ❌ FEHLT")
    
    def create_visualization(self):
        """Erstellt eine Visualisierung der Profil-Struktur"""
        print(f"\n🎨 ERSTELLE VISUALISIERUNG...")
        
        if not self.chronological_order:
            print("❌ Keine Daten für Visualisierung verfügbar")
            return
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
        
        # Plot 1: Chronologische Übersicht
        profile_ids = [pid for _, _, pid in self.chronological_order]
        start_points = [start for start, _, _ in self.chronological_order]
        end_points = [end for _, end, _ in self.chronological_order]
        
        y_positions = range(len(profile_ids))
        
        # Horizontale Balken für Segmente
        for i, (start, end, pid) in enumerate(self.chronological_order):
            pair_info = self.profile_pairs[pid]
            
            # Farbe basierend auf Vollständigkeit
            if pair_info['is_complete']:
                color = 'green'
                alpha = 0.8
            else:
                color = 'red'
                alpha = 0.6
            
            ax1.barh(i, end - start, left=start, color=color, alpha=alpha, 
                    edgecolor='black', linewidth=1)
            
            # Beschriftung
            ax1.text(start + (end - start)/2, i, pid, 
                    ha='center', va='center', fontsize=8, fontweight='bold')
        
        ax1.set_xlabel('Punkt-ID')
        ax1.set_ylabel('Profil (chronologisch)')
        ax1.set_title('Chronologische Profil-Übersicht')
        ax1.set_yticks(y_positions)
        ax1.set_yticklabels([f"{i+1}" for i in y_positions])
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Vollständigkeits-Status
        complete_count = sum(1 for pair in self.profile_pairs.values() if pair['is_complete'])
        incomplete_count = len(self.profile_pairs) - complete_count
        
        ax2.pie([complete_count, incomplete_count], 
               labels=['Vollständig', 'Unvollständig'],
               colors=['green', 'red'],
               autopct='%1.1f%%',
               startangle=90)
        ax2.set_title('Profil-Vollständigkeit')
        
        # Plot 3: Segmentlängen
        segment_lengths = [end - start for start, end, _ in self.chronological_order]
        ax3.bar(range(len(segment_lengths)), segment_lengths, 
               color='blue', alpha=0.7, edgecolor='black')
        ax3.set_xlabel('Profil-Index')
        ax3.set_ylabel('Segmentlänge (Punkte)')
        ax3.set_title('Segmentlängen-Verteilung')
        ax3.grid(True, alpha=0.3)
        
        # Plot 4: Dateigrößen
        h_sizes = []
        v_sizes = []
        labels = []
        
        for _, _, pid in self.chronological_order:
            pair_info = self.profile_pairs[pid]
            
            h_size = pair_info['horizontal_info']['file_size'] / 1024 if pair_info['has_horizontal'] else 0
            v_size = pair_info['vertical_info']['file_size'] / 1024 if pair_info['has_vertical'] else 0
            
            h_sizes.append(h_size)
            v_sizes.append(v_size)
            labels.append(pid)
        
        x_pos = range(len(labels))
        width = 0.35
        
        ax4.bar([x - width/2 for x in x_pos], h_sizes, width, 
               label='Horizontal', color='lightblue', alpha=0.8)
        ax4.bar([x + width/2 for x in x_pos], v_sizes, width,
               label='Vertikal', color='lightcoral', alpha=0.8)
        
        ax4.set_xlabel('Profil')
        ax4.set_ylabel('Dateigröße (KB)')
        ax4.set_title('Dateigrößen-Vergleich')
        ax4.set_xticks(x_pos)
        ax4.set_xticklabels(labels, rotation=45, ha='right')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.suptitle('HE4-S3-82-PL Profil-Analyse', fontsize=16, y=1.02)
        plt.show()
        
        # Speichere Übersicht als Textdatei
        self._save_analysis_report()
    
    def _save_analysis_report(self):
        """Speichert einen detaillierten Analysebericht"""
        report_filename = "HE4_Profile_Analysis_Report.txt"
        
        with open(report_filename, 'w', encoding='utf-8') as f:
            f.write("HE4-S3-82-PL KABEL-PROFIL ANALYSE BERICHT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Analysedatum: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n\n")
            
            # Zusammenfassung
            f.write("ZUSAMMENFASSUNG:\n")
            f.write("-" * 15 + "\n")
            f.write(f"Gefundene Profile: {len(self.profiles)}\n")
            complete_pairs = sum(1 for pair in self.profile_pairs.values() if pair['is_complete'])
            f.write(f"Vollständige Paare: {complete_pairs}\n")
            f.write(f"Unvollständige Paare: {len(self.profiles) - complete_pairs}\n\n")
            
            # Chronologische Liste
            f.write("CHRONOLOGISCHE REIHENFOLGE:\n")
            f.write("-" * 28 + "\n")
            for i, (start, end, profile_id) in enumerate(self.chronological_order):
                pair_info = self.profile_pairs[profile_id]
                status = "✓" if pair_info['is_complete'] else "✗"
                f.write(f"{i+1:2d}. {status} {profile_id} (Punkte {start:03d}-{end:03d})\n")
            
            f.write("\nDETAILLIERTE PROFIL-INFORMATIONEN:\n")
            f.write("-" * 35 + "\n")
            
            for profile_id, pair_info in self.profile_pairs.items():
                f.write(f"\nPROFIL {profile_id}:\n")
                
                if pair_info['has_horizontal']:
                    h_info = pair_info['horizontal_info']
                    f.write(f"  Horizontal: {h_info['filename']}\n")
                    f.write(f"    Größe: {h_info['file_size']:,} Bytes\n")
                    f.write(f"    Datum: {h_info['modified_date'].strftime('%d.%m.%Y %H:%M')}\n")
                else:
                    f.write(f"  Horizontal: FEHLT\n")
                
                if pair_info['has_vertical']:
                    v_info = pair_info['vertical_info']
                    f.write(f"  Vertikal:   {v_info['filename']}\n")
                    f.write(f"    Größe: {v_info['file_size']:,} Bytes\n")
                    f.write(f"    Datum: {v_info['modified_date'].strftime('%d.%m.%Y %H:%M')}\n")
                else:
                    f.write(f"  Vertikal:   FEHLT\n")
        
        print(f"📁 Analysebericht gespeichert: {report_filename}")
    
    def get_missing_profiles(self):
        """Gibt eine Liste der fehlenden Profile zurück"""
        missing = {
            'horizontal': [],
            'vertical': [],
            'both': []
        }
        
        for profile_id, pair_info in self.profile_pairs.items():
            if not pair_info['has_horizontal'] and not pair_info['has_vertical']:
                missing['both'].append(profile_id)
            elif not pair_info['has_horizontal']:
                missing['horizontal'].append(profile_id)
            elif not pair_info['has_vertical']:
                missing['vertical'].append(profile_id)
        
        return missing
    
    def check_data_consistency(self):
        """Prüft die Konsistenz der Profil-Daten"""
        print(f"\n🔍 DATEN-KONSISTENZ PRÜFUNG")
        print("-" * 30)
        
        issues = []
        
        # Prüfe Dateigrößen
        for profile_id, pair_info in self.profile_pairs.items():
            if pair_info['is_complete']:
                h_size = pair_info['horizontal_info']['file_size']
                v_size = pair_info['vertical_info']['file_size']
                
                # Warnung bei großen Größenunterschieden
                size_ratio = max(h_size, v_size) / min(h_size, v_size) if min(h_size, v_size) > 0 else float('inf')
                if size_ratio > 3:  # Faktor 3 oder größer
                    issues.append(f"Große Dateigrößen-Differenz bei {profile_id}: {h_size:,} vs {v_size:,} Bytes")
        
        # Prüfe Datumsunterschiede
        for profile_id, pair_info in self.profile_pairs.items():
            if pair_info['is_complete']:
                h_date = pair_info['horizontal_info']['modified_date']
                v_date = pair_info['vertical_info']['modified_date']
                
                time_diff = abs((h_date - v_date).total_seconds())
                if time_diff > 3600:  # Mehr als 1 Stunde Unterschied
                    issues.append(f"Große Zeitdifferenz bei {profile_id}: {time_diff/3600:.1f} Stunden")
        
        if issues:
            print("⚠️  Gefundene Inkonsistenzen:")
            for issue in issues:
                print(f"  • {issue}")
        else:
            print("✅ Keine Inkonsistenzen gefunden")
        
        return len(issues) == 0

def main():
    """Hauptfunktion für HE4 Profil-Analyse"""
    print("🔌 HE4-S3-82-PL KABEL-PROFIL ANALYZER")
    print("=" * 60)
    
    # Aktueller Ordner als Beispiel
    current_dir = "."
    analyzer = HE4ProfileAnalyzer(current_dir)
    
    # Scanne Profile
    file_count = analyzer.scan_profile_files()
    
    if file_count == 0:
        print("\n❌ Keine HE4-S3-82-PL Profile gefunden!")
        print("\nErwartetes Dateiformat:")
        print("  HE4-S3-82-PL-XXX-YYY_horizontal.xlsx")
        print("  HE4-S3-82-PL-XXX-YYY_vertical.xlsx")
        print("\nBeispiel:")
        print("  HE4-S3-82-PL-024-045_horizontal.xlsx")
        print("  HE4-S3-82-PL-024-045_vertical.xlsx")
        return
    
    # Validiere Sequenz
    is_valid = analyzer.validate_chronological_sequence()
    
    # Erstelle Übersicht
    analyzer.create_profile_overview()
    
    # Prüfe Konsistenz
    is_consistent = analyzer.check_data_consistency()
    
    # Zeige fehlende Profile
    missing = analyzer.get_missing_profiles()
    if any(missing.values()):
        print(f"\n❌ FEHLENDE PROFILE:")
        if missing['horizontal']:
            print(f"  Nur Horizontal fehlt: {missing['horizontal']}")
        if missing['vertical']:
            print(f"  Nur Vertikal fehlt: {missing['vertical']}")
        if missing['both']:
            print(f"  Komplett fehlt: {missing['both']}")
    
    # Erstelle Visualisierung
    analyzer.create_visualization()
    
    # Endergebnis
    print(f"\n🎯 ANALYSE-ERGEBNIS:")
    print(f"   ✓ Sequenz-Validierung: {'✅ OK' if is_valid else '❌ FEHLER'}")
    print(f"   ✓ Daten-Konsistenz: {'✅ OK' if is_consistent else '⚠️ WARNUNG'}")
    print(f"   ✓ Profil-Vollständigkeit: {len([p for p in analyzer.profile_pairs.values() if p['is_complete']])}/{len(analyzer.profile_pairs)}")
    
    return analyzer

if __name__ == "__main__":
    analyzer = main()
