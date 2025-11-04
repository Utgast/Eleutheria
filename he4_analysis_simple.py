# -*- coding: utf-8 -*-
"""
HE4-S3-82-PL Profile Analysis
Simple analysis of the HE4 profile files in the workspace
"""

import os
import glob
from collections import defaultdict

def analyze_he4_profiles():
    """Analyze HE4 profile files in the current directory"""
    
    print("🔌 HE4-S3-82-PL PROFILE ANALYSIS")
    print("=" * 50)
    
    # Find all HE4 Excel files
    pattern = "HE4-S3-82-PL-*.xlsx"
    files = glob.glob(pattern)
    
    print(f"Found {len(files)} HE4 profile files:")
    for f in sorted(files):
        print(f"  • {f}")
    print()
    
    # Parse filenames
    profiles = defaultdict(dict)
    issues = []
    
    for filename in files:
        # Remove .xlsx extension
        base_name = filename.replace('.xlsx', '')
        
        # Split by underscore
        parts = base_name.split('_')
        if len(parts) == 2:
            prefix = parts[0]
            orientation = parts[1]
            
            # Extract point range
            if "HE4-S3-82-PL-" in prefix:
                points_part = prefix.replace("HE4-S3-82-PL-", "")
                if "-" in points_part:
                    try:
                        start_str, end_str = points_part.split("-")
                        start_point = int(start_str)
                        end_point = int(end_str)
                        
                        profile_key = f"{start_point:03d}-{end_point:03d}"
                        profiles[profile_key]['start'] = start_point
                        profiles[profile_key]['end'] = end_point
                        profiles[profile_key][orientation] = filename
                        
                    except ValueError as e:
                        issues.append(f"Invalid point format in {filename}: {e}")
                else:
                    issues.append(f"No point separator in {filename}")
            else:
                issues.append(f"Invalid prefix in {filename}")
        else:
            issues.append(f"Invalid filename format: {filename}")
    
    # Report issues
    if issues:
        print("🚨 ISSUES FOUND:")
        for issue in issues:
            print(f"   {issue}")
        print()
    
    # Analyze profiles
    print("📊 PROFILE ANALYSIS:")
    print("-" * 20)
    
    complete_pairs = 0
    incomplete_pairs = 0
    
    for profile_key in sorted(profiles.keys()):
        profile = profiles[profile_key]
        has_horizontal = 'horizontal' in profile
        has_vertical = 'vertical' in profile
        
        status = "✅ COMPLETE" if (has_horizontal and has_vertical) else "❌ INCOMPLETE"
        
        print(f"Profile {profile_key}: {status}")
        if has_horizontal:
            print(f"  • Horizontal: {profile['horizontal']}")
        else:
            print(f"  • Horizontal: MISSING")
        if has_vertical:
            print(f"  • Vertical: {profile['vertical']}")
        else:
            print(f"  • Vertical: MISSING")
        
        if has_horizontal and has_vertical:
            complete_pairs += 1
        else:
            incomplete_pairs += 1
        print()
    
    # Check chronological sequence
    print("🔢 CHRONOLOGICAL SEQUENCE CHECK:")
    print("-" * 30)
    
    # Collect all points
    all_points = set()
    point_ranges = []
    
    for profile_key in sorted(profiles.keys()):
        profile = profiles[profile_key]
        start = profile['start']
        end = profile['end']
        point_ranges.append((start, end, profile_key))
        
        for point in range(start, end + 1):
            all_points.add(point)
    
    # Check for overlaps and gaps
    overlaps = []
    covered_points = set()
    
    for start, end, key in sorted(point_ranges):
        current_range = set(range(start, end + 1))
        overlap = covered_points.intersection(current_range)
        if overlap:
            overlaps.append(f"Profile {key}: overlaps at points {sorted(overlap)}")
        covered_points.update(current_range)
    
    # Check for gaps
    if all_points:
        min_point = min(all_points)
        max_point = max(all_points)
        expected_range = set(range(min_point, max_point + 1))
        gaps = expected_range - all_points
    else:
        gaps = set()
    
    print(f"Point range: {min(all_points) if all_points else 'N/A'} to {max(all_points) if all_points else 'N/A'}")
    print(f"Total points covered: {len(all_points)}")
    
    if overlaps:
        print("⚠️ OVERLAPS:")
        for overlap in overlaps:
            print(f"   • {overlap}")
    else:
        print("✅ No overlaps found")
    
    if gaps:
        print("⚠️ GAPS:")
        print(f"   • Missing points: {sorted(gaps)}")
    else:
        print("✅ No gaps found")
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 SUMMARY:")
    success_rate = (complete_pairs / (complete_pairs + incomplete_pairs)) * 100 if (complete_pairs + incomplete_pairs) > 0 else 0
    
    print(f"Total profiles: {complete_pairs + incomplete_pairs}")
    print(f"Complete pairs: {complete_pairs}")
    print(f"Incomplete pairs: {incomplete_pairs}")
    print(f"Completeness: {success_rate:.1f}%")
    
    if success_rate == 100 and not overlaps and not gaps:
        status = "🟢 EXCELLENT"
        description = "All profiles are properly paired and chronologically ordered!"
    elif success_rate >= 80 and not overlaps and not gaps:
        status = "🟡 GOOD"
        description = "Profile structure is mostly correct."
    elif success_rate >= 50:
        status = "🟠 ACCEPTABLE"
        description = "Profiles are partially correct but need improvement."
    else:
        status = "🔴 PROBLEMATIC"
        description = "Significant issues found in profile structure."
    
    print(f"Overall Status: {status}")
    print(f"Assessment: {description}")
    
    return {
        'files': files,
        'profiles': profiles,
        'complete_pairs': complete_pairs,
        'incomplete_pairs': incomplete_pairs,
        'success_rate': success_rate,
        'overlaps': overlaps,
        'gaps': list(gaps) if gaps else [],
        'issues': issues
    }

if __name__ == "__main__":
    result = analyze_he4_profiles()
