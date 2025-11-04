import glob
import os

print("=== HE4 Profile Analysis ===")
files = glob.glob("HE4-S3-82-PL-*.xlsx")
print(f"Found {len(files)} files:")

profiles = {}
for f in sorted(files):
    print(f"  {f}")
    # Parse filename
    base = f.replace('.xlsx', '')
    if '_' in base:
        parts = base.split('_')
        if len(parts) == 2:
            profile_part = parts[0]
            orientation = parts[1]
            
            # Extract points
            if 'HE4-S3-82-PL-' in profile_part:
                points = profile_part.replace('HE4-S3-82-PL-', '')
                if '-' in points:
                    start, end = points.split('-')
                    key = f"{start}-{end}"
                    
                    if key not in profiles:
                        profiles[key] = {}
                    profiles[key][orientation] = f

print(f"\nFound {len(profiles)} profile pairs:")
complete = 0
for key in sorted(profiles.keys()):
    h = 'horizontal' in profiles[key]
    v = 'vertical' in profiles[key]
    status = "COMPLETE" if h and v else "INCOMPLETE"
    print(f"  {key}: {status} (H:{h}, V:{v})")
    if h and v:
        complete += 1

success_rate = (complete / len(profiles)) * 100 if profiles else 0
print(f"\nSummary: {complete}/{len(profiles)} complete ({success_rate:.1f}%)")
