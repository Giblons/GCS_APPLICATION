import math
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QColor, QPen, QFont
from PyQt6.QtCore import Qt, QRectF

class HUDWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(400, 300)
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0
        self.alt = 0.0
        self.speed = 0.0
        self.armed = False

    def update_attitude(self, roll, pitch, yaw):
        self.roll = roll
        self.pitch = pitch
        self.yaw = yaw
        self.update()

    def update_vfr(self, alt, speed):
        self.alt = alt
        self.speed = speed
        self.update()

    def update_status(self, armed):
        self.armed = armed
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        width = self.width()
        height = self.height()
        center_x = width / 2
        center_y = height / 2

        # Draw Sky and Ground
        painter.save()
        painter.translate(center_x, center_y)
        painter.rotate(-math.degrees(self.roll))
        painter.translate(-center_x, -center_y)

        pitch_offset = self.pitch * 200  # Scale factor

        # Sky
        painter.fillRect(int(-width), int(-height*2 + pitch_offset), int(width*3), int(height*2), QColor(85, 170, 255))
        # Ground
        painter.fillRect(int(-width), int(center_y + pitch_offset), int(width*3), int(height*2), QColor(139, 195, 74))

        # Horizon line
        painter.setPen(QPen(Qt.GlobalColor.white, 2))
        painter.drawLine(int(-width), int(center_y + pitch_offset), int(width*2), int(center_y + pitch_offset))

        painter.restore()

        # Draw Aircraft Symbol (Crosshair)
        painter.setPen(QPen(Qt.GlobalColor.red, 3))
        painter.drawLine(int(center_x - 30), int(center_y), int(center_x - 10), int(center_y))
        painter.drawLine(int(center_x + 10), int(center_y), int(center_x + 30), int(center_y))
        painter.drawLine(int(center_x), int(center_y - 10), int(center_x), int(center_y + 10))

        # Draw Text Elements
        painter.setPen(QPen(Qt.GlobalColor.white))
        painter.setFont(QFont("Arial", 12, QFont.Weight.Bold))

        # Altitude
        painter.drawText(int(width - 80), int(center_y), f"ALT: {self.alt:.1f}m")
        # Speed
        painter.drawText(10, int(center_y), f"SPD: {self.speed:.1f}m/s")
        # Armed Status
        status_color = Qt.GlobalColor.red if not self.armed else Qt.GlobalColor.green
        status_text = "DISARMED" if not self.armed else "ARMED"
        painter.setPen(QPen(status_color))
        painter.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        painter.drawText(int(center_x - 50), 40, status_text)
