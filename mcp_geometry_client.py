"""
MCP Geometry Client
===================

Ein Client für den MCP Geometry Server.
Demonstriert wie man mit dem Geometrie-Server über MCP kommuniziert.
"""

import asyncio
import json
from typing import Dict, Any, List
from mcp import ClientSession, StdioServerParameters

class GeometryMCPClient:
    """Client für MCP Geometry Server"""
    
    def __init__(self):
        self.session = None
    
    async def connect(self):
        """Verbinde mit dem Geometry Server"""
        server_params = StdioServerParameters(
            command="python",
            args=["mcp_geometry_server.py"],
        )
        
        self.session = ClientSession(server_params)
        await self.session.initialize()
        print("Mit Geometry MCP Server verbunden!")
    
    async def disconnect(self):
        """Trenne Verbindung"""
        if self.session:
            await self.session.close()
            print("Verbindung getrennt.")
    
    async def list_resources(self):
        """Liste alle verfügbaren Ressourcen"""
        if not self.session:
            print("Nicht verbunden!")
            return
        
        resources = await self.session.list_resources()
        print("\nVerfügbare Ressourcen:")
        for resource in resources:
            print(f"- {resource.name}: {resource.description}")
            print(f"  URI: {resource.uri}")
    
    async def list_tools(self):
        """Liste alle verfügbaren Tools"""
        if not self.session:
            print("Nicht verbunden!")
            return
        
        tools = await self.session.list_tools()
        print("\nVerfügbare Tools:")
        for tool in tools:
            print(f"- {tool.name}: {tool.description}")
    
    async def add_vector_2d(self, x: float, y: float):
        """Füge 2D Vektor hinzu"""
        if not self.session:
            print("Nicht verbunden!")
            return
        
        result = await self.session.call_tool(
            "add_2d_vector",
            {"x": x, "y": y}
        )
        print(f"2D Vektor hinzugefügt: {result}")
    
    async def add_vector_3d(self, x: float, y: float, z: float):
        """Füge 3D Vektor hinzu"""
        if not self.session:
            print("Nicht verbunden!")
            return
        
        result = await self.session.call_tool(
            "add_3d_vector", 
            {"x": x, "y": y, "z": z}
        )
        print(f"3D Vektor hinzugefügt: {result}")
    
    async def perform_vector_operation(self, operation: str, vector1_index: int, 
                                     dimension: str, vector2_index: int = None):
        """Führe Vektoroperation durch"""
        if not self.session:
            print("Nicht verbunden!")
            return
        
        args = {
            "operation": operation,
            "vector1_index": vector1_index,
            "dimension": dimension
        }
        
        if vector2_index is not None:
            args["vector2_index"] = vector2_index
        
        result = await self.session.call_tool("vector_operations", args)
        print(f"Vektoroperation Ergebnis:\n{result}")
    
    async def create_visualization(self, viz_type: str, dimension: str, 
                                 export_format: str = "png"):
        """Erstelle Visualisierung"""
        if not self.session:
            print("Nicht verbunden!")
            return
        
        result = await self.session.call_tool(
            "create_visualization",
            {
                "type": viz_type,
                "dimension": dimension, 
                "export_format": export_format
            }
        )
        print(f"Visualisierung erstellt:\n{result}")
    
    async def analyze_geometry(self, analysis_type: str, dimension: str):
        """Führe geometrische Analyse durch"""
        if not self.session:
            print("Nicht verbunden!")
            return
        
        result = await self.session.call_tool(
            "geometric_analysis",
            {
                "analysis_type": analysis_type,
                "dimension": dimension
            }
        )
        print(f"Geometrische Analyse:\n{result}")
    
    async def read_resource(self, uri: str):
        """Lese Ressource"""
        if not self.session:
            print("Nicht verbunden!")
            return
        
        content = await self.session.read_resource(uri)
        print(f"Ressource {uri}:")
        
        try:
            # Versuche JSON zu parsen für schönere Ausgabe
            data = json.loads(content)
            print(json.dumps(data, indent=2, ensure_ascii=False))
        except:
            print(content)

async def interactive_demo():
    """Interaktive Demo des MCP Geometry Clients"""
    client = GeometryMCPClient()
    
    try:
        print("=== MCP Geometry Client Demo ===")
        await client.connect()
        
        # Liste verfügbare Ressourcen und Tools
        await client.list_resources()
        await client.list_tools()
        
        print("\n=== Vektoren hinzufügen ===")
        # Füge einige Testvektoren hinzu
        await client.add_vector_2d(3.0, 4.0)
        await client.add_vector_2d(-2.0, 1.0)
        await client.add_vector_2d(1.0, -2.0)
        
        await client.add_vector_3d(1.0, 2.0, 3.0)
        await client.add_vector_3d(-1.0, 1.0, -1.0)
        
        print("\n=== Ressourcen lesen ===")
        # Lese aktuelle Vektoren
        await client.read_resource("geometry://vectors/2d")
        await client.read_resource("geometry://vectors/3d")
        await client.read_resource("geometry://visualizations/current")
        
        print("\n=== Vektoroperationen ===")
        # Führe einige Operationen durch
        await client.perform_vector_operation("magnitude", 0, "2d")
        await client.perform_vector_operation("add", 0, "2d", 1)
        await client.perform_vector_operation("dot_product", 0, "3d", 1)
        
        print("\n=== Visualisierungen ===")
        # Erstelle Visualisierungen
        await client.create_visualization("matplotlib", "2d", "png")
        await client.create_visualization("plotly", "3d", "html")
        
        print("\n=== Geometrische Analysen ===")
        # Führe Analysen durch
        await client.analyze_geometry("angles", "2d")
        await client.analyze_geometry("distances", "3d")
        
    except Exception as e:
        print(f"Fehler in der Demo: {e}")
    
    finally:
        await client.disconnect()

async def main():
    """Hauptfunktion"""
    await interactive_demo()

if __name__ == "__main__":
    asyncio.run(main())
