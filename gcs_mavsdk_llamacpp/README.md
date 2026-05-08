# AI-Powered Ground Control Station (MAVSDK + llama.cpp)

This project is a Ground Control Station built with Python and PyQt6.
It connects to UAVs using `MAVSDK-Python` and includes a completely embedded AI chatbot
powered by `llama-cpp-python`, allowing you to load local `.gguf` files directly.

## Setup

1. Install requirements:
   ```
   pip install -r requirements.txt
   ```
   *Note: installing llama-cpp-python might require a C++ compiler. See their official docs for GPU acceleration options.*

2. Run the application:
   ```
   export PYTHONPATH=.
   python main.py
   ```

## Features
- **Data Tab**: Live telemetry and HUD based on MAVSDK data.
- **Plan Tab**: Interactive Leaflet map (requires internet for tiles).
- **AI Chatbot**: Fully embedded. Use the "Load .gguf Model" button to load your local LLM file.
- **Connection**: Connect via UDP, TCP, or Serial COM ports.
