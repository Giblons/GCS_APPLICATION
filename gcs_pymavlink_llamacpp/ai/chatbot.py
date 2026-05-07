import os
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QLineEdit, QPushButton, QLabel, QHBoxLayout, QFileDialog, QMessageBox
from PyQt6.QtCore import QThread, pyqtSignal, Qt

class LlamaCppThread(QThread):
    response_received = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    model_loaded = pyqtSignal(bool)

    def __init__(self, model_path=None):
        super().__init__()
        self.model_path = model_path
        self.llm = None
        self.prompt = ""
        self.action = "load" # "load" or "generate"

    def set_prompt(self, prompt):
        self.prompt = prompt
        self.action = "generate"

    def run(self):
        try:
            if self.action == "load":
                # Only import here to avoid crashing the whole UI if not installed properly
                from llama_cpp import Llama
                self.llm = Llama(model_path=self.model_path, n_ctx=2048, verbose=False)
                self.model_loaded.emit(True)
            elif self.action == "generate":
                if not self.llm:
                    self.error_occurred.emit("Model not loaded yet.")
                    return

                output = self.llm(
                    f"Q: {self.prompt} A: ",
                    max_tokens=256,
                    stop=["Q:", "\n"],
                    echo=False
                )
                response = output['choices'][0]['text'].strip()
                self.response_received.emit(response)
        except Exception as e:
            self.error_occurred.emit(f"Error: {str(e)}")


class ChatbotWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.model_path = ""
        self.thread = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)

        title = QLabel("AI Assistant (llama.cpp)")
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
        self.input_field.setEnabled(False)

        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self.send_message)
        self.send_button.setEnabled(False)

        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.send_button)

        layout.addLayout(input_layout)

        # Config area
        config_layout = QHBoxLayout()
        self.load_button = QPushButton("Load .gguf Model")
        self.load_button.clicked.connect(self.load_model)

        self.status_label = QLabel("No model loaded")
        self.status_label.setStyleSheet("color: red;")

        config_layout.addWidget(self.load_button)
        config_layout.addWidget(self.status_label)
        config_layout.addStretch()

        layout.addLayout(config_layout)

        self.setLayout(layout)

    def load_model(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open Model File", "", "GGUF Files (*.gguf);;All Files (*)")
        if file_name:
            self.model_path = file_name
            self.status_label.setText("Loading model...")
            self.status_label.setStyleSheet("color: yellow;")
            self.load_button.setEnabled(False)

            self.thread = LlamaCppThread(self.model_path)
            self.thread.model_loaded.connect(self.on_model_loaded)
            self.thread.error_occurred.connect(self.handle_error)
            self.thread.start()

    def on_model_loaded(self, success):
        if success:
            self.status_label.setText("Model loaded")
            self.status_label.setStyleSheet("color: green;")
            self.input_field.setEnabled(True)
            self.send_button.setEnabled(True)
            self.chat_display.append("<i>Model loaded successfully. Ready to chat!</i><br>")
        self.load_button.setEnabled(True)

    def send_message(self):
        text = self.input_field.text().strip()
        if not text or not self.thread:
            return

        self.chat_display.append(f"<b>You:</b> {text}")
        self.input_field.clear()

        self.send_button.setEnabled(False)
        self.input_field.setEnabled(False)
        self.chat_display.append("<i>Thinking...</i>")

        self.thread.set_prompt(text)
        # Disconnect previous connections just in case
        try:
            self.thread.response_received.disconnect()
            self.thread.error_occurred.disconnect()
        except TypeError:
            pass

        self.thread.response_received.connect(self.handle_response)
        self.thread.error_occurred.connect(self.handle_error)
        self.thread.start()

    def handle_response(self, response):
        text = self.chat_display.toHtml()
        text = text.replace("<i>Thinking...</i>", "")
        self.chat_display.setHtml(text)

        self.chat_display.append(f"<b>AI:</b> {response}<br>")
        self.send_button.setEnabled(True)
        self.input_field.setEnabled(True)
        self.input_field.setFocus()

    def handle_error(self, error):
        text = self.chat_display.toHtml()
        text = text.replace("<i>Thinking...</i>", "")
        self.chat_display.setHtml(text)

        self.chat_display.append(f"<b style='color:red;'>System:</b> {error}<br>")
        self.send_button.setEnabled(True)
        self.input_field.setEnabled(True)
