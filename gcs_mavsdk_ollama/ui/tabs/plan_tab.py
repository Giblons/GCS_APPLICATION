import os
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl

class PlanTab(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)

        self.browser = QWebEngineView()

        # Simple Leaflet map HTML
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Map</title>
            <meta charset="utf-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.7.1/dist/leaflet.css" />
            <script src="https://unpkg.com/leaflet@1.7.1/dist/leaflet.js"></script>
            <style>
                body { padding: 0; margin: 0; }
                html, body, #map { height: 100%; width: 100vw; }
            </style>
        </head>
        <body>
            <div id="map"></div>
            <script>
                var map = L.map('map').setView([0, 0], 2);
                L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                    attribution: '&copy; OpenStreetMap contributors'
                }).addTo(map);
                var marker = null;

                function updateLocation(lat, lon) {
                    var newLatLng = new L.LatLng(lat, lon);
                    if (marker === null) {
                        marker = L.marker(newLatLng).addTo(map);
                        map.setView(newLatLng, 15);
                    } else {
                        marker.setLatLng(newLatLng);
                    }
                }
            </script>
        </body>
        </html>
        """

        self.browser.setHtml(html_content)
        layout.addWidget(self.browser)
        self.setLayout(layout)

    def update_location(self, lat, lon):
        # Call javascript function
        js_code = f"updateLocation({lat}, {lon});"
        self.browser.page().runJavaScript(js_code)
