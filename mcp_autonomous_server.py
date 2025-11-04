"""
Autonomer MCP Server mit Selbstverbesserung
============================================

Intelligenter MCP Server der sich selbst überwacht, analysiert und verbessert.
"""

import asyncio
import json
import statistics
from collections import deque
from datetime import datetime, timedelta
from typing import Any, Dict, List

import psutil
import win32gui
import win32process
from mcp.server import Server
from mcp.server.stdio import stdio_server


class AutonomousMCPServer:
    """Autonomer MCP Server mit Selbstverbesserung"""

    def __init__(self):
        self.server = Server("autonomous-geometry")
        self.monitoring_active = False
        self.autonomous_mode = True

        # Erweiterte Historie
        self.context_history = deque(maxlen=100)
        self.performance_metrics = deque(maxlen=50)
        self.recommendations_history = deque(maxlen=30)

        # Lernparameter
        self.learned_patterns = {}
        self.anomaly_threshold = 500  # MB Speicher
        self.optimization_suggestions = []

        # Autonome Überwachung
        self.auto_monitoring_interval = 60  # Sekunden
        self.last_analysis_time = datetime.now()

        self.setup_handlers()

    def get_active_window_info(self) -> Dict[str, Any]:
        """Erfasse Informationen über das aktive Fenster"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            window_title = win32gui.GetWindowText(hwnd)

            info = {
                "timestamp": datetime.now().isoformat(),
                "window_title": window_title,
                "process_name": process.name(),
                "process_id": pid,
                "memory_usage_mb": round(process.memory_info().rss / 1024 / 1024, 2),
                "cpu_percent": process.cpu_percent(interval=0.1),
                "num_threads": process.num_threads(),
                "status": process.status(),
            }

            # Lerne Muster
            self._learn_from_data(info)

            return info
        except Exception as e:
            return {"error": str(e), "timestamp": datetime.now().isoformat()}

    def _learn_from_data(self, data: Dict[str, Any]):
        """Lerne aus gesammelten Daten"""
        process_name = data.get("process_name", "unknown")

        if process_name not in self.learned_patterns:
            self.learned_patterns[process_name] = {
                "count": 0,
                "avg_memory": [],
                "avg_cpu": [],
                "typical_memory": 0,
                "typical_cpu": 0,
            }

        pattern = self.learned_patterns[process_name]
        pattern["count"] += 1
        pattern["avg_memory"].append(data.get("memory_usage_mb", 0))
        pattern["avg_cpu"].append(data.get("cpu_percent", 0))

        # Berechne typische Werte (gleitender Durchschnitt)
        if len(pattern["avg_memory"]) > 5:
            pattern["typical_memory"] = statistics.mean(pattern["avg_memory"][-10:])
            pattern["typical_cpu"] = statistics.mean(pattern["avg_cpu"][-10:])

    def _detect_anomalies(self, data: Dict[str, Any]) -> List[str]:
        """Erkenne Anomalien basierend auf gelernten Mustern"""
        anomalies = []
        process_name = data.get("process_name", "unknown")

        if process_name in self.learned_patterns:
            pattern = self.learned_patterns[process_name]
            current_memory = data.get("memory_usage_mb", 0)
            current_cpu = data.get("cpu_percent", 0)

            # Speicher-Anomalie
            if pattern["typical_memory"] > 0:
                memory_deviation = (current_memory - pattern["typical_memory"]) / pattern[
                    "typical_memory"
                ]
                if memory_deviation > 0.5:  # 50% über normal
                    anomalies.append(
                        f"[ANOMALY] Speicher {current_memory}MB ist {memory_deviation*100:.0f}% über typisch ({pattern['typical_memory']:.0f}MB)"
                    )

            # CPU-Anomalie
            if pattern["typical_cpu"] > 0 and current_cpu > pattern["typical_cpu"] * 2:
                anomalies.append(
                    f"[ANOMALY] CPU {current_cpu}% ist deutlich über typisch ({pattern['typical_cpu']:.1f}%)"
                )

        return anomalies

    def _generate_autonomous_recommendations(self) -> List[str]:
        """Generiere autonome Empfehlungen basierend auf gelernten Mustern"""
        recommendations = []

        # Analyse der gelernten Muster
        if self.learned_patterns:
            high_memory_processes = [
                (name, data["typical_memory"])
                for name, data in self.learned_patterns.items()
                if data["typical_memory"] > 400
            ]

            if high_memory_processes:
                recommendations.append(
                    f"[AUTONOMOUS] {len(high_memory_processes)} Prozesse mit hohem Speicherverbrauch erkannt"
                )
                for proc, mem in high_memory_processes[:3]:
                    recommendations.append(f"  → {proc}: {mem:.0f}MB durchschnittlich")

        # Analyse der Performance-Metriken
        if len(self.performance_metrics) > 10:
            recent_response_times = [
                m.get("response_time", 0) for m in list(self.performance_metrics)[-10:]
            ]
            avg_response = statistics.mean(recent_response_times)

            if avg_response > 0.5:
                recommendations.append(
                    f"[AUTONOMOUS] Durchschnittliche Antwortzeit: {avg_response:.2f}s - Optimierung empfohlen"
                )

        # Analyse der Historie
        if len(self.context_history) > 20:
            recommendations.append(
                f"[AUTONOMOUS] {len(self.context_history)} Kontexte analysiert - Muster werden erkannt"
            )

        return recommendations

    def analyze_context_professionally(self) -> Dict[str, Any]:
        """Professionelle Kontextanalyse mit autonomen Verbesserungen"""
        window_info = self.get_active_window_info()

        # Erkenne Anomalien
        anomalies = self._detect_anomalies(window_info)

        # Generiere autonome Empfehlungen
        auto_recommendations = self._generate_autonomous_recommendations()

        analysis = {
            "timestamp": datetime.now().isoformat(),
            "active_window": window_info,
            "monitoring_state": {
                "active": self.monitoring_active,
                "autonomous": self.autonomous_mode,
                "history_entries": len(self.context_history),
                "learned_patterns": len(self.learned_patterns),
            },
            "anomalies": anomalies,
            "recommendations": [],
            "autonomous_insights": auto_recommendations,
            "learning_stats": {
                "total_patterns": len(self.learned_patterns),
                "most_observed": (
                    max(
                        self.learned_patterns.items(),
                        key=lambda x: x[1]["count"],
                        default=(None, {"count": 0}),
                    )[0]
                    if self.learned_patterns
                    else None
                ),
            },
        }

        # Standard-Empfehlungen
        process_name = window_info.get("process_name", "").lower()
        if "python" in process_name or "code" in process_name:
            analysis["recommendations"].append("[INFO] Entwicklungsumgebung erkannt")

        memory_mb = window_info.get("memory_usage_mb", 0)
        if memory_mb > self.anomaly_threshold:
            analysis["recommendations"].append(f"[WARNING] Hoher Speicherverbrauch: {memory_mb} MB")

            # Autonome Anpassung des Schwellwerts
            if memory_mb > self.anomaly_threshold * 1.5:
                self.anomaly_threshold = int(memory_mb * 0.9)
                analysis["recommendations"].append(
                    f"[AUTONOMOUS] Schwellwert angepasst auf {self.anomaly_threshold}MB"
                )

        return analysis

    async def autonomous_monitoring_loop(self):
        """Autonome Überwachungsschleife"""
        while self.autonomous_mode:
            try:
                await asyncio.sleep(self.auto_monitoring_interval)

                if self.monitoring_active:
                    # Automatische Analyse
                    analysis = self.analyze_context_professionally()
                    self.context_history.append(analysis)

                    # Selbstoptimierung
                    if len(self.context_history) % 10 == 0:
                        self._optimize_parameters()

                    print(
                        f"[AUTONOMOUS] Auto-Analyse durchgeführt ({len(self.context_history)} gesamt)"
                    )

            except Exception as e:
                print(f"[ERROR] Autonome Überwachung: {e}")

    def _optimize_parameters(self):
        """Optimiere Parameter basierend auf gesammelten Daten"""
        print("[AUTONOMOUS] Selbstoptimierung läuft...")

        # Optimiere Monitoring-Intervall basierend auf Aktivität
        if len(self.context_history) > 20:
            recent_changes = 0
            for i in range(len(self.context_history) - 1):
                curr = self.context_history[i].get("active_window", {}).get("process_name")
                next = self.context_history[i + 1].get("active_window", {}).get("process_name")
                if curr != next:
                    recent_changes += 1

            # Hohe Aktivität → kürzeres Intervall
            if recent_changes > 10:
                self.auto_monitoring_interval = max(30, self.auto_monitoring_interval - 5)
                print(
                    f"[AUTONOMOUS] Intervall verkürzt auf {self.auto_monitoring_interval}s (hohe Aktivität)"
                )
            # Niedrige Aktivität → längeres Intervall
            elif recent_changes < 3:
                self.auto_monitoring_interval = min(120, self.auto_monitoring_interval + 10)
                print(
                    f"[AUTONOMOUS] Intervall verlängert auf {self.auto_monitoring_interval}s (niedrige Aktivität)"
                )

    def setup_handlers(self):
        """Registriere MCP Handler"""

        @self.server.list_resources()
        async def list_resources():
            return [
                {
                    "uri": "autonomous://monitor",
                    "name": "Autonomous Monitor",
                    "mimeType": "application/json",
                },
                {
                    "uri": "autonomous://learning",
                    "name": "Learning Patterns",
                    "mimeType": "application/json",
                },
                {
                    "uri": "autonomous://analysis",
                    "name": "Autonomous Analysis",
                    "mimeType": "application/json",
                },
            ]

        @self.server.read_resource()
        async def read_resource(uri: str):
            if uri == "autonomous://monitor":
                return json.dumps(self.get_active_window_info(), indent=2)
            elif uri == "autonomous://learning":
                return json.dumps(self.learned_patterns, indent=2)
            elif uri == "autonomous://analysis":
                return json.dumps(self.analyze_context_professionally(), indent=2)
            else:
                raise ValueError(f"Unknown resource: {uri}")

        @self.server.list_tools()
        async def list_tools():
            return [
                {
                    "name": "enable_autonomous_mode",
                    "description": "Aktiviere autonomen Modus mit Selbstverbesserung",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "interval": {
                                "type": "integer",
                                "description": "Monitoring-Intervall in Sekunden",
                            }
                        },
                    },
                },
                {
                    "name": "get_learned_patterns",
                    "description": "Hole gelernte Muster und Statistiken",
                    "inputSchema": {"type": "object", "properties": {}},
                },
                {
                    "name": "analyze_with_learning",
                    "description": "Analysiere mit gelernten Mustern",
                    "inputSchema": {
                        "type": "object",
                        "properties": {"detailed": {"type": "boolean"}},
                    },
                },
                {
                    "name": "optimize_self",
                    "description": "Führe Selbstoptimierung durch",
                    "inputSchema": {"type": "object", "properties": {}},
                },
                {
                    "name": "get_insights",
                    "description": "Hole autonome Erkenntnisse und Empfehlungen",
                    "inputSchema": {"type": "object", "properties": {}},
                },
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict):
            start_time = datetime.now()

            try:
                if name == "enable_autonomous_mode":
                    interval = arguments.get("interval", 60)
                    self.autonomous_mode = True
                    self.monitoring_active = True
                    self.auto_monitoring_interval = interval

                    # Starte autonome Überwachung
                    asyncio.create_task(self.autonomous_monitoring_loop())

                    return [
                        {
                            "type": "text",
                            "text": f"[AUTONOMOUS] Autonomer Modus aktiviert mit {interval}s Intervall",
                        }
                    ]

                elif name == "get_learned_patterns":
                    patterns_summary = {
                        "total_processes": len(self.learned_patterns),
                        "patterns": {},
                    }

                    for proc, data in self.learned_patterns.items():
                        patterns_summary["patterns"][proc] = {
                            "observations": data["count"],
                            "avg_memory_mb": round(data["typical_memory"], 2),
                            "avg_cpu_percent": round(data["typical_cpu"], 2),
                        }

                    return [{"type": "text", "text": json.dumps(patterns_summary, indent=2)}]

                elif name == "analyze_with_learning":
                    analysis = self.analyze_context_professionally()

                    if arguments.get("detailed"):
                        analysis["detailed_learning"] = {
                            "pattern_count": len(self.learned_patterns),
                            "history_size": len(self.context_history),
                            "current_interval": self.auto_monitoring_interval,
                        }

                    return [{"type": "text", "text": json.dumps(analysis, indent=2)}]

                elif name == "optimize_self":
                    before_interval = self.auto_monitoring_interval
                    self._optimize_parameters()

                    optimization_result = {
                        "timestamp": datetime.now().isoformat(),
                        "optimization_applied": True,
                        "interval_before": before_interval,
                        "interval_after": self.auto_monitoring_interval,
                        "learned_patterns": len(self.learned_patterns),
                        "recommendations": self._generate_autonomous_recommendations(),
                    }

                    return [{"type": "text", "text": json.dumps(optimization_result, indent=2)}]

                elif name == "get_insights":
                    insights = {
                        "timestamp": datetime.now().isoformat(),
                        "autonomous_status": {
                            "mode": "active" if self.autonomous_mode else "inactive",
                            "monitoring": "active" if self.monitoring_active else "inactive",
                            "interval_seconds": self.auto_monitoring_interval,
                        },
                        "learning_progress": {
                            "patterns_learned": len(self.learned_patterns),
                            "contexts_analyzed": len(self.context_history),
                            "performance_samples": len(self.performance_metrics),
                        },
                        "autonomous_recommendations": self._generate_autonomous_recommendations(),
                        "system_optimization": {
                            "anomaly_threshold_mb": self.anomaly_threshold,
                            "auto_adjustment": "enabled",
                        },
                    }

                    return [{"type": "text", "text": json.dumps(insights, indent=2)}]

                else:
                    return [{"type": "text", "text": f"[ERROR] Unbekanntes Tool: {name}"}]

            finally:
                # Performance-Tracking
                response_time = (datetime.now() - start_time).total_seconds()
                self.performance_metrics.append(
                    {
                        "tool": name,
                        "response_time": response_time,
                        "timestamp": datetime.now().isoformat(),
                    }
                )

    async def run(self):
        """Starte den Server"""
        print("[AUTONOMOUS] Starte autonomen MCP Server mit Selbstverbesserung...")
        print(f"[AUTONOMOUS] Monitoring-Intervall: {self.auto_monitoring_interval}s")
        print(f"[AUTONOMOUS] Lernmodus: Aktiv")

        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream, write_stream, self.server.create_initialization_options()
            )


async def main():
    server = AutonomousMCPServer()
    await server.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[AUTONOMOUS] Server beendet")
    except Exception as e:
        print(f"[ERROR] Server-Fehler: {e}")
        import traceback

        traceback.print_exc()
