"""
HE4-S3-82-PL DATEI-LISTE ANALYZER
=================================

Analysiert die bereitgestellte Liste der HE4-S3-82-PL Kabel-Profildateien
auf chronologische Reihenfolge und Vertikal/Horizontal-Paarung.
"""

def analyze_he4_profile_list():
    """Analysiert die HE4-Profildateien aus der bereitgestellten Liste"""
    
    # Ihre bereitgestellte Dateiliste
    file_list = [
        "HE4-S3-82-PL-024-045_horizontal",
        "HE4-S3-82-PL-024-045_vertical",
        "HE4-S3-82-PL-026-027_horizontal", 
        "HE4-S3-82-PL-026-027_vertical",
        "HE4-S3-82-PL-027-029_horizontal",
        "HE4-S3-82-PL-027-029_vertical",
        "HE4-S3-82-PL-029-031_horizontal",
        "HE4-S3-82-PL-029-031_vertical",
        "HE4-S3-82-PL-031-052_horizontal",
        "HE4-S3-82-PL-031-052_vertical",
        "HE4-S3-82-PL-045-026 _horizontal",  # Beachte: Leerzeichen vor _
        "HE4-S3-82-PL-045-026_vertical",
        "HE4-S3-82-PL-052-053_horizontal",
        "HE4-S3-82-PL-052-053_vertical",
        "HE4-S3-82-PL-053-063_horizontal",
        "HE4-S3-82-PL-053-063_vertical",
        "HE4-S3-82-PL-063-051_horizontal",
        "HE4-S3-82-PL-063-051_vertical"
    ]
    
    print("🔌 HE4-S3-82-PL PROFIL-ANALYSE")
    print("=" * 50)
    print(f"Analysiere {len(file_list)} Profildateien...")
    print()
    
    # Parse Dateinamen
    profiles = {}
    issues = []
    
    for filename in file_list:
        # Bereinige Dateinamen (entferne zusätzliche Leerzeichen)
        clean_filename = filename.replace(" _", "_")
        
        # Extrahiere Komponenten
        parts = clean_filename.split("_")
        if len(parts) == 2:
            base_name = parts[0]
            orientation = parts[1]
            
            # Extrahiere Punkt-IDs
            if "HE4-S3-82-PL-" in base_name:
                points_part = base_name.replace("HE4-S3-82-PL-", "")
                if "-" in points_part:
                    try:
                        start_point, end_point = map(int, points_part.split("-"))
                        profile_id = f"{start_point:03d}-{end_point:03d}"
                        
                        if profile_id not in profiles:
                            profiles[profile_id] = {
                                'start': start_point,
                                'end': end_point,
                                'horizontal': None,
                                'vertical': None
                            }
                        
                        profiles[profile_id][orientation] = {
                            'filename': filename,
                            'clean_filename': clean_filename
                        }
                        
                        if filename != clean_filename:
                            issues.append(f"⚠️ Leerzeichen in Dateiname: '{filename}' → '{clean_filename}'")
                            
                    except ValueError:
                        issues.append(f"❌ Fehlerhafte Punkt-IDs: {filename}")
                else:
                    issues.append(f"❌ Keine Punkt-Trennung gefunden: {filename}")
            else:
                issues.append(f"❌ Ungültiges Prefix: {filename}")
        else:
            issues.append(f"❌ Ungültiges Format: {filename}")
    
    # Zeige gefundene Issues
    if issues:
        print("🚨 GEFUNDENE PROBLEME:")
        for issue in issues:
            print(f"   {issue}")
        print()
    
    # Analysiere Profile
    print("📊 PROFIL-ANALYSE:")
    print("-" * 20)
    
    complete_pairs = 0
    incomplete_pairs = 0
    
    for profile_id in sorted(profiles.keys()):
        profile = profiles[profile_id]
        has_horizontal = profile['horizontal'] is not None
        has_vertical = profile['vertical'] is not None
        
        status = "✅" if has_horizontal and has_vertical else "❌"
        
        missing_parts = []
        if not has_horizontal:
            missing_parts.append("horizontal")
        if not has_vertical:
            missing_parts.append("vertikal")
        
        if has_horizontal and has_vertical:
            complete_pairs += 1
            print(f"  {status} {profile_id} (Punkte {profile['start']:03d}→{profile['end']:03d}) - VOLLSTÄNDIG")
        else:
            incomplete_pairs += 1
            print(f"  {status} {profile_id} (Punkte {profile['start']:03d}→{profile['end']:03d}) - FEHLT: {', '.join(missing_parts)}")
    
    print()
    print(f"📈 ZUSAMMENFASSUNG:")
    print(f"   • Vollständige Paare: {complete_pairs}")
    print(f"   • Unvollständige Paare: {incomplete_pairs}")
    print(f"   • Gesamt Profile: {len(profiles)}")
    print(f"   • Dateien insgesamt: {len(file_list)}")
    
    # Chronologische Analyse
    print(f"\n⏰ CHRONOLOGISCHE REIHENFOLGE:")
    print("-" * 35)
    
    # Sortiere nach Start-Punkt, dann End-Punkt
    sorted_profiles = sorted(profiles.items(), key=lambda x: (x[1]['start'], x[1]['end']))
    
    for i, (profile_id, profile) in enumerate(sorted_profiles):
        segment_length = profile['end'] - profile['start']
        completeness = "✓" if (profile['horizontal'] and profile['vertical']) else "✗"
        print(f"  {i+1:2d}. {completeness} {profile_id} | Punkte {profile['start']:03d}→{profile['end']:03d} | Länge: {segment_length:2d}")
    
    # Sequenz-Validierung
    print(f"\n🔍 SEQUENZ-VALIDIERUNG:")
    print("-" * 25)
    
    all_points = set()
    overlaps = []
    gaps = []
    
    for profile_id, profile in profiles.items():
        start, end = profile['start'], profile['end']
        
        # Sammle alle Punkte
        current_points = set(range(start, end + 1))
        
        # Prüfe auf Überlappungen mit existierenden Punkten
        overlap_points = all_points.intersection(current_points)
        if overlap_points:
            overlaps.append(f"{profile_id}: Überlappung bei Punkten {sorted(overlap_points)}")
        
        all_points.update(current_points)
    
    # Prüfe auf Lücken
    if all_points:
        min_point = min(all_points)
        max_point = max(all_points)
        expected_points = set(range(min_point, max_point + 1))
        missing_points = expected_points - all_points
        
        if missing_points:
            gaps.append(f"Fehlende Punkte: {sorted(missing_points)}")
    
    # Zeige Validierungsergebnisse
    if overlaps:
        print("⚠️ ÜBERLAPPUNGEN:")
        for overlap in overlaps:
            print(f"   • {overlap}")
    else:
        print("✅ Keine Überlappungen gefunden")
    
    if gaps:
        print("⚠️ LÜCKEN:")
        for gap in gaps:
            print(f"   • {gap}")
    else:
        print("✅ Keine Lücken in der Sequenz")
    
    # Spezielle Analyse
    print(f"\n🎯 SPEZIELLE BEOBACHTUNGEN:")
    print("-" * 30)
    
    # Sortierung prüfen
    sequence_issues = []
    for i in range(1, len(sorted_profiles)):
        prev_profile = sorted_profiles[i-1][1]
        curr_profile = sorted_profiles[i][1]
        
        # Prüfe ob es eine logische Progression gibt
        if curr_profile['start'] < prev_profile['end']:
            sequence_issues.append(f"Rückwärtsverweis: {sorted_profiles[i-1][0]} → {sorted_profiles[i][0]}")
    
    if sequence_issues:
        print("⚠️ SEQUENZ-ANOMALIEN:")
        for issue in sequence_issues:
            print(f"   • {issue}")
    else:
        print("✅ Logische Sequenz-Progression")
    
    # Auffällige Profile identifizieren
    print(f"\n🔎 AUFFÄLLIGE PROFILE:")
    print("-" * 25)
    
    # Besonders lange Segmente
    long_segments = [(pid, p) for pid, p in profiles.items() if (p['end'] - p['start']) > 20]
    if long_segments:
        print("📏 Lange Segmente (>20 Punkte):")
        for pid, profile in long_segments:
            length = profile['end'] - profile['start']
            print(f"   • {pid}: {length} Punkte")
    
    # Kurze Segmente
    short_segments = [(pid, p) for pid, p in profiles.items() if (p['end'] - p['start']) < 5]
    if short_segments:
        print("📏 Kurze Segmente (<5 Punkte):")
        for pid, profile in short_segments:
            length = profile['end'] - profile['start']
            print(f"   • {pid}: {length} Punkte")
    
    # Rückwärtsgerichtete Segmente
    backwards = [(pid, p) for pid, p in profiles.items() if p['start'] > p['end']]
    if backwards:
        print("🔄 Rückwärtsgerichtete Segmente:")
        for pid, profile in backwards:
            print(f"   • {pid}: {profile['start']} → {profile['end']}")
    
    # Endergebnis
    print(f"\n🎉 ANALYSE-ERGEBNIS:")
    print("=" * 25)
    
    success_rate = (complete_pairs / len(profiles)) * 100 if profiles else 0
    
    if success_rate == 100 and not overlaps and not gaps and not sequence_issues:
        result = "🟢 PERFEKT"
        description = "Alle Profile sind vollständig und chronologisch korrekt eingelesen!"
    elif success_rate >= 80 and not overlaps and not gaps:
        result = "🟡 GUT"
        description = "Profil-Struktur ist größtenteils korrekt."
    elif success_rate >= 50:
        result = "🟠 AKZEPTABEL"
        description = "Profile sind teilweise korrekt, aber es gibt Verbesserungsbedarf."
    else:
        result = "🔴 PROBLEMATISCH"
        description = "Erhebliche Probleme bei der Profil-Struktur gefunden."
    
    print(f"Status: {result}")
    print(f"Vollständigkeit: {success_rate:.1f}%")
    print(f"Bewertung: {description}")
    
    return {
        'profiles': profiles,
        'complete_pairs': complete_pairs,
        'incomplete_pairs': incomplete_pairs,
        'success_rate': success_rate,
        'overlaps': overlaps,
        'gaps': gaps,
        'issues': issues
    }

if __name__ == "__main__":
    result = analyze_he4_profile_list()
