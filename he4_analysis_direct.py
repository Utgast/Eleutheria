#!/usr/bin/env python3
"""
Direct HE4 Profile Analysis
===========================
Analyzes HE4-S3-82-PL profile files for chronological ordering and pairing.
"""

import os
import glob

def analyze_he4_profiles():
    """Analyze HE4 profiles directly"""
    
    # Check if HE4 files exist
    he4_files = glob.glob('HE4-S3-82-PL-*.xlsx')
    print(f'Found {len(he4_files)} HE4 Excel files:')
    for f in sorted(he4_files):
        size_kb = os.path.getsize(f) // 1024 if os.path.exists(f) else 0
        print(f'  - {f} ({size_kb} KB)')

    print()

    # Expected file list
    file_list = [
        'HE4-S3-82-PL-024-045_horizontal.xlsx',
        'HE4-S3-82-PL-024-045_vertical.xlsx',
        'HE4-S3-82-PL-026-027_horizontal.xlsx', 
        'HE4-S3-82-PL-026-027_vertical.xlsx',
        'HE4-S3-82-PL-027-029_horizontal.xlsx',
        'HE4-S3-82-PL-027-029_vertical.xlsx',
        'HE4-S3-82-PL-029-031_horizontal.xlsx',
        'HE4-S3-82-PL-029-031_vertical.xlsx',
        'HE4-S3-82-PL-031-052_horizontal.xlsx',
        'HE4-S3-82-PL-031-052_vertical.xlsx',
        'HE4-S3-82-PL-045-026_horizontal.xlsx',
        'HE4-S3-82-PL-045-026_vertical.xlsx',
        'HE4-S3-82-PL-052-053_horizontal.xlsx',
        'HE4-S3-82-PL-052-053_vertical.xlsx',
        'HE4-S3-82-PL-053-063_horizontal.xlsx',
        'HE4-S3-82-PL-053-063_vertical.xlsx',
        'HE4-S3-82-PL-063-051_horizontal.xlsx',
        'HE4-S3-82-PL-063-051_vertical.xlsx'
    ]

    print('🔌 HE4-S3-82-PL PROFIL-ANALYSE')
    print('=' * 50)
    print(f'Analysiere {len(file_list)} erwartete Profildateien...')
    print()

    # Parse file names and analyze sequence
    profiles = {}
    issues = []

    for filename in file_list:
        # Check if file exists
        file_exists = os.path.exists(filename)
        if not file_exists:
            issues.append(f'❌ Datei nicht gefunden: {filename}')
            continue
            
        # Extract components
        parts = filename.replace('.xlsx', '').split('_')
        if len(parts) == 2:
            base_name = parts[0]
            orientation = parts[1]
            
            # Extract point IDs
            if 'HE4-S3-82-PL-' in base_name:
                points_part = base_name.replace('HE4-S3-82-PL-', '')
                if '-' in points_part:
                    try:
                        start_point, end_point = map(int, points_part.split('-'))
                        profile_id = f'{start_point:03d}-{end_point:03d}'
                        
                        if profile_id not in profiles:
                            profiles[profile_id] = {
                                'start': start_point,
                                'end': end_point,
                                'horizontal': None,
                                'vertical': None
                            }
                        
                        profiles[profile_id][orientation] = {
                            'filename': filename,
                            'exists': file_exists
                        }
                            
                    except ValueError:
                        issues.append(f'❌ Fehlerhafte Punkt-IDs: {filename}')

    # Show issues
    if issues:
        print('🚨 GEFUNDENE PROBLEME:')
        for issue in issues:
            print(f'   {issue}')
        print()

    # Analyze profiles
    print('📊 PROFIL-ANALYSE:')
    print('-' * 20)

    complete_pairs = 0
    incomplete_pairs = 0

    for profile_id in sorted(profiles.keys()):
        profile = profiles[profile_id]
        has_horizontal = profile['horizontal'] is not None
        has_vertical = profile['vertical'] is not None
        
        h_exists = profile['horizontal']['exists'] if has_horizontal else False
        v_exists = profile['vertical']['exists'] if has_vertical else False
        
        if has_horizontal and has_vertical and h_exists and v_exists:
            print(f'✅ {profile_id}: VOLLSTÄNDIG (H+V)')
            complete_pairs += 1
        else:
            print(f'⚠️  {profile_id}: UNVOLLSTÄNDIG', end='')
            if not has_horizontal or not h_exists:
                print(' [Horizontal fehlt]', end='')
            if not has_vertical or not v_exists:
                print(' [Vertikal fehlt]', end='')
            print()
            incomplete_pairs += 1

    print()
    print('📈 ZUSAMMENFASSUNG:')
    print(f'   Vollständige Paare: {complete_pairs}')
    print(f'   Unvollständige Paare: {incomplete_pairs}')
    print(f'   Gesamt Profile: {len(profiles)}')

    # Check chronological sequence
    print()
    print('🔗 CHRONOLOGISCHE SEQUENZ:')
    print('-' * 25)

    all_points = set()
    overlaps = []
    gaps = []

    for profile_id in sorted(profiles.keys()):
        profile = profiles[profile_id]
        start = profile['start']
        end = profile['end']
        
        current_points = set(range(start, end + 1))
        
        # Check for overlaps
        overlap_points = all_points.intersection(current_points)
        if overlap_points:
            overlaps.append(f'{profile_id}: Überlappung bei Punkten {sorted(overlap_points)}')
        
        all_points.update(current_points)

    # Check for gaps
    if all_points:
        min_point = min(all_points)
        max_point = max(all_points)
        expected_points = set(range(min_point, max_point + 1))
        missing_points = expected_points - all_points
        
        if missing_points:
            gaps.append(f'Fehlende Punkte: {sorted(missing_points)}')

    if overlaps:
        print('⚠️ ÜBERLAPPUNGEN:')
        for overlap in overlaps:
            print(f'   • {overlap}')
    else:
        print('✅ Keine Überlappungen gefunden')

    if gaps:
        print('⚠️ LÜCKEN:')
        for gap in gaps:
            print(f'   • {gap}')
    else:
        print('✅ Keine Lücken in der Sequenz')

    print()
    if all_points:
        print(f'📍 PUNKT-BEREICH: {min(all_points)} bis {max(all_points)}')
        status = "✅ CHRONOLOGISCH KORREKT" if not gaps and not overlaps else "⚠️ PROBLEME GEFUNDEN"
        print(f'📊 SEQUENZ-STATUS: {status}')
    
    # Detailed sequence analysis
    print()
    print('🔍 DETAILLIERTE SEQUENZ:')
    print('-' * 25)
    
    sequence_order = []
    for profile_id in sorted(profiles.keys()):
        profile = profiles[profile_id]
        sequence_order.append((profile['start'], profile['end'], profile_id))
    
    sequence_order.sort()
    
    for i, (start, end, profile_id) in enumerate(sequence_order):
        print(f'{i+1:2d}. {profile_id}: Punkte {start:03d} → {end:03d}')
    
    return {
        'total_profiles': len(profiles),
        'complete_pairs': complete_pairs,
        'incomplete_pairs': incomplete_pairs,
        'overlaps': overlaps,
        'gaps': gaps,
        'issues': issues,
        'point_range': (min(all_points), max(all_points)) if all_points else None,
        'chronologically_correct': not gaps and not overlaps
    }

if __name__ == "__main__":
    result = analyze_he4_profiles()
