import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QTabWidget, QLabel, QComboBox,
                             QPushButton, QLineEdit, QSplitter)
from PyQt6.QtCore import Qt

from utils.styles import MAIN_STYLE
from ui.tabs.data_tab import DataTab
from ui.tabs.plan_tab import PlanTab
from ai.chatbot import ChatbotWidget
from mavlink.connection import MavlinkThread

class GCSMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI-Powered Ground Control Station")
        self.resize(1200, 800)
        self.setStyleSheet(MAIN_STYLE)

        self.mavlink_thread = MavlinkThread()
        self.mavlink_thread.connection_status.connect(self.update_status)

        self.init_ui()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)

        # Top connection bar
        conn_layout = QHBoxLayout()
        self.conn_str_input = QComboBox()
        self.conn_str_input.setEditable(True)
        self.conn_str_input.addItems(["udpin:localhost:14550", "tcp:localhost:5760", "COM1", "COM3", "/dev/ttyUSB0"])

        self.baud_input = QComboBox()
        self.baud_input.addItems(["115200", "57600", "921600"])

        self.btn_connect = QPushButton("Connect")
        self.btn_connect.clicked.connect(self.toggle_connection)

        self.lbl_status = QLabel("Disconnected")
        self.lbl_status.setStyleSheet("color: red; font-weight: bold;")

        conn_layout.addWidget(QLabel("Connection:"))
        conn_layout.addWidget(self.conn_str_input)
        conn_layout.addWidget(QLabel("Baud:"))
        conn_layout.addWidget(self.baud_input)
        conn_layout.addWidget(self.btn_connect)
        conn_layout.addWidget(self.lbl_status)
        conn_layout.addStretch()

        main_layout.addLayout(conn_layout)

        # Splitter for Tabs (Left) and Chatbot (Right)
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Tabs
        self.tabs = QTabWidget()
        self.data_tab = DataTab()
        self.plan_tab = PlanTab()

        self.tabs.addTab(self.data_tab, "Data")
        self.tabs.addTab(self.plan_tab, "Plan")
        self.tabs.addTab(QWidget(), "Setup")
        self.tabs.addTab(QWidget(), "Config")
        self.tabs.addTab(QWidget(), "Simulation")

        # AI Chatbot
        self.chatbot = ChatbotWidget()

        splitter.addWidget(self.tabs)
        splitter.addWidget(self.chatbot)
        splitter.setSizes([800, 400])

        main_layout.addWidget(splitter, stretch=1)

        # Connect telemetry signals
        self.mavlink_thread.telemetry_updated.connect(self.data_tab.update_telemetry)

    def toggle_connection(self):
        if not self.mavlink_thread.running:
            conn_str = self.conn_str_input.currentText()
            baud = int(self.baud_input.currentText())
            self.mavlink_thread.connect_vehicle(conn_str, baud)
            self.btn_connect.setText("Disconnect")
        else:
            self.mavlink_thread.disconnect_vehicle()
            self.btn_connect.setText("Connect")

    def update_status(self, status):
        self.lbl_status.setText(status)
        if status == "Connected":
            self.lbl_status.setStyleSheet("color: green; font-weight: bold;")
        elif status == "Disconnected":
            self.lbl_status.setStyleSheet("color: red; font-weight: bold;")
        else:
            self.lbl_status.setStyleSheet("color: yellow; font-weight: bold;")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GCSMainWindow()
    window.show()
    sys.exit(app.exec())
