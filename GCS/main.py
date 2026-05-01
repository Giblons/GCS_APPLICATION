import sys
import cv2
import numpy as np
import json
import requests
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, 
                             QTextEdit, QFrame, QSplitter, QGroupBox, QFormLayout, QComboBox)
from PyQt6.QtCore import Qt, pyqtSignal, QObject, QThread, pyqtSlot
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWebEngineWidgets import QWebEngineView
from pymavlink import mavutil
from ultralytics import YOLO

# --- AI CHAT COMPONENT ---
class AIChatThread(QThread):
    response_signal = pyqtSignal(str)
    def __init__(self, prompt, model="qwen3:14b"):
        super().__init__()
        self.prompt, self.model = prompt, model
    def run(self):
        try:
            payload = {"model": self.model, "prompt": self.prompt, "stream": False}
            response = requests.post("http://localhost:11434/api/generate", json=payload, timeout=60)
            if response.status_code == 200: self.response_signal.emit(response.json().get("response", "No response"))
            else: self.response_signal.emit(f"AI Error: {response.status_code}")
        except Exception as e: self.response_signal.emit(f"AI Connection Error: {str(e)}")

# --- VIDEO & TRACKING COMPONENT ---
class VideoThread(QThread):
    new_frame = pyqtSignal(QImage)
    target_error = pyqtSignal(float, float)

    def __init__(self, model_path="/home/giblon/object-detection/yolo26n.pt"):
        super().__init__()
        self.model_path = model_path
        self.running = True
        self.tracking_enabled = False
        self.tracking_class = "person"
        
    def run(self):
        model = YOLO(self.model_path)
        cap = cv2.VideoCapture(0)
        while self.running:
            ret, frame = cap.read()
            if ret:
                results = model(frame, verbose=False)
                annotated_frame = results[0].plot()
                h, w, _ = frame.shape
                img_center_x, img_center_y = w / 2, h / 2
                found_target = False
                if self.tracking_enabled:
                    for box in results[0].boxes:
                        cls_id = int(box.cls[0])
                        if model.names[cls_id] == self.tracking_class:
                            x1, y1, x2, y2 = box.xyxy[0]
                            box_center_x, box_center_y = (x1 + x2) / 2, (y1 + y2) / 2
                            error_x = (box_center_x - img_center_x) / (w / 2)
                            error_y = (box_center_y - img_center_y) / (h / 2)
                            self.target_error.emit(float(error_x), float(error_y))
                            cv2.circle(annotated_frame, (int(box_center_x), int(box_center_y)), 20, (0, 0, 255), 2)
                            found_target = True
                            break
                if not found_target: self.target_error.emit(0.0, 0.0)
                rgb_image = cv2.cvtColor(annotated_frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_image.shape
                qt_img = QImage(rgb_image.data, w, h, ch*w, QImage.Format.Format_RGB888)
                self.new_frame.emit(qt_img.scaled(640, 480, Qt.AspectRatioMode.KeepAspectRatio))
            else: self.msleep(100)
        cap.release()

# --- MAVLINK SWARM COMPONENT ---
class MAVLinkDrone(QThread):
    update = pyqtSignal(int, dict)
    status = pyqtSignal(int, str)
    command_trigger = pyqtSignal(str, dict)
    def __init__(self, drone_id, connection_string):
        super().__init__()
        self.drone_id, self.connection_string = drone_id, connection_string
        self.running, self.mav = True, None
        self.tracking_enabled = False
        self.error_x, self.error_y = 0.0, 0.0
        self.command_trigger.connect(self._execute_command)
    def set_tracking_data(self, x, y): self.error_x, self.error_y = x, y
    def run(self):
        try:
            self.mav = mavutil.mavlink_connection(self.connection_string)
            self.mav.wait_heartbeat()
            self.status.emit(self.drone_id, "Connected!")
            while self.running:
                msg = self.mav.recv_match(type=['GLOBAL_POSITION_INT', 'SYS_STATUS', 'HEARTBEAT'], blocking=False)
                if msg:
                    data = {}
                    m_type = msg.get_type()
                    if m_type == 'GLOBAL_POSITION_INT': data['lat'], data['lon'], data['alt'] = msg.lat/1e7, msg.lon/1e7, msg.relative_alt/1000.0
                    elif m_type == 'SYS_STATUS': data['battery'] = msg.battery_remaining
                    elif m_type == 'HEARTBEAT': data['mode'] = mavutil.mode_string_v10(msg)
                    if data: self.update.emit(self.drone_id, data)
                self.msleep(50)
        except Exception as e: self.status.emit(self.drone_id, f"Error: {str(e)}")
    @pyqtSlot(str, dict)
    def _execute_command(self, cmd, params):
        if not self.mav: return
        if cmd == "ARM": self.mav.mav.command_long_send(self.mav.target_system, self.mav.target_component, 400, 0, 1, 0, 0, 0, 0, 0, 0)
        elif cmd == "TAKEOFF": self.mav.mav.command_long_send(self.mav.target_system, self.mav.target_component, 22, 0, 0, 0, 0, 0, 0, 0, params.get('alt', 10))
        elif cmd == "LAND": self.mav.mav.command_long_send(self.mav.target_system, self.mav.target_component, 21, 0, 0, 0, 0, 0, 0, 0, 0)

# --- UNIFIED GCS MAIN WINDOW ---
class GCSMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Thesis Master GCS - Unified Swarm & Tracking System")
        self.resize(1600, 1000)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # --- LEFT PANEL: Maps & Video ---
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        self.view_splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Initialize Map with Custom User-Agent (Fix 403)
        self.map_view = QWebEngineView()
        self.map_view.page().profile().setHttpUserAgent("ThesisMasterGCS/1.0 (giblon@contact.com)")
        self.map_view.setHtml(self.get_map_html())
        
        video_container = QWidget()
        video_vbox = QVBoxLayout(video_container)
        self.video_label = QLabel("Initializing Unified AI Surveillance...")
        self.video_label.setStyleSheet("background-color: black; border: 2px solid #333;")
        self.video_label.setMinimumHeight(400)
        self.video_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        tracking_controls = QHBoxLayout()
        self.class_selector = QComboBox()
        self.class_selector.addItems(["person", "car", "dog", "drone"])
        self.btn_track = QPushButton("Enable AI Target Lock")
        self.btn_track.setCheckable(True)
        self.btn_track.toggled.connect(self.toggle_tracking)
        tracking_controls.addWidget(QLabel("Target:"))
        tracking_controls.addWidget(self.class_selector)
        tracking_controls.addWidget(self.btn_track)
        
        video_vbox.addWidget(self.video_label)
        video_vbox.addLayout(tracking_controls)
        
        self.view_splitter.addWidget(self.map_view)
        self.view_splitter.addWidget(video_container)
        self.view_splitter.setSizes([500, 500])
        
        swarm_box = QGroupBox("Synchronized Swarm Control")
        swarm_layout = QVBoxLayout()
        self.conn_input = QLineEdit("14550, 14551")
        self.btn_connect = QPushButton("Connect Fleet")
        self.btn_connect.clicked.connect(self.connect_swarm)
        cmd_row = QHBoxLayout()
        self.btn_sync_arm = QPushButton("SYNC ARM")
        self.btn_sync_arm.clicked.connect(lambda: self.dispatch_swarm_command("ARM"))
        self.btn_sync_takeoff = QPushButton("SYNC TAKEOFF")
        self.btn_sync_takeoff.clicked.connect(lambda: self.dispatch_swarm_command("TAKEOFF", {'alt': 10}))
        self.btn_sync_land = QPushButton("SYNC LAND")
        self.btn_sync_land.clicked.connect(lambda: self.dispatch_swarm_command("LAND"))
        cmd_row.addWidget(self.btn_sync_arm); cmd_row.addWidget(self.btn_sync_takeoff); cmd_row.addWidget(self.btn_sync_land)
        swarm_layout.addWidget(self.conn_input); swarm_layout.addWidget(self.btn_connect); swarm_layout.addLayout(cmd_row)
        swarm_box.setLayout(swarm_layout)
        
        left_layout.addWidget(self.view_splitter)
        left_layout.addWidget(swarm_box)
        
        # --- RIGHT PANEL ---
        right_panel = QWidget()
        right_panel.setFixedWidth(400)
        right_layout = QVBoxLayout(right_panel)
        self.chat_history = QTextEdit()
        self.chat_history.setReadOnly(True)
        self.chat_history.setStyleSheet("background-color: #1e1e2e; color: #cdd6f4;")
        self.chat_input = QLineEdit()
        self.chat_input.returnPressed.connect(self.handle_chat)
        right_layout.addWidget(QLabel("<b>Onyx Mission Intelligence</b>"))
        right_layout.addWidget(self.chat_history); right_layout.addWidget(self.chat_input)
        
        self.main_splitter.addWidget(left_panel)
        self.main_splitter.addWidget(right_panel)
        main_layout.addWidget(self.main_splitter)

        self.video_thread = VideoThread()
        self.video_thread.new_frame.connect(lambda img: self.video_label.setPixmap(QPixmap.fromImage(img)))
        self.video_thread.target_error.connect(self.propagate_tracking)
        self.video_thread.start()
        self.drones = {}

    def toggle_tracking(self, checked):
        self.video_thread.tracking_class = self.class_selector.currentText()
        self.video_thread.tracking_enabled = checked
        for d in self.drones.values(): d.tracking_enabled = checked
    def propagate_tracking(self, x, y):
        for d in self.drones.values(): d.set_tracking_data(x, y)
    def connect_swarm(self):
        ports = self.conn_input.text().split(',')
        for i, port in enumerate(ports):
            p = port.strip()
            if p and (i+1 not in self.drones):
                d = MAVLinkDrone(i+1, f"udp:127.0.0.1:{p}")
                d.status.connect(lambda d_id, msg: self.chat_history.append(f"Drone {d_id}: {msg}"))
                d.update.connect(lambda d_id, data: self.map_view.page().runJavaScript(f"updateDrone({d_id}, {data['lat']}, {data['lon']});") if 'lat' in data else None)
                d.start()
                self.drones[i+1] = d
    def dispatch_swarm_command(self, cmd, params=None):
        for drone in self.drones.values(): drone.command_trigger.emit(cmd, params or {})
    def handle_chat(self):
        text = self.chat_input.text()
        if not text: return
        self.chat_history.append(f"User: {text}"); self.chat_input.clear()
        self.ai_thread = AIChatThread(text)
        self.ai_thread.response_signal.connect(lambda res: self.chat_history.append(f"Onyx AI: {res}"))
        self.ai_thread.start()
    def get_map_html(self):
        return """
            <html>
                <head>
                    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
                    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
                </head>
                <body>
                    <div id="map" style="height: 100%; width: 100%;"></div>
                    <script>
                        var map = L.map('map').setView([0, 0], 2);
                        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);
                        var drones = {};
                        function updateDrone(id, lat, lon) {
                            if (!drones[id]) { drones[id] = L.circleMarker([lat, lon], { radius: 10 }).addTo(map); }
                            drones[id].setLatLng([lat, lon]);
                            if (id === 1) map.setView([lat, lon], 16);
                        }
                    </script>
                </body>
            </html>
        """

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GCSMainWindow()
    window.show()
    sys.exit(app.exec())
