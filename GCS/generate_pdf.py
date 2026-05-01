from fpdf import FPDF
import os

pdf = FPDF()
pdf.add_page()
pdf.set_font("helvetica", "B", 16)
pdf.cell(190, 10, "Advanced Swarm GCS - Master Thesis Project Summary", ln=True, align='C')
pdf.ln(10)
pdf.set_font("helvetica", size=11)

summary = """
1. Project Foundation:
   - Created the 'GCS Application' directory.
   - Leveraged the existing 'object-detection' virtual environment.
   - Installed PyQt6, PyQt6-WebEngine, and pymavlink.

2. Core GCS Architecture (main.py):
   - Multi-Threaded Engine: AI Surveillance, MAVLink, and AI Chat in separate threads.
   - Interactive Mapping: Leaflet-based map with Drone Tracking and Map Themes.

3. Advanced Surveillance & Tracking:
   - AI Vision: Integrated YOLOv8 for real-time detection.
   - Visual Servoing: Target locking with X/Y error calculation.

4. Swarm & Mission Control:
   - Swarm Support: Multi-drone connection and tracking.
   - Swarm Commands: Simultaneous Take Off, Arm, and Land.
   - Waypoint Editor: Interactive mission planner (Save/Load).

5. Intelligence & Data:
   - Onyx AI Brain: Integrated local Onyx (Ollama/Docker) model.
   - Flight Logging: CSV-based real-time telemetry recording.

6. Deployment:
   - Launcher script and Desktop Shortcut icon.

Answers to Technical Questions:
- Running the App: Use the Desktop icon or Terminal command.
- Object Detection: Integrated into GCS but shares model from detection folder.
- AI Connection: Connects to Onyx via Ollama on port 11434.
"""

for line in summary.split('\n'):
    pdf.cell(0, 7, line, ln=True)

output_path = "/home/giblon/Desktop/GCS_Project_Summary.pdf"
pdf.output(output_path)
print(f"PDF successfully saved to {output_path}")
