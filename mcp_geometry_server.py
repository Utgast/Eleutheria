"""
MCP Geometry Server
===================

Ein Model Context Protocol Server für Geometrie- und Vektoroperationen.
Ermöglicht strukturierte Kommunikation und Datenaustausch für geometrische Berechnungen.
Mit Bildschirmüberwachung und professioneller Kontextanalyse.
"""

import asyncio
import base64
import json
from datetime import datetime
from io import BytesIO
from typing import Any, Dict, List, Optional, Union

import matplotlib.pyplot as plt
import numpy as np
import plotly.graph_objects as go
import psutil
import win32gui
import win32process
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import INTERNAL_ERROR, INVALID_PARAMS, TextContent, Tool

from vector_visualization import Vector2D, Vector3D


class GeometryMCPServer:
    """MCP Server für Geometrie- und Vektoroperationen"""

    def __init__(self):
        self.server = Server("geometry-server")
        self.vectors_2d: List[Vector2D] = []
        self.vectors_3d: List[Vector3D] = []
        self.screen_monitoring_active = False
        self.context_history = []
        self.register_handlers()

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
                "memory_usage_mb": process.memory_info().rss / 1024 / 1024,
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
            "geometry_state": {
                "vectors_2d_count": len(self.vectors_2d),
                "vectors_3d_count": len(self.vectors_3d),
                "total_computations": len(self.context_history),
            },
            "recommendations": [],
        }

        # Professionelle Empfehlungen
        if "python" in window_info.get("process_name", "").lower():
            analysis["recommendations"].append("Python-Entwicklungsumgebung erkannt")

        if window_info.get("memory_usage_mb", 0) > 500:
            analysis["recommendations"].append("WARNUNG: Hoher Speicherverbrauch")

        if len(self.vectors_3d) > 100:
            analysis["recommendations"].append(
                "HINWEIS: Große Datenmenge, Performance-Optimierung empfohlen"
            )

        return analysis

    def register_handlers(self):
        """Registriere alle MCP Handler"""

        @self.server.list_resources()
        async def handle_list_resources():
            """Liste alle verfügbaren Geometrie-Ressourcen"""
            return [
                {
                    "uri": "geometry://vectors/2d",
                    "name": "2D Vectors",
                    "description": "Collection of 2D vectors",
                    "mimeType": "application/json",
                },
                {
                    "uri": "geometry://vectors/3d",
                    "name": "3D Vectors",
                    "description": "Collection of 3D vectors",
                    "mimeType": "application/json",
                },
                {
                    "uri": "geometry://visualizations/current",
                    "name": "Current Visualizations",
                    "description": "Current geometric visualizations",
                    "mimeType": "application/json",
                },
                {
                    "uri": "screen://monitor/active",
                    "name": "Active Screen Monitor",
                    "description": "Current active window and screen state",
                    "mimeType": "application/json",
                },
                {
                    "uri": "analysis://professional/context",
                    "name": "Professional Context Analysis",
                    "description": "Professional analysis of current work context",
                    "mimeType": "application/json",
                },
            ] @ self.server.read_resource()

        async def handle_read_resource(uri: str) -> str:
            """Lese Geometrie-Ressourcen"""
            if uri == "geometry://vectors/2d":
                return json.dumps(
                    [
                        {
                            "x": v.x,
                            "y": v.y,
                            "magnitude": v.magnitude(),
                            "normalized": {"x": v.normalize().x, "y": v.normalize().y},
                        }
                        for v in self.vectors_2d
                    ]
                )

            elif uri == "geometry://vectors/3d":
                return json.dumps(
                    [
                        {
                            "x": v.x,
                            "y": v.y,
                            "z": v.z,
                            "magnitude": v.magnitude(),
                            "normalized": {
                                "x": v.normalize().x,
                                "y": v.normalize().y,
                                "z": v.normalize().z,
                            },
                        }
                        for v in self.vectors_3d
                    ]
                )

            elif uri == "geometry://visualizations/current":
                return json.dumps(
                    {
                        "total_2d_vectors": len(self.vectors_2d),
                        "total_3d_vectors": len(self.vectors_3d),
                        "available_operations": [
                            "add_vector",
                            "remove_vector",
                            "visualize",
                            "calculate_operations",
                            "export_plot",
                        ],
                    }
                )

            elif uri == "screen://monitor/active":
                window_info = self.get_active_window_info()
                return json.dumps(window_info)

            elif uri == "analysis://professional/context":
                analysis = self.analyze_context_professionally()
                return json.dumps(analysis)

            raise ValueError(f"Unknown resource URI: {uri}")

        @self.server.list_tools()
        async def handle_list_tools() -> List[Tool]:
            """Liste alle verfügbaren Geometrie-Tools"""
            return [
                Tool(
                    name="add_2d_vector",
                    description="Füge einen 2D Vektor hinzu",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "x": {"type": "number", "description": "X-Koordinate"},
                            "y": {"type": "number", "description": "Y-Koordinate"},
                        },
                        "required": ["x", "y"],
                    },
                ),
                Tool(
                    name="add_3d_vector",
                    description="Füge einen 3D Vektor hinzu",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "x": {"type": "number", "description": "X-Koordinate"},
                            "y": {"type": "number", "description": "Y-Koordinate"},
                            "z": {"type": "number", "description": "Z-Koordinate"},
                        },
                        "required": ["x", "y", "z"],
                    },
                ),
                Tool(
                    name="vector_operations",
                    description="Führe Vektoroperationen durch",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "operation": {
                                "type": "string",
                                "enum": [
                                    "add",
                                    "subtract",
                                    "dot_product",
                                    "cross_product",
                                    "magnitude",
                                ],
                                "description": "Art der Operation",
                            },
                            "vector1_index": {
                                "type": "integer",
                                "description": "Index des ersten Vektors",
                            },
                            "vector2_index": {
                                "type": "integer",
                                "description": "Index des zweiten Vektors (optional)",
                            },
                            "dimension": {
                                "type": "string",
                                "enum": ["2d", "3d"],
                                "description": "Dimension der Vektoren",
                            },
                        },
                        "required": ["operation", "vector1_index", "dimension"],
                    },
                ),
                Tool(
                    name="create_visualization",
                    description="Erstelle eine Visualisierung der Vektoren",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "type": {
                                "type": "string",
                                "enum": ["matplotlib", "plotly", "combined"],
                                "description": "Art der Visualisierung",
                            },
                            "dimension": {
                                "type": "string",
                                "enum": ["2d", "3d"],
                                "description": "Dimension",
                            },
                            "export_format": {
                                "type": "string",
                                "enum": ["png", "html", "json"],
                                "description": "Export-Format",
                            },
                        },
                        "required": ["type", "dimension"],
                    },
                ),
                Tool(
                    name="geometric_analysis",
                    description="Analysiere geometrische Eigenschaften",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "analysis_type": {
                                "type": "string",
                                "enum": ["angles", "distances", "areas", "volumes", "convex_hull"],
                                "description": "Art der Analyse",
                            },
                            "dimension": {
                                "type": "string",
                                "enum": ["2d", "3d"],
                                "description": "Dimension",
                            },
                        },
                        "required": ["analysis_type", "dimension"],
                    },
                ),
                Tool(
                    name="monitor_screen",
                    description="Überwache Bildschirmaktivitäten und aktive Fenster",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "action": {
                                "type": "string",
                                "enum": ["start", "stop", "status", "get_current"],
                                "description": "Monitoring-Aktion",
                            }
                        },
                        "required": ["action"],
                    },
                ),
                Tool(
                    name="capture_context",
                    description="Erfasse aktuellen Arbeitskontext professionell",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "include_history": {
                                "type": "boolean",
                                "description": "Historie einbeziehen",
                            }
                        },
                        "required": [],
                    },
                ),
                Tool(
                    name="analyze_ui_state",
                    description="Analysiere UI-Status und gebe professionelle Empfehlungen",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "detailed": {"type": "boolean", "description": "Detaillierte Analyse"}
                        },
                        "required": [],
                    },
                ),
                Tool(
                    name="provide_expert_guidance",
                    description="Gebe Expertenrat basierend auf aktuellem Kontext",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "topic": {"type": "string", "description": "Themenbereich für Beratung"}
                        },
                        "required": [],
                    },
                ),
            ]

        @self.server.call_tool()
        async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Behandle Tool-Aufrufe"""

            if name == "add_2d_vector":
                x, y = arguments["x"], arguments["y"]
                vector = Vector2D(x, y)
                self.vectors_2d.append(vector)
                return [
                    TextContent(
                        type="text",
                        text=f"2D Vektor hinzugefügt: {vector} (Magnitude: {vector.magnitude():.2f})",
                    )
                ]

            elif name == "add_3d_vector":
                x, y, z = arguments["x"], arguments["y"], arguments["z"]
                vector = Vector3D(x, y, z)
                self.vectors_3d.append(vector)
                return [
                    TextContent(
                        type="text",
                        text=f"3D Vektor hinzugefügt: {vector} (Magnitude: {vector.magnitude():.2f})",
                    )
                ]

            elif name == "vector_operations":
                return await self._handle_vector_operations(arguments)

            elif name == "create_visualization":
                return await self._handle_visualization(arguments)

            elif name == "geometric_analysis":
                return await self._handle_geometric_analysis(arguments)

            elif name == "monitor_screen":
                action = arguments.get("action", "get_current")
                if action == "start":
                    self.screen_monitoring_active = True
                    return [TextContent(type="text", text="[INFO] Bildschirmüberwachung gestartet")]
                elif action == "stop":
                    self.screen_monitoring_active = False
                    return [TextContent(type="text", text="[INFO] Bildschirmüberwachung gestoppt")]
                elif action == "status":
                    status = "aktiv" if self.screen_monitoring_active else "inaktiv"
                    return [TextContent(type="text", text=f"[INFO] Monitoring-Status: {status}")]
                else:  # get_current
                    window_info = self.get_active_window_info()
                    return [TextContent(type="text", text=json.dumps(window_info, indent=2))]

            elif name == "capture_context":
                include_history = arguments.get("include_history", False)
                context = {
                    "timestamp": datetime.now().isoformat(),
                    "active_window": self.get_active_window_info(),
                    "geometry_state": {
                        "vectors_2d": len(self.vectors_2d),
                        "vectors_3d": len(self.vectors_3d),
                    },
                }
                if include_history:
                    context["history"] = self.context_history[-10:]  # Last 10 entries
                self.context_history.append(context)
                return [TextContent(type="text", text=json.dumps(context, indent=2))]

            elif name == "analyze_ui_state":
                detailed = arguments.get("detailed", False)
                analysis = self.analyze_context_professionally()
                if detailed:
                    analysis["detailed_metrics"] = {
                        "history_size": len(self.context_history),
                        "monitoring_active": self.screen_monitoring_active,
                    }
                return [TextContent(type="text", text=json.dumps(analysis, indent=2))]

            elif name == "provide_expert_guidance":
                topic = arguments.get("topic", "general")
                guidance = {
                    "topic": topic,
                    "timestamp": datetime.now().isoformat(),
                    "recommendations": [],
                    "context": self.analyze_context_professionally(),
                }

                # Themenspezifische Empfehlungen
                if topic == "performance":
                    if len(self.vectors_3d) > 50:
                        guidance["recommendations"].append(
                            "[PERFORMANCE] Bei über 50 3D-Vektoren: Verwenden Sie Numpy-Arrays für Batch-Operationen"
                        )
                elif topic == "visualization":
                    guidance["recommendations"].append(
                        "[VISUALIZATION] Für professionelle Darstellung: Plotly für interaktive, Matplotlib für statische Plots"
                    )
                else:
                    guidance["recommendations"].append(
                        "[GENERAL] System läuft stabil. Prüfen Sie regelmäßig Speicherverbrauch bei großen Datenmengen."
                    )

                return [TextContent(type="text", text=json.dumps(guidance, indent=2))]

            raise ValueError(f"Unknown tool: {name}")

    async def _handle_vector_operations(self, args: Dict[str, Any]) -> List[TextContent]:
        """Behandle Vektoroperationen"""
        operation = args["operation"]
        dimension = args["dimension"]
        index1 = args["vector1_index"]
        index2 = args.get("vector2_index")

        vectors = self.vectors_2d if dimension == "2d" else self.vectors_3d

        if index1 >= len(vectors):
            return [TextContent(type="text", text=f"Vector index {index1} out of range")]

        v1 = vectors[index1]
        result_text = f"Operation: {operation}\nVector 1: {v1}\n"

        if operation == "magnitude":
            result = v1.magnitude()
            result_text += f"Magnitude: {result:.4f}"

        elif operation in ["add", "subtract", "dot_product", "cross_product"]:
            if index2 is None or index2 >= len(vectors):
                return [
                    TextContent(type="text", text="Second vector index required and must be valid")
                ]

            v2 = vectors[index2]
            result_text += f"Vector 2: {v2}\n"

            if operation == "add":
                if dimension == "2d":
                    result = Vector2D(v1.x + v2.x, v1.y + v2.y)
                else:
                    result = Vector3D(v1.x + v2.x, v1.y + v2.y, v1.z + v2.z)
                result_text += f"Sum: {result}"

            elif operation == "subtract":
                if dimension == "2d":
                    result = Vector2D(v1.x - v2.x, v1.y - v2.y)
                else:
                    result = Vector3D(v1.x - v2.x, v1.y - v2.y, v1.z - v2.z)
                result_text += f"Difference: {result}"

            elif operation == "dot_product":
                if dimension == "2d":
                    result = v1.x * v2.x + v1.y * v2.y
                else:
                    result = v1.x * v2.x + v1.y * v2.y + v1.z * v2.z
                result_text += f"Dot Product: {result:.4f}"

            elif operation == "cross_product" and dimension == "3d":
                result = Vector3D(
                    v1.y * v2.z - v1.z * v2.y, v1.z * v2.x - v1.x * v2.z, v1.x * v2.y - v1.y * v2.x
                )
                result_text += f"Cross Product: {result}"

        return [TextContent(type="text", text=result_text)]

    async def _handle_visualization(self, args: Dict[str, Any]) -> List[TextContent]:
        """Behandle Visualisierungsanfragen"""
        viz_type = args["type"]
        dimension = args["dimension"]
        export_format = args.get("export_format", "png")

        vectors = self.vectors_2d if dimension == "2d" else self.vectors_3d

        if not vectors:
            return [
                TextContent(
                    type="text", text=f"Keine {dimension} Vektoren zum Visualisieren vorhanden"
                )
            ]

        if viz_type == "matplotlib":
            plot_data = await self._create_matplotlib_plot(vectors, dimension, export_format)
        elif viz_type == "plotly":
            plot_data = await self._create_plotly_plot(vectors, dimension, export_format)
        else:
            plot_data = "Combined visualization not yet implemented"

        return [
            TextContent(
                type="text",
                text=f"Visualisierung erstellt für {len(vectors)} {dimension} Vektoren\n{plot_data}",
            )
        ]

    async def _create_matplotlib_plot(self, vectors, dimension: str, export_format: str) -> str:
        """Erstelle matplotlib Plot"""
        if dimension == "2d":
            fig, ax = plt.subplots(figsize=(10, 8))
            colors = plt.cm.tab10(np.linspace(0, 1, len(vectors)))

            for i, vector in enumerate(vectors):
                ax.quiver(
                    0,
                    0,
                    vector.x,
                    vector.y,
                    angles="xy",
                    scale_units="xy",
                    scale=1,
                    color=colors[i],
                    width=0.003,
                )
                ax.plot(vector.x, vector.y, "o", color=colors[i], markersize=8)

            ax.set_aspect("equal")
            ax.grid(True, alpha=0.3)
            ax.set_title(f"{len(vectors)} 2D Vectors")

        else:  # 3d
            fig = plt.figure(figsize=(12, 10))
            ax = fig.add_subplot(111, projection="3d")
            colors = plt.cm.tab10(np.linspace(0, 1, len(vectors)))

            for i, vector in enumerate(vectors):
                ax.quiver(
                    0, 0, 0, vector.x, vector.y, vector.z, color=colors[i], arrow_length_ratio=0.1
                )
                ax.scatter(vector.x, vector.y, vector.z, color=colors[i], s=100)

            ax.set_title(f"{len(vectors)} 3D Vectors")

        if export_format == "png":
            buffer = BytesIO()
            plt.savefig(buffer, format="png", dpi=150, bbox_inches="tight")
            buffer.seek(0)
            encoded = base64.b64encode(buffer.read()).decode()
            plt.close()
            return f"PNG encoded (base64): {encoded[:100]}... (truncated)"

        plt.close()
        return "Plot created successfully"

    async def _create_plotly_plot(self, vectors, dimension: str, export_format: str) -> str:
        """Erstelle plotly Plot"""
        if dimension == "2d":
            fig = go.Figure()
            for i, vector in enumerate(vectors):
                fig.add_trace(
                    go.Scatter(
                        x=[0, vector.x],
                        y=[0, vector.y],
                        mode="lines+markers",
                        name=f"Vector {i+1}",
                        line=dict(width=3),
                        marker=dict(size=[5, 10]),
                    )
                )
        else:  # 3d
            fig = go.Figure()
            for i, vector in enumerate(vectors):
                fig.add_trace(
                    go.Scatter3d(
                        x=[0, vector.x],
                        y=[0, vector.y],
                        z=[0, vector.z],
                        mode="lines+markers",
                        name=f"Vector {i+1}",
                        line=dict(width=8),
                        marker=dict(size=[5, 10]),
                    )
                )

        if export_format == "html":
            html_str = fig.to_html()
            return f"HTML plot created ({len(html_str)} characters)"
        elif export_format == "json":
            json_str = fig.to_json()
            return f"JSON plot data created ({len(json_str)} characters)"

        return "Plotly visualization created"

    async def _handle_geometric_analysis(self, args: Dict[str, Any]) -> List[TextContent]:
        """Behandle geometrische Analysen"""
        analysis_type = args["analysis_type"]
        dimension = args["dimension"]

        vectors = self.vectors_2d if dimension == "2d" else self.vectors_3d

        if not vectors:
            return [
                TextContent(type="text", text=f"Keine {dimension} Vektoren für Analyse vorhanden")
            ]

        if analysis_type == "angles":
            # Berechne Winkel zwischen allen Vektorpaaren
            angles = []
            for i in range(len(vectors)):
                for j in range(i + 1, len(vectors)):
                    v1, v2 = vectors[i], vectors[j]
                    if dimension == "2d":
                        dot_product = v1.x * v2.x + v1.y * v2.y
                    else:
                        dot_product = v1.x * v2.x + v1.y * v2.y + v1.z * v2.z

                    angle = np.arccos(
                        np.clip(dot_product / (v1.magnitude() * v2.magnitude()), -1, 1)
                    )
                    angles.append(f"Vector {i+1} & {j+1}: {np.degrees(angle):.2f}°")

            result = f"Winkel zwischen Vektoren:\n" + "\n".join(angles)

        elif analysis_type == "distances":
            # Berechne Distanzen zwischen Endpunkten
            distances = []
            for i in range(len(vectors)):
                for j in range(i + 1, len(vectors)):
                    v1, v2 = vectors[i], vectors[j]
                    if dimension == "2d":
                        dist = np.sqrt((v1.x - v2.x) ** 2 + (v1.y - v2.y) ** 2)
                    else:
                        dist = np.sqrt((v1.x - v2.x) ** 2 + (v1.y - v2.y) ** 2 + (v1.z - v2.z) ** 2)
                    distances.append(f"Vector {i+1} & {j+1}: {dist:.4f}")

            result = f"Distanzen zwischen Vektor-Endpunkten:\n" + "\n".join(distances)

        else:
            result = f"Analysis type '{analysis_type}' not yet implemented"

        return [TextContent(type="text", text=result)]

    async def run_server(self):
        """Starte den MCP Server"""
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream, write_stream, self.server.create_initialization_options()
            )


async def main():
    """Hauptfunktion für den MCP Server"""
    server = GeometryMCPServer()
    await server.run_server()


if __name__ == "__main__":
    asyncio.run(main())
