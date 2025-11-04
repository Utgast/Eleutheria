#!/usr/bin/env python3
"""
HE4 Profile Viewer - Nur Profile, keine Demos
===========================================
Zeigt HE4-Kabelprofile direkt und korrekt an.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import os

class HE4ProfileViewer:
    def __init__(self):
        self.profiles = []
    
    def load_he4_profile(self, file_path):
        """Lädt ein HE4-Profil korrekt"""
        try:
            df = pd.read_excel(file_path)
            
            # Bestimme Profiltyp und korrekte Spalten
            if '_horizontal.xlsx' in str(file_path):
                profile_type = "HORIZONTAL"
                deviation_col = 'Y_Coordinate'  # Korrekte horizontale Abweichung
                color = 'blue'
                marker = 'o'
            elif '_vertical.xlsx' in str(file_path):
                profile_type = "VERTIKAL"
                deviation_col = 'Profile_Height'  # Korrekte vertikale Abweichung
                color = 'red'
                marker = 's'
            else:
                print(f"❌ Unbekannter Profiltyp: {file_path}")
                return None
            
            # Prüfe Spalten
            if 'Station' not in df.columns or deviation_col not in df.columns:
                print(f"❌ FEHLENDE SPALTEN in {file_path}!")
                print(f"   Benötigt: Station, {deviation_col}")
                print(f"   Vorhanden: {list(df.columns)}")
                return None
            
            # Extrahiere gültige Daten
            stations = df['Station'].values
            deviations = df[deviation_col].values
            
            # Entferne NaN-Werte
            valid_mask = ~(pd.isna(stations) | pd.isna(deviations))
            stations = stations[valid_mask]
            deviations = deviations[valid_mask]
            
            profile_data = {
                'file_name': Path(file_path).name,
                'profile_type': profile_type,
                'stations': stations,
                'deviations': deviations,
                'deviation_col': deviation_col,
                'color': color,
                'marker': marker,
                'base_name': Path(file_path).name.replace('_horizontal.xlsx', '').replace('_vertical.xlsx', '')
            }
            
            print(f"✅ {profile_type} Profil geladen: {len(stations)} Punkte")
            print(f"   Station: {stations.min():.3f} - {stations.max():.3f} m")
            print(f"   Abweichung: {deviations.min():.6f} - {deviations.max():.6f} m")
            
            return profile_data
            
        except Exception as e:
            print(f"❌ FEHLER beim Laden von {file_path}: {e}")
            return None
    
    def find_all_he4_files(self):
        """Findet alle HE4-Dateien"""
        he4_files = list(Path(".").glob("HE4-S3-82-PL-*.xlsx"))
        he4_files.sort()
        
        print(f"🔍 Gefundene HE4-Dateien: {len(he4_files)}")
        for file in he4_files:
            print(f"   📁 {file.name}")
        
        return he4_files
    
    def load_all_profiles(self):
        """Lädt alle HE4-Profile"""
        he4_files = self.find_all_he4_files()
        
        if not he4_files:
            print("❌ Keine HE4-Dateien gefunden!")
            return False
        
        print(f"\n📊 LADE ALLE PROFILE...")
        print("=" * 50)
        
        for file_path in he4_files:
            profile = self.load_he4_profile(file_path)
            if profile:
                self.profiles.append(profile)
        
        print(f"\n✅ {len(self.profiles)} Profile erfolgreich geladen")
        return len(self.profiles) > 0
    
    def show_single_profile(self, file_path):
        """Zeigt ein einzelnes Profil"""
        profile = self.load_he4_profile(file_path)
        if not profile:
            return
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        ax.plot(profile['stations'], profile['deviations'], 
                color=profile['color'], marker=profile['marker'], 
                linewidth=2, markersize=4, alpha=0.8,
                label=f"{profile['profile_type']} Profil")
        
        ax.set_xlabel('Station (m)')
        ax.set_ylabel(f'{profile["profile_type"]} Abweichung (m)')
        ax.set_title(f'HE4 Kabel-Profil: {profile["base_name"]}\n{profile["profile_type"]} - {len(profile["stations"])} Messpunkte')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        # Null-Linie
        ax.axhline(y=0, color='black', linestyle='--', alpha=0.5, linewidth=1)
        
        # Statistiken im Plot
        stats_text = f'Bereich: {profile["deviations"].min():.4f} bis {profile["deviations"].max():.4f} m\n'
        stats_text += f'Max. Betrag: {max(abs(profile["deviations"].min()), abs(profile["deviations"].max())):.4f} m\n'
        stats_text += f'Mittelwert: {profile["deviations"].mean():.4f} m\n'
        stats_text += f'Std.-Abw.: {profile["deviations"].std():.4f} m'
        
        ax.text(0.02, 0.98, stats_text, transform=ax.transAxes, 
                verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        plt.tight_layout()
        plt.show()
        
        # Terminal-Ausgabe
        print(f"\n📈 PROFIL-DETAILS:")
        print(f"   Datei: {profile['file_name']}")
        print(f"   Typ: {profile['profile_type']}")
        print(f"   Messpunkte: {len(profile['stations'])}")
        print(f"   Station-Bereich: {profile['stations'].min():.3f} - {profile['stations'].max():.3f} m")
        print(f"   Abweichungs-Bereich: {profile['deviations'].min():.6f} - {profile['deviations'].max():.6f} m")
        print(f"   Max. Betrag-Abweichung: {max(abs(profile['deviations'].min()), abs(profile['deviations'].max())):.6f} m")
    
    def show_profile_pair(self, base_name):
        """Zeigt ein horizontales und vertikales Profilpaar"""
        h_file = f"{base_name}_horizontal.xlsx"
        v_file = f"{base_name}_vertical.xlsx"
        
        if not Path(h_file).exists() or not Path(v_file).exists():
            print(f"❌ Profil-Paar nicht komplett: {base_name}")
            print(f"   Horizontal: {'✅' if Path(h_file).exists() else '❌'} {h_file}")
            print(f"   Vertikal: {'✅' if Path(v_file).exists() else '❌'} {v_file}")
            return
        
        h_profile = self.load_he4_profile(h_file)
        v_profile = self.load_he4_profile(v_file)
        
        if not h_profile or not v_profile:
            print(f"❌ Fehler beim Laden von {base_name}")
            return
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
        
        # Horizontales Profil
        ax1.plot(h_profile['stations'], h_profile['deviations'], 
                 color='blue', marker='o', linewidth=2, markersize=3, alpha=0.8,
                 label='Horizontale Abweichung')
        ax1.set_ylabel('Horizontale Abweichung (m)')
        ax1.set_title(f'HE4 Kabel-Profile: {base_name}')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.axhline(y=0, color='black', linestyle='--', alpha=0.5, linewidth=1)
        
        # Vertikales Profil
        ax2.plot(v_profile['stations'], v_profile['deviations'], 
                 color='red', marker='s', linewidth=2, markersize=3, alpha=0.8,
                 label='Vertikale Abweichung')
        ax2.set_xlabel('Station (m)')
        ax2.set_ylabel('Vertikale Abweichung (m)')
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        ax2.axhline(y=0, color='black', linestyle='--', alpha=0.5, linewidth=1)
        
        # Statistiken
        h_stats = f'H-Bereich: {h_profile["deviations"].min():.4f} bis {h_profile["deviations"].max():.4f} m'
        v_stats = f'V-Bereich: {v_profile["deviations"].min():.4f} bis {v_profile["deviations"].max():.4f} m'
        
        ax1.text(0.02, 0.95, h_stats, transform=ax1.transAxes, 
                bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.8))
        ax2.text(0.02, 0.95, v_stats, transform=ax2.transAxes, 
                bbox=dict(boxstyle='round', facecolor='lightcoral', alpha=0.8))
        
        plt.tight_layout()
        plt.show()
        
        # Terminal-Ausgabe
        print(f"\n📊 PROFIL-PAAR: {base_name}")
        print(f"   Horizontale Abweichung: {h_profile['deviations'].min():.6f} bis {h_profile['deviations'].max():.6f} m")
        print(f"   Vertikale Abweichung: {v_profile['deviations'].min():.6f} bis {v_profile['deviations'].max():.6f} m")
        print(f"   Max. H-Betrag: {max(abs(h_profile['deviations'].min()), abs(h_profile['deviations'].max())):.6f} m")
        print(f"   Max. V-Betrag: {max(abs(v_profile['deviations'].min()), abs(v_profile['deviations'].max())):.6f} m")
    
    def show_all_profiles_overview(self):
        """Zeigt Übersicht aller Profile"""
        if not self.profiles:
            if not self.load_all_profiles():
                return
        
        # Gruppiere nach Basis-Namen
        profile_pairs = {}
        for profile in self.profiles:
            base = profile['base_name']
            if base not in profile_pairs:
                profile_pairs[base] = {}
            profile_pairs[base][profile['profile_type']] = profile
        
        # Zeige alle Profilpaare
        fig, axes = plt.subplots(len(profile_pairs), 2, figsize=(16, 4*len(profile_pairs)), 
                                sharex=True, sharey='col')
        
        if len(profile_pairs) == 1:
            axes = axes.reshape(1, -1)
        
        for i, (base_name, pair) in enumerate(sorted(profile_pairs.items())):
            # Horizontales Profil
            if 'HORIZONTAL' in pair:
                h = pair['HORIZONTAL']
                axes[i, 0].plot(h['stations'], h['deviations'], 
                               color='blue', marker='o', linewidth=1.5, markersize=2, alpha=0.8)
                axes[i, 0].set_title(f'{base_name} - Horizontal')
                axes[i, 0].grid(True, alpha=0.3)
                axes[i, 0].axhline(y=0, color='black', linestyle='--', alpha=0.5, linewidth=1)
                
                if i == len(profile_pairs) - 1:
                    axes[i, 0].set_xlabel('Station (m)')
                axes[i, 0].set_ylabel('H-Abweichung (m)')
            
            # Vertikales Profil
            if 'VERTIKAL' in pair:
                v = pair['VERTIKAL']
                axes[i, 1].plot(v['stations'], v['deviations'], 
                               color='red', marker='s', linewidth=1.5, markersize=2, alpha=0.8)
                axes[i, 1].set_title(f'{base_name} - Vertikal')
                axes[i, 1].grid(True, alpha=0.3)
                axes[i, 1].axhline(y=0, color='black', linestyle='--', alpha=0.5, linewidth=1)
                
                if i == len(profile_pairs) - 1:
                    axes[i, 1].set_xlabel('Station (m)')
                axes[i, 1].set_ylabel('V-Abweichung (m)')
        
        plt.suptitle('HE4 Kabel-Profile - Komplette Übersicht', fontsize=16)
        plt.tight_layout()
        plt.show()
        
        # Terminal-Zusammenfassung
        print(f"\n📊 VOLLSTÄNDIGE PROFIL-ÜBERSICHT")
        print("=" * 60)
        print(f"Anzahl Profilpaare: {len(profile_pairs)}")
        
        for base_name, pair in sorted(profile_pairs.items()):
            h_status = "✅" if 'HORIZONTAL' in pair else "❌"
            v_status = "✅" if 'VERTIKAL' in pair else "❌"
            print(f"  {base_name}: H{h_status} V{v_status}")
            
            if 'HORIZONTAL' in pair and 'VERTIKAL' in pair:
                h_max = max(abs(pair['HORIZONTAL']['deviations'].min()), abs(pair['HORIZONTAL']['deviations'].max()))
                v_max = max(abs(pair['VERTIKAL']['deviations'].min()), abs(pair['VERTIKAL']['deviations'].max()))
                print(f"    Max H-Abweichung: {h_max:.6f} m")
                print(f"    Max V-Abweichung: {v_max:.6f} m")

def main():
    """Hauptfunktion - Direkte HE4-Profil-Anzeige"""
    print("🔌 HE4 PROFILE VIEWER - Nur Profile, keine Demos")
    print("=" * 60)
    
    viewer = HE4ProfileViewer()
    
    # Verfügbare HE4-Dateien anzeigen
    he4_files = viewer.find_all_he4_files()
    
    if not he4_files:
        print("❌ Keine HE4-Dateien gefunden!")
        return
    
    # Zeige Menü
    print(f"\n📋 OPTIONEN:")
    print("1. Einzelnes Profil anzeigen")
    print("2. Profil-Paar anzeigen (horizontal + vertikal)")
    print("3. Alle Profile - Komplette Übersicht")
    print("4. Erstes Profil (schnell)")
    
    try:
        choice = input("\nWähle Option (1-4, oder Enter für Option 3): ").strip()
        
        if choice == "1":
            print("\nVerfügbare Dateien:")
            for i, file in enumerate(he4_files):
                print(f"  {i+1}. {file.name}")
            
            file_num = input(f"Datei-Nummer (1-{len(he4_files)}): ").strip()
            if file_num.isdigit() and 1 <= int(file_num) <= len(he4_files):
                viewer.show_single_profile(he4_files[int(file_num)-1])
            else:
                print("❌ Ungültige Auswahl")
        
        elif choice == "2":
            # Finde verfügbare Basis-Namen
            base_names = set()
            for file in he4_files:
                base = file.name.replace('_horizontal.xlsx', '').replace('_vertical.xlsx', '')
                base_names.add(base)
            
            print(f"\nVerfügbare Profil-Paare:")
            for i, base in enumerate(sorted(base_names)):
                h_exists = Path(f"{base}_horizontal.xlsx").exists()
                v_exists = Path(f"{base}_vertical.xlsx").exists()
                status = "✅ Komplett" if (h_exists and v_exists) else "❌ Unvollständig"
                print(f"  {i+1}. {base} {status}")
            
            pair_num = input(f"Paar-Nummer (1-{len(base_names)}): ").strip()
            if pair_num.isdigit() and 1 <= int(pair_num) <= len(base_names):
                selected_base = sorted(base_names)[int(pair_num)-1]
                viewer.show_profile_pair(selected_base)
            else:
                print("❌ Ungültige Auswahl")
        
        elif choice == "4":
            # Zeige erstes verfügbares Profil
            viewer.show_single_profile(he4_files[0])
        
        else:
            # Standard: Alle Profile anzeigen
            viewer.show_all_profiles_overview()
    
    except KeyboardInterrupt:
        print("\n\n👋 Programm beendet.")
    except Exception as e:
        print(f"❌ Fehler: {e}")

if __name__ == "__main__":
    main()
