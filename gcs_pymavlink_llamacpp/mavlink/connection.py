import time
from pymavlink import mavutil
from PyQt6.QtCore import QThread, pyqtSignal

class MavlinkThread(QThread):
    telemetry_updated = pyqtSignal(dict)
    connection_status = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.connection_string = None
        self.baudrate = 115200
        self.running = False
        self.master = None

    def connect_vehicle(self, connection_string, baudrate=115200):
        self.connection_string = connection_string
        self.baudrate = baudrate
        self.running = True
        self.start()

    def disconnect_vehicle(self):
        self.running = False
        if self.master:
            self.master.close()
            self.master = None
        self.connection_status.emit("Disconnected")

    def run(self):
        try:
            self.connection_status.emit(f"Connecting to {self.connection_string}...")
            self.master = mavutil.mavlink_connection(self.connection_string, baud=self.baudrate)
            self.master.wait_heartbeat(timeout=5)
            self.connection_status.emit("Connected")

            while self.running:
                msg = self.master.recv_match(blocking=False)
                if msg:
                    msg_type = msg.get_type()
                    data = {}

                    if msg_type == 'HEARTBEAT':
                        data['type'] = 'HEARTBEAT'
                        data['armed'] = self.master.motors_armed()
                        data['mode'] = mavutil.mode_string_v10(msg)
                    elif msg_type == 'VFR_HUD':
                        data['type'] = 'VFR_HUD'
                        data['alt'] = msg.alt
                        data['airspeed'] = msg.airspeed
                        data['groundspeed'] = msg.groundspeed
                        data['heading'] = msg.heading
                        data['climb'] = msg.climb
                    elif msg_type == 'ATTITUDE':
                        data['type'] = 'ATTITUDE'
                        data['roll'] = msg.roll
                        data['pitch'] = msg.pitch
                        data['yaw'] = msg.yaw
                    elif msg_type == 'SYS_STATUS':
                        data['type'] = 'SYS_STATUS'
                        data['voltage_battery'] = msg.voltage_battery / 1000.0  # V
                        data['current_battery'] = msg.current_battery / 100.0   # A
                        data['battery_remaining'] = msg.battery_remaining       # %

                    if data:
                        self.telemetry_updated.emit(data)

                time.sleep(0.01)

        except Exception as e:
            self.connection_status.emit(f"Error: {str(e)}")
            self.running = False
