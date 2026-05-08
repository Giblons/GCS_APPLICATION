import asyncio
from mavsdk import System
from PyQt6.QtCore import QThread, pyqtSignal

class MavsdkThread(QThread):
    telemetry_updated = pyqtSignal(dict)
    connection_status = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.connection_string = None
        self.running = False
        self.loop = None

    def connect_vehicle(self, connection_string, baudrate=None):
        self.connection_string = connection_string
        if baudrate and self.connection_string.startswith("serial://"):
            self.connection_string = f"{self.connection_string}:{baudrate}"

        # MAVSDK format mapping (basic)
        if self.connection_string.startswith("COM") or self.connection_string.startswith("/dev/"):
            self.connection_string = f"serial://{self.connection_string}"
        elif self.connection_string.startswith("udpin:"):
            self.connection_string = self.connection_string.replace("udpin:", "udp://")
        elif self.connection_string.startswith("tcp:"):
            self.connection_string = self.connection_string.replace("tcp:", "tcp://")

        self.running = True
        self.start()

    def disconnect_vehicle(self):
        self.running = False
        self.connection_status.emit("Disconnected")

    async def run_mavsdk(self):
        drone = System()
        self.connection_status.emit(f"Connecting to {self.connection_string}...")
        try:
            await drone.connect(system_address=self.connection_string)

            self.connection_status.emit("Waiting for drone to connect...")
            async for state in drone.core.connection_state():
                if state.is_connected:
                    self.connection_status.emit("Connected")
                    break

            # Start background tasks for telemetry
            # Keeping strong references to tasks to prevent garbage collection
            self._tasks = [
                asyncio.create_task(self.monitor_position(drone)),
                asyncio.create_task(self.monitor_attitude(drone)),
                asyncio.create_task(self.monitor_battery(drone)),
                asyncio.create_task(self.monitor_armed_state(drone))
            ]

            while self.running:
                await asyncio.sleep(0.1)

        except Exception as e:
            self.connection_status.emit(f"Error: {str(e)}")
            self.running = False

    async def monitor_position(self, drone):
        async for position in drone.telemetry.position():
            if not self.running: break
            data = {
                'type': 'VFR_HUD',
                'alt': position.relative_altitude_m,
                'groundspeed': 0.0, # MAVSDK requires different stream for speed
                'climb': 0.0
            }
            self.telemetry_updated.emit(data)

    async def monitor_attitude(self, drone):
        async for attitude in drone.telemetry.attitude_euler():
            if not self.running: break
            import math
            data = {
                'type': 'ATTITUDE',
                'roll': math.radians(attitude.roll_deg),
                'pitch': math.radians(attitude.pitch_deg),
                'yaw': math.radians(attitude.yaw_deg)
            }
            self.telemetry_updated.emit(data)

    async def monitor_battery(self, drone):
        async for battery in drone.telemetry.battery():
            if not self.running: break
            data = {
                'type': 'SYS_STATUS',
                'voltage_battery': battery.voltage_v
            }
            self.telemetry_updated.emit(data)

    async def monitor_armed_state(self, drone):
        async for armed in drone.telemetry.armed():
            if not self.running: break
            data = {
                'type': 'HEARTBEAT',
                'armed': armed
            }
            self.telemetry_updated.emit(data)

    def run(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self.run_mavsdk())
        self.loop.close()
