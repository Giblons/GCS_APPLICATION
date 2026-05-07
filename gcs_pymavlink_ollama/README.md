# AI-Powered Ground Control Station (PyMavlink + Ollama)

This project is a Ground Control Station built with Python and PyQt6.
It connects to UAVs using `pymavlink` and includes a built-in AI chatbot
powered by Ollama.

## Setup

1. Install requirements:
   ```
   pip install -r requirements.txt
   ```

2. Run the application:
   ```
   export PYTHONPATH=.
   python main.py
   ```

## Features
- **Data Tab**: Live telemetry and HUD based on MAVLink data.
- **Plan Tab**: Interactive Leaflet map (requires internet for tiles).
- **AI Chatbot**: Persistently visible on the right. Enter your Ollama host and model.
- **Connection**: Connect via UDP, TCP, or Serial COM ports.
