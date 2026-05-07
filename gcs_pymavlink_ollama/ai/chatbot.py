import json
import requests
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QLineEdit, QPushButton, QLabel, QHBoxLayout
from PyQt6.QtCore import QThread, pyqtSignal, Qt

class OllamaThread(QThread):
    response_received = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, host, model, prompt, context=None):
        super().__init__()
        self.host = host
        self.model = model
        self.prompt = prompt
        self.context = context

    def run(self):
        try:
            url = f"{self.host}/api/generate"
            data = {
                "model": self.model,
                "prompt": self.prompt,
                "stream": False
            }
            if self.context:
                data["context"] = self.context

            response = requests.post(url, json=data, timeout=30)
            if response.status_code == 200:
                result = response.json()
                self.response_received.emit(result.get("response", ""))
            else:
                self.error_occurred.emit(f"Error: {response.status_code}")
        except Exception as e:
            self.error_occurred.emit(f"Connection Error: {str(e)}")


class ChatbotWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.host = "http://localhost:11434"
        self.model = "llama3" # Default model

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)

        title = QLabel("AI Assistant (Ollama)")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(title)

        # Chat history
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        layout.addWidget(self.chat_display)

        # Input area
        input_layout = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Ask the AI about MAVLink or UAVs...")
        self.input_field.returnPressed.connect(self.send_message)

        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self.send_message)

        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.send_button)

        layout.addLayout(input_layout)

        # Config area
        config_layout = QHBoxLayout()
        self.host_input = QLineEdit()
        self.host_input.setText(self.host)
        self.model_input = QLineEdit()
        self.model_input.setText(self.model)

        config_layout.addWidget(QLabel("Host:"))
        config_layout.addWidget(self.host_input)
        config_layout.addWidget(QLabel("Model:"))
        config_layout.addWidget(self.model_input)

        layout.addLayout(config_layout)

        self.setLayout(layout)

    def send_message(self):
        text = self.input_field.text().strip()
        if not text:
            return

        self.host = self.host_input.text().strip()
        self.model = self.model_input.text().strip()

        self.chat_display.append(f"<b>You:</b> {text}")
        self.input_field.clear()

        self.send_button.setEnabled(False)
        self.chat_display.append("<i>Thinking...</i>")

        self.thread = OllamaThread(self.host, self.model, text)
        self.thread.response_received.connect(self.handle_response)
        self.thread.error_occurred.connect(self.handle_error)
        self.thread.start()

    def handle_response(self, response):
        # Remove the "Thinking..." line (simplified approach)
        text = self.chat_display.toHtml()
        text = text.replace("<i>Thinking...</i>", "")
        self.chat_display.setHtml(text)

        self.chat_display.append(f"<b>AI:</b> {response}<br>")
        self.send_button.setEnabled(True)

    def handle_error(self, error):
        text = self.chat_display.toHtml()
        text = text.replace("<i>Thinking...</i>", "")
        self.chat_display.setHtml(text)

        self.chat_display.append(f"<b style='color:red;'>System:</b> {error}<br>")
        self.send_button.setEnabled(True)
