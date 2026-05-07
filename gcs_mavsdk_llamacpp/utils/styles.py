# QSS Styles for the application

MAIN_STYLE = """
QMainWindow {
    background-color: #2b2b2b;
    color: #ffffff;
}
QWidget {
    background-color: #2b2b2b;
    color: #ffffff;
    font-family: Arial, sans-serif;
}
QTabWidget::pane {
    border: 1px solid #444;
}
QTabBar::tab {
    background: #3c3f41;
    color: white;
    padding: 10px 20px;
    border: 1px solid #444;
}
QTabBar::tab:selected {
    background: #4a4a4a;
    border-bottom-color: #4a4a4a;
}
QPushButton {
    background-color: #4a4a4a;
    border: 1px solid #555;
    padding: 5px 15px;
    color: white;
    border-radius: 3px;
}
QPushButton:hover {
    background-color: #555555;
}
QLineEdit, QTextEdit, QComboBox {
    background-color: #3c3f41;
    border: 1px solid #555;
    color: white;
    padding: 5px;
    border-radius: 3px;
}
QLabel {
    color: #ffffff;
}
QGroupBox {
    border: 1px solid #555;
    margin-top: 10px;
    padding-top: 10px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 3px 0 3px;
}
"""
