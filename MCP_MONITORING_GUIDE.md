# MCP Geometry Server - Professionelle Bildschirmüberwachung

## Übersicht

Der MCP Geometry Server wurde erfolgreich erweitert um professionelle Bildschirmüberwachung und Kontextanalyse.

## Neue Funktionen

### 1. Bildschirmüberwachung

- Erfasst aktive Fenster und Prozesse
- Monitort Speicher- und CPU-Nutzung
- Speichert Monitoring-Historie

### 2. Professionelle Kontextanalyse

- Analysiert aktuelle Arbeitsumgebung
- Gibt situationsbedingte Empfehlungen
- Erkennt Entwicklungsumgebungen

### 3. Expertenrat-System

- Themenspezifische Beratung (Performance, Workflow, etc.)
- Kontextbasierte Empfehlungen
- Automatische Warnungen bei Problemen

## Verwendung

### Server starten

```powershell
python mcp_geometry_server_simple.py
```

### Verfügbare Tools

#### 1. start_monitoring

Startet die Bildschirmüberwachung

```json
{
  "name": "start_monitoring"
}
```

#### 2. stop_monitoring

Stoppt die Bildschirmüberwachung

```json
{
  "name": "stop_monitoring"
}
```

#### 3. get_window_info

Liefert Informationen über das aktive Fenster

```json
{
  "name": "get_window_info"
}
```

**Rückgabe:**

```json
{
  "timestamp": "2025-11-04T...",
  "window_title": "Visual Studio Code",
  "process_name": "Code.exe",
  "process_id": 12345,
  "memory_usage_mb": 234.56,
  "cpu_percent": 2.3
}
```

#### 4. analyze_context

Professionelle Analyse des Arbeitskontext

```json
{
  "name": "analyze_context",
  "arguments": {
    "detailed": true
  }
}
```

**Rückgabe:**

```json
{
  "timestamp": "2025-11-04T...",
  "active_window": {...},
  "monitoring_state": {
    "active": true,
    "history_entries": 42
  },
  "recommendations": [
    "[INFO] Entwicklungsumgebung erkannt",
    "[WARNING] Hoher Speicherverbrauch: 523 MB"
  ],
  "detailed_metrics": {
    "history_size": 42,
    "monitoring_status": "active"
  }
}
```

#### 5. expert_guidance

Expertenrat zu spezifischen Themen

```json
{
  "name": "expert_guidance",
  "arguments": {
    "topic": "performance"
  }
}
```

**Verfügbare Topics:**

- `performance` - Performance-Analyse und Optimierungsempfehlungen
- `workflow` - Workflow-Analyse und Prozessempfehlungen
- `general` - Allgemeine Systemübersicht

**Rückgabe:**

```json
{
  "topic": "performance",
  "timestamp": "2025-11-04T...",
  "recommendations": [
    "[PERFORMANCE] Aktueller Speicherverbrauch: 234 MB - Monitoring empfohlen",
    "[PERFORMANCE] CPU-Auslastung im normalen Bereich"
  ],
  "current_context": {...}
}
```

## Ressourcen

### monitor://active

Zugriff auf aktuelle Fensterinformationen

### analysis://context

Zugriff auf professionelle Kontextanalyse

## Professionelle Empfehlungen

Der Server gibt automatisch Empfehlungen basierend auf:

1. **Prozess-Erkennung**
   - Entwicklungsumgebungen (Python, VS Code, etc.)
   - Ressourcen-intensive Anwendungen

2. **Ressourcen-Monitoring**
   - Speicherverbrauch > 500 MB → Warnung
   - CPU-Auslastung → Info

3. **Historie-Analyse**
   - Umfang der Monitoring-Daten
   - Langzeit-Trends

## Log-Level

- `[INFO]` - Informationen
- `[WARNING]` - Warnungen
- `[ERROR]` - Fehler
- `[PERFORMANCE]` - Performance-Hinweise
- `[WORKFLOW]` - Workflow-Empfehlungen
- `[GENERAL]` - Allgemeine Hinweise

## Technische Details

### Abhängigkeiten

- `mcp` - Model Context Protocol
- `psutil` - Prozessinformationen
- `pywin32` - Windows API-Zugriff

### Implementierung

- Asynchrone Architektur
- Stdio-basierte Kommunikation
- JSON-Datenformat

## Beispiel-Workflow

```python
# 1. Monitoring starten
await server.call_tool("start_monitoring", {})

# 2. Aktuelles Fenster prüfen
info = await server.call_tool("get_window_info", {})

# 3. Kontext analysieren
analysis = await server.call_tool("analyze_context", {"detailed": True})

# 4. Expertenrat einholen
guidance = await server.call_tool("expert_guidance", {"topic": "performance"})

# 5. Monitoring stoppen
await server.call_tool("stop_monitoring", {})
```

## Status

✅ Server läuft
✅ Alle Tools funktional
✅ Bildschirmüberwachung aktiv
✅ Professionelle Analyse implementiert
✅ Expertenrat-System aktiv

---

**Letzte Aktualisierung:** 2025-11-04
**Version:** 1.0.0
**Status:** Production Ready
