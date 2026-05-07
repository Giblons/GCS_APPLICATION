from PyQt6.QtWidgets import QWidget, QVBoxLayout, QGridLayout, QLabel
from PyQt6.QtCore import Qt
from ui.widgets.hud import HUDWidget

class LargeDataLabel(QWidget):
    def __init__(self, title, color_hex):
        super().__init__()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.title_label = QLabel(title)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet("color: white; font-size: 14px;")

        self.value_label = QLabel("0.00")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.value_label.setStyleSheet(f"color: {color_hex}; font-size: 48px; font-weight: bold;")

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        self.setLayout(layout)

    def set_value(self, val):
        self.value_label.setText(f"{val:.2f}")

class DataTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Top half: HUD
        self.hud = HUDWidget()
        layout.addWidget(self.hud, stretch=1)

        # Bottom half: Large telemetry values
        data_layout = QGridLayout()
        self.lbl_alt = LargeDataLabel("Altitude (m)", "#E1BEE7")
        self.lbl_spd = LargeDataLabel("GroundSpeed (m/s)", "#FFCC80")
        self.lbl_yaw = LargeDataLabel("Yaw (deg)", "#81C784")
        self.lbl_dist = LargeDataLabel("Dist to WP (m)", "#F48FB1")
        self.lbl_vspd = LargeDataLabel("Vertical Speed (m/s)", "#FFF59D")
        self.lbl_bat = LargeDataLabel("Battery (V)", "#80DEEA")

        data_layout.addWidget(self.lbl_alt, 0, 0)
        data_layout.addWidget(self.lbl_spd, 0, 1)
        data_layout.addWidget(self.lbl_dist, 1, 0)
        data_layout.addWidget(self.lbl_yaw, 1, 1)
        data_layout.addWidget(self.lbl_vspd, 2, 0)
        data_layout.addWidget(self.lbl_bat, 2, 1)

        layout.addLayout(data_layout, stretch=1)
        self.setLayout(layout)

    def update_telemetry(self, data):
        if data.get('type') == 'VFR_HUD':
            self.hud.update_vfr(data['alt'], data['groundspeed'])
            self.lbl_alt.set_value(data['alt'])
            self.lbl_spd.set_value(data['groundspeed'])
            self.lbl_vspd.set_value(data['climb'])
        elif data.get('type') == 'ATTITUDE':
            import math
            self.hud.update_attitude(data['roll'], data['pitch'], data['yaw'])
            self.lbl_yaw.set_value(math.degrees(data['yaw']))
        elif data.get('type') == 'HEARTBEAT':
            self.hud.update_status(data['armed'])
        elif data.get('type') == 'SYS_STATUS':
            self.lbl_bat.set_value(data['voltage_battery'])
