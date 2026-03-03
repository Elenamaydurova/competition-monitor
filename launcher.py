import sys
import os
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QLabel
from PyQt6.QtCore import QProcess, Qt
from PyQt6.QtGui import QFont

class LauncherWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.server_process = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("AI Competition Monitor")
        self.setGeometry(300, 300, 400, 300)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        central_widget.setLayout(layout)
        
        title = QLabel("🤖 AI Competition Monitor")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        desc = QLabel("Анализатор конкурентов для онлайн-школ английского")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(desc)
        
        layout.addStretch()
        
        self.start_btn = QPushButton("🚀 Запустить сервер")
        self.start_btn.setFont(QFont("Arial", 12))
        self.start_btn.clicked.connect(self.start_server)
        layout.addWidget(self.start_btn)
        
        self.open_btn = QPushButton("🌐 Открыть в браузере")
        self.open_btn.setFont(QFont("Arial", 12))
        self.open_btn.clicked.connect(self.open_browser)
        self.open_btn.setEnabled(False)
        layout.addWidget(self.open_btn)
        
        self.status_label = QLabel("Статус: ⚪ Остановлен")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        
        layout.addStretch()
    
    def start_server(self):
        if self.server_process is None:
            self.server_process = QProcess()
            python_path = sys.executable
            self.server_process.start(python_path, ["main.py"])
            
            self.start_btn.setText("⏹️ Остановить сервер")
            self.open_btn.setEnabled(True)
            self.status_label.setText("Статус: 🟢 Запущен")
        else:
            self.server_process.terminate()
            self.server_process.waitForFinished(3000)
            self.server_process = None
            
            self.start_btn.setText("🚀 Запустить сервер")
            self.open_btn.setEnabled(False)
            self.status_label.setText("Статус: ⚪ Остановлен")
    
    def open_browser(self):
        import webbrowser
        webbrowser.open("http://127.0.0.1:8000")

def main():
    app = QApplication(sys.argv)
    window = LauncherWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
