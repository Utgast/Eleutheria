# Data Directory

This directory contains data files used by the Eleutheria library.

## HE4 Profile Data

The `he4_profiles/` directory contains HE4 cable profile measurement data in Excel format.

### Files

The HE4 profiles are organized by profile line (PL) identifiers with horizontal and vertical measurements:

- `HE4-S3-82-PL-024-045_*.xlsx` - Profile line 024-045
- `HE4-S3-82-PL-026-027_*.xlsx` - Profile line 026-027
- `HE4-S3-82-PL-027-029_*.xlsx` - Profile line 027-029
- `HE4-S3-82-PL-029-031_*.xlsx` - Profile line 029-031
- `HE4-S3-82-PL-031-052_*.xlsx` - Profile line 031-052
- `HE4-S3-82-PL-045-026_*.xlsx` - Profile line 045-026
- `HE4-S3-82-PL-052-053_*.xlsx` - Profile line 052-053
- `HE4-S3-82-PL-053-063_*.xlsx` - Profile line 053-063
- `HE4-S3-82-PL-063-051_*.xlsx` - Profile line 063-051

Each profile line has two files:
- `*_horizontal.xlsx` - Horizontal profile measurements
- `*_vertical.xlsx` - Vertical profile measurements

### Usage

To load HE4 profile data in your code:

```python
from eleutheria import profile_analyzer

# Load a specific profile
analyzer = profile_analyzer.HE4ProfileAnalyzer("data/he4_profiles/HE4-S3-82-PL-024-045_horizontal.xlsx")
profiles = analyzer.extract_profiles()
```

## Adding Your Own Data

You can add your own data files to this directory. Make sure to:

1. Use descriptive filenames
2. Document your data format
3. Add appropriate `.gitignore` rules if the data is large or sensitive
