"""
MCP Geometry Server - Vereinfachte Version
==========================================

Model Context Protocol Server für Geometrie mit Bildschirmüberwachung
"""

import asyncio
import json
from datetime import datetime
from typing import Any, Dict

import psutil
import win32gui
import win32process
from mcp.server import Server
from mcp.server.stdio import stdio_server


class SimpleGeometryMCPServer:
    """Vereinfachter MCP Server mit Monitoring"""

    def __init__(self):
        self.server = Server("geometry-monitor")
        self.screen_monitoring_active = False
        self.context_history = []
        self.setup_handlers()

    def get_active_window_info(self) -> Dict[str, Any]:
        """Erfasse Informationen über das aktive Fenster"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            window_title = win32gui.GetWindowText(hwnd)

            return {
                "timestamp": datetime.now().isoformat(),
                "window_title": window_title,
                "process_name": process.name(),
                "process_id": pid,
                "memory_usage_mb": round(process.memory_info().rss / 1024 / 1024, 2),
                "cpu_percent": process.cpu_percent(interval=0.1),
            }
        except Exception as e:
            return {"error": str(e), "timestamp": datetime.now().isoformat()}

    def analyze_context_professionally(self) -> Dict[str, Any]:
        """Professionelle Analyse des aktuellen Arbeitskontext"""
        window_info = self.get_active_window_info()

        analysis = {
            "timestamp": datetime.now().isoformat(),
            "active_window": window_info,
            "monitoring_state": {
                "active": self.screen_monitoring_active,
                "history_entries": len(self.context_history),
            },
            "recommendations": [],
        }

        # Professionelle Empfehlungen
        process_name = window_info.get("process_name", "").lower()
        if "python" in process_name or "code" in process_name:
            analysis["recommendations"].append("[INFO] Entwicklungsumgebung erkannt")

        memory_mb = window_info.get("memory_usage_mb", 0)
        if memory_mb > 500:
            analysis["recommendations"].append(f"[WARNING] Hoher Speicherverbrauch: {memory_mb} MB")

        if len(self.context_history) > 50:
            analysis["recommendations"].append("[INFO] Umfangreiche Monitoring-Historie vorhanden")

        return analysis

    def setup_handlers(self):
        """Registriere MCP Handler"""

        @self.server.list_resources()
        async def list_resources():
            return [
                {
                    "uri": "monitor://active",
                    "name": "Active Window Monitor",
                    "mimeType": "application/json",
                },
                {
                    "uri": "analysis://context",
                    "name": "Context Analysis",
                    "mimeType": "application/json",
                },
            ]

        @self.server.read_resource()
        async def read_resource(uri: str):
            if uri == "monitor://active":
                return json.dumps(self.get_active_window_info(), indent=2)
            elif uri == "analysis://context":
                return json.dumps(self.analyze_context_professionally(), indent=2)
            else:
                raise ValueError(f"Unknown resource: {uri}")

        @self.server.list_tools()
        async def list_tools():
            return [
                {
                    "name": "start_monitoring",
                    "description": "Starte Bildschirmüberwachung",
                    "inputSchema": {"type": "object", "properties": {}},
                },
                {
                    "name": "stop_monitoring",
                    "description": "Stoppe Bildschirmüberwachung",
                    "inputSchema": {"type": "object", "properties": {}},
                },
                {
                    "name": "get_window_info",
                    "description": "Hole aktuelle Fensterinformationen",
                    "inputSchema": {"type": "object", "properties": {}},
                },
                {
                    "name": "analyze_context",
                    "description": "Analysiere aktuellen Kontext professionell",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "detailed": {"type": "boolean", "description": "Detaillierte Analyse"}
                        },
                    },
                },
                {
                    "name": "expert_guidance",
                    "description": "Erhalte Expertenrat",
                    "inputSchema": {
                        "type": "object",
                        "properties": {"topic": {"type": "string", "description": "Thema"}},
                    },
                },
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict):
            if name == "start_monitoring":
                self.screen_monitoring_active = True
                return [{"type": "text", "text": "[INFO] Monitoring gestartet"}]

            elif name == "stop_monitoring":
                self.screen_monitoring_active = False
                return [{"type": "text", "text": "[INFO] Monitoring gestoppt"}]

            elif name == "get_window_info":
                info = self.get_active_window_info()
                return [{"type": "text", "text": json.dumps(info, indent=2)}]

            elif name == "analyze_context":
                detailed = arguments.get("detailed", False)
                analysis = self.analyze_context_professionally()

                if detailed:
                    analysis["detailed_metrics"] = {
                        "history_size": len(self.context_history),
                        "monitoring_status": (
                            "active" if self.screen_monitoring_active else "inactive"
                        ),
                    }

                self.context_history.append(analysis)
                return [{"type": "text", "text": json.dumps(analysis, indent=2)}]

            elif name == "expert_guidance":
                topic = arguments.get("topic", "general")
                context = self.analyze_context_professionally()

                guidance = {
                    "topic": topic,
                    "timestamp": datetime.now().isoformat(),
                    "recommendations": [],
                    "current_context": context,
                }

                # Themenspezifische Empfehlungen
                if topic == "performance":
                    memory_mb = context["active_window"].get("memory_usage_mb", 0)
                    if memory_mb > 300:
                        guidance["recommendations"].append(
                            f"[PERFORMANCE] Aktueller Speicherverbrauch: {memory_mb} MB - Monitoring empfohlen"
                        )
                    else:
                        guidance["recommendations"].append(
                            "[PERFORMANCE] Speicherverbrauch im normalen Bereich"
                        )

                elif topic == "workflow":
                    process = context["active_window"].get("process_name", "")
                    guidance["recommendations"].append(f"[WORKFLOW] Aktiver Prozess: {process}")
                    if "code" in process.lower() or "python" in process.lower():
                        guidance["recommendations"].append(
                            "[WORKFLOW] Entwicklungsumgebung erkannt - optimale Bedingungen"
                        )

                else:
                    guidance["recommendations"].append(
                        "[GENERAL] System läuft stabil. Monitoring-Historie verfügbar."
                    )

                return [{"type": "text", "text": json.dumps(guidance, indent=2)}]

            else:
                return [{"type": "text", "text": f"[ERROR] Unbekanntes Tool: {name}"}]

    async def run(self):
        """Starte den Server"""
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream, write_stream, self.server.create_initialization_options()
            )


async def main():
    print("[INFO] Starte MCP Geometry Server mit Monitoring...")
    server = SimpleGeometryMCPServer()
    await server.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[INFO] Server beendet")
    except Exception as e:
        print(f"[ERROR] Server-Fehler: {e}")
        import traceback

        traceback.print_exc()
