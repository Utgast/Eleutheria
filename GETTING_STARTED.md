# Getting Started with Eleutheria

Welcome to Eleutheria! This guide will help you get started quickly.

## Was ist Eleutheria?

Eleutheria ist eine umfassende Python-Bibliothek für:
- **Geometrische Berechnungen** - 2D/3D Vektoroperationen
- **Visualisierung** - Interaktive 3D-Plots
- **HE4 Kabel-Analyse** - Spezialisierte Tools für Kabelgeometrie
- **MCP Integration** - Model Context Protocol für KI-gestützte Operationen

## Schnelle Installation

### 1. Voraussetzungen

- Python 3.9 oder höher
- pip (Python Package Installer)
- Git

### 2. Repository klonen

```bash
git clone https://github.com/Utgast/Eleutheria.git
cd Eleutheria
```

### 3. Virtuelle Umgebung erstellen

**Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**Linux/Mac:**
```bash
python -m venv .venv
source .venv/bin/activate
```

### 4. Abhängigkeiten installieren

**Produktivumgebung:**
```bash
pip install -e .
```

**Entwicklungsumgebung:**
```bash
pip install -e ".[dev,test,docs]"
pre-commit install
```

## Erste Schritte

### Grundlegende Vektoroperationen

```python
import numpy as np
from eleutheria import vector_operations

# 3D Vektoren erstellen
v1 = np.array([1.0, 2.0, 3.0])
v2 = np.array([4.0, 5.0, 6.0])

# Operationen durchführen
dot_product = np.dot(v1, v2)
cross_product = np.cross(v1, v2)
magnitude = np.linalg.norm(v1)

print(f"Skalarprodukt: {dot_product}")
print(f"Kreuzprodukt: {cross_product}")
print(f"Betrag: {magnitude}")
```

### HE4 Profile analysieren

```python
from eleutheria import profile_analyzer

# HE4 Excel-Datei laden und analysieren
analyzer = profile_analyzer.HE4ProfileAnalyzer(
    "data/he4_profiles/HE4-S3-82-PL-024-045_horizontal.xlsx"
)

# Profile extrahieren
profiles = analyzer.extract_profiles()

# Visualisierung erstellen
analyzer.visualize()
```

## Projektstruktur

```
Eleutheria/
├── eleutheria/          # Haupt-Package (Bibliothek)
│   └── __init__.py
├── tests/               # Test Suite
│   ├── conftest.py
│   └── test_vectors.py
├── data/                # Datendateien
│   └── he4_profiles/    # HE4 Profil-Daten
├── docs/                # Dokumentation
├── README.md            # Hauptdokumentation
├── GETTING_STARTED.md   # Diese Datei
├── DEVELOPMENT.md       # Entwickler-Guide
├── pyproject.toml       # Projektkonfiguration
└── requirements.txt     # Abhängigkeiten
```

## Entwicklungs-Workflow

### Make-Befehle

```bash
# Hilfe anzeigen
make help

# Entwicklungsumgebung einrichten
make dev-setup

# Code formatieren
make format

# Tests ausführen
make test

# Code-Qualität prüfen
make quality

# Schnelle Validierung
make quick-check

# Vollständige Checks (wie CI)
make all
```

### Tests ausführen

```bash
# Alle Tests
pytest

# Mit Coverage
pytest --cov

# Nur bestimmte Tests
pytest tests/test_vectors.py
```

## Häufige Fragen

### Wo finde ich die HE4 Datendateien?

Die HE4 Profile befinden sich im Verzeichnis `data/he4_profiles/`. 

### Wie installiere ich zusätzliche Abhängigkeiten?

Für die Entwicklung:
```bash
pip install -e ".[dev,test,docs]"
```

### Wie führe ich Code-Quality-Checks aus?

```bash
make quality
```

Dies führt automatisch Black, isort, Flake8, MyPy und andere Checks aus.

## Nächste Schritte

1. **Dokumentation lesen:** Siehe [README.md](README.md) für Details
2. **Beispiele anschauen:** Im `tests/` Verzeichnis finden Sie Beispiele
3. **Entwicklung:** Siehe [DEVELOPMENT.md](DEVELOPMENT.md) für Entwickler-Infos
4. **Beitragen:** Pull Requests sind willkommen!

## Support

- **GitHub Issues:** [https://github.com/Utgast/Eleutheria/issues](https://github.com/Utgast/Eleutheria/issues)
- **Repository:** [https://github.com/Utgast/Eleutheria](https://github.com/Utgast/Eleutheria)

---

**Viel Erfolg mit Eleutheria! 🔷**
