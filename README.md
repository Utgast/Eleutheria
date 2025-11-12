# Eleutheria 🔷

[![CI/CD Pipeline](https://github.com/Utgast/Eleutheria/actions/workflows/ci.yml/badge.svg)](https://github.com/Utgast/Eleutheria/actions)
[![codecov](https://codecov.io/gh/Utgast/Eleutheria/branch/main/graph/badge.svg)](https://codecov.io/gh/Utgast/Eleutheria)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

Eine umfassende Python-Bibliothek für geometrische Berechnungen, Vektoroperationen und 3D-Visualisierungen mit MCP (Model Context Protocol) Integration.

> **📖 Neu hier?** Siehe [GETTING_STARTED.md](GETTING_STARTED.md) für eine ausführliche Einführung!

## 🚀 Features

- **Geometrische Operationen**: Umfassende 2D/3D Vektorberechnungen
- **Visualisierung**: Interaktive 3D-Plots mit Plotly und Matplotlib
- **MCP Integration**: Model Context Protocol Server für KI-gestützte Geometrie-Operationen
- **Excel/CSV Import**: Automatisches Laden von HE4-Profildaten
- **Kabel-Rekonstruktion**: Spezialisierte Tools für Kabelgeometrie-Analyse
- **Vollständige Automatisierung**: CI/CD, Testing, Code Quality, Security Checks

## 📋 Voraussetzungen

- Python 3.9 oder höher
- pip (Python Package Installer)
- Git

## 🔧 Installation

### Produktivumgebung

```bash
# Repository klonen
git clone https://github.com/Utgast/Eleutheria.git
cd Eleutheria

# Virtuelle Umgebung erstellen
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Abhängigkeiten installieren
pip install -e .
```

### Entwicklungsumgebung

```bash
# Entwicklungs-Abhängigkeiten installieren
pip install -e ".[dev,test,docs]"

# Pre-commit hooks installieren
pre-commit install
```

## 🎯 Schnellstart

### Grundlegende Vektoroperationen

```python
import numpy as np
from eleutheria import vector_operations

# 3D Vektor erstellen
v1 = np.array([1.0, 2.0, 3.0])
v2 = np.array([4.0, 5.0, 6.0])

# Operationen
dot_product = np.dot(v1, v2)
cross_product = np.cross(v1, v2)
magnitude = np.linalg.norm(v1)
```

### MCP Server starten

```bash
# MCP Geometry Server starten
python mcp_geometry_server.py

# In einem anderen Terminal: Client starten
python mcp_geometry_client.py
```

### HE4 Profile analysieren

```python
from eleutheria import profile_analyzer

# HE4 Excel-Datei analysieren
analyzer = profile_analyzer.HE4ProfileAnalyzer(
    "data/he4_profiles/HE4-S3-82-PL-024-045_horizontal.xlsx"
)
profiles = analyzer.extract_profiles()
analyzer.visualize()
```

## 🛠️ Entwicklungs-Workflows

### Make-Befehle (empfohlen)

```bash
# Hilfe anzeigen
make help

# Entwicklungsumgebung einrichten
make dev-setup

# Code formatieren
make format

# Alle Tests ausführen
make test-cov

# Code-Qualität prüfen
make quality

# Schnelle Validierung vor Commit
make quick-check

# Vollständige Validierung vor Push
make full-check

# Alle Checks (wie CI)
make all
```

### Manuelle Befehle

```bash
# Tests ausführen
pytest

# Tests mit Coverage
pytest --cov --cov-report=html

# Code formatieren
black .
isort .

# Linting
flake8 .
pylint eleutheria/

# Type Checking
mypy .

# Security Checks
bandit -r . -c pyproject.toml
safety check

# Pre-commit auf allen Dateien
pre-commit run --all-files
```

## 📊 Qualitätssicherung

Das Projekt verwendet mehrere Tools für maximale Code-Qualität:

### Code-Formatierung
- **Black**: Automatische Code-Formatierung
- **isort**: Import-Sortierung

### Code-Analyse
- **Flake8**: Linting und Style-Checking
- **Pylint**: Erweiterte Code-Analyse
- **MyPy**: Statische Typ-Prüfung

### Sicherheit
- **Bandit**: Security Linting
- **Safety**: Dependency Vulnerability Scanning

### Testing
- **pytest**: Test Framework
- **pytest-cov**: Coverage Reporting (Ziel: >80%)
- **pytest-asyncio**: Async Testing Support

### Automatisierung
- **Pre-commit**: Git Hooks für automatische Checks
- **GitHub Actions**: CI/CD Pipeline
- **Dependabot**: Automatische Dependency Updates

## 🏗️ Projektstruktur

```
Eleutheria/
├── .github/
│   ├── workflows/
│   │   └── ci.yml              # CI/CD Pipeline
│   └── dependabot.yml          # Dependency Updates
├── eleutheria/                 # Haupt-Package (Bibliothek)
│   └── __init__.py
├── tests/                      # Test Suite
│   ├── __init__.py
│   ├── conftest.py            # Pytest Fixtures
│   └── test_vectors.py        # Vector Tests
├── data/                       # Datendateien
│   ├── he4_profiles/          # HE4 Profil-Daten (Excel)
│   └── README.md              # Daten-Dokumentation
├── docs/                       # Dokumentation
├── .pre-commit-config.yaml    # Pre-commit Hooks
├── pyproject.toml             # Project Config
├── Makefile                   # Automation Tasks
├── requirements.txt           # Dependencies
├── README.md                  # Hauptdokumentation (diese Datei)
└── GETTING_STARTED.md         # Schnellstart-Anleitung
```

## 🔐 Sicherheit

- Alle Commits werden automatisch auf Security-Issues geprüft
- Dependency-Scanning mit Safety und Dependabot
- Keine Secrets im Code (siehe `.gitignore`)
- Bandit-Scans bei jedem Push

## 📈 CI/CD Pipeline

Die GitHub Actions Pipeline führt automatisch aus:

1. **Code Quality Checks** (Black, isort, Flake8, MyPy)
2. **Security Scans** (Bandit, Safety)
3. **Tests** auf Ubuntu, Windows, MacOS mit Python 3.9-3.12
4. **Coverage Reports** mit Codecov-Integration
5. **Integration Tests** für komplexe Szenarien
6. **Build & Distribution** Checks
7. **Documentation** Deployment

## 🤝 Beitragen

1. Fork das Repository
2. Erstelle einen Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Entwickle und teste deine Änderungen (`make quick-check`)
4. Commit deine Änderungen (`git commit -m 'Add AmazingFeature'`)
5. Push zum Branch (`git push origin feature/AmazingFeature`)
6. Öffne einen Pull Request

**Wichtig**: Alle PRs müssen:
- Tests mit >80% Coverage haben
- Alle Quality Checks bestehen
- Mit `make full-check` lokal validiert sein

## 📝 Lizenz

Dieses Projekt ist unter der MIT-Lizenz lizenziert - siehe die [LICENSE](LICENSE) Datei für Details.

## 🙏 Danksagungen

- NumPy, Matplotlib, Plotly für wissenschaftliche Berechnungen
- MCP (Model Context Protocol) für KI-Integration
- Alle Contributors und Maintainer

## 📞 Kontakt

- **GitHub**: [@Utgast](https://github.com/Utgast)
- **Repository**: [Eleutheria](https://github.com/Utgast/Eleutheria)

---

**Made with ❤️ and Python**
