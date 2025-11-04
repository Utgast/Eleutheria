#!/usr/bin/env python3
"""
MCP Geometry Setup Script
=========================

Dieses Skript richtet die MCP Geometry Umgebung ein und startet alle notwendigen Komponenten.
"""

import subprocess
import sys
import os
import asyncio
import time
from pathlib import Path

def install_requirements():
    """Installiere alle notwendigen Pakete"""
    print("📦 Installiere Abhängigkeiten...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Alle Pakete erfolgreich installiert!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Fehler beim Installieren der Pakete: {e}")
        return False

def check_files():
    """Überprüfe ob alle notwendigen Dateien vorhanden sind"""
    required_files = [
        "vector_visualization.py",
        "mcp_geometry_server.py", 
        "mcp_geometry_client.py",
        "requirements.txt",
        "mcp_config.json"
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Fehlende Dateien: {', '.join(missing_files)}")
        return False
    
    print("✅ Alle notwendigen Dateien vorhanden!")
    return True

def start_server():
    """Starte den MCP Geometry Server"""
    print("🚀 Starte MCP Geometry Server...")
    try:
        # Server in einem separaten Prozess starten
        server_process = subprocess.Popen([
            sys.executable, "mcp_geometry_server.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        print("✅ MCP Server gestartet!")
        print(f"   Prozess ID: {server_process.pid}")
        return server_process
    except Exception as e:
        print(f"❌ Fehler beim Starten des Servers: {e}")
        return None

def run_client_demo():
    """Führe die Client-Demo aus"""
    print("🎭 Starte Client-Demo...")
    try:
        subprocess.run([sys.executable, "mcp_geometry_client.py"], check=True)
        print("✅ Client-Demo erfolgreich ausgeführt!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Fehler beim Ausführen der Client-Demo: {e}")

def run_visualization_demo():
    """Führe die Visualisierungs-Demo aus"""
    print("🎨 Starte Visualisierungs-Demo...")
    try:
        subprocess.run([sys.executable, "vector_visualization.py"], check=True)
        print("✅ Visualisierungs-Demo erfolgreich ausgeführt!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Fehler beim Ausführen der Visualisierungs-Demo: {e}")

def main():
    """Hauptfunktion"""
    print("🌟 MCP Geometry Setup")
    print("=" * 50)
    
    # 1. Dateien überprüfen
    if not check_files():
        print("🛑 Setup abgebrochen - fehlende Dateien!")
        return
    
    # 2. Abhängigkeiten installieren
    if not install_requirements():
        print("🛑 Setup abgebrochen - Installationsfehler!")
        return
    
    print("\n🎯 Was möchten Sie tun?")
    print("1. Nur Visualisierung ausführen (ohne MCP)")
    print("2. MCP Server starten")
    print("3. MCP Client-Demo ausführen") 
    print("4. Alles ausführen (Visualisierung + MCP)")
    print("5. Jupyter Notebook öffnen")
    
    choice = input("\nWählen Sie eine Option (1-5): ").strip()
    
    if choice == "1":
        run_visualization_demo()
    
    elif choice == "2":
        server_process = start_server()
        if server_process:
            print("\n⚡ Server läuft. Drücken Sie Enter zum Beenden...")
            input()
            server_process.terminate()
            print("🛑 Server beendet.")
    
    elif choice == "3":
        run_client_demo()
    
    elif choice == "4":
        print("\n🚀 Starte komplette Demo...")
        
        # Visualisierung
        run_visualization_demo()
        
        # MCP Server starten
        server_process = start_server()
        if server_process:
            time.sleep(2)  # Kurz warten bis Server bereit ist
            
            # Client-Demo
            run_client_demo()
            
            # Server beenden
            server_process.terminate()
            print("🛑 Server beendet.")
    
    elif choice == "5":
        print("📓 Öffne Jupyter Notebook...")
        try:
            subprocess.run([
                sys.executable, "-m", "jupyter", "notebook", 
                "geometrie_vektoren.ipynb"
            ], check=True)
        except subprocess.CalledProcessError:
            print("❌ Jupyter nicht installiert. Installiere mit: pip install jupyter")
    
    else:
        print("❌ Ungültige Auswahl!")
    
    print("\n✨ Setup abgeschlossen!")

if __name__ == "__main__":
    main()
