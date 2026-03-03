"""
build.py – скрипт для сборки desktop-приложения
Запуск: python build.py (из активированного виртуального окружения)
"""

import os
import sys
import shutil
import subprocess

# Цвета для вывода (работают в PowerShell, если включена поддержка ANSI)
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
RESET = '\033[0m'

def print_step(message):
    print(f"{GREEN}➡️ {message}{RESET}")

def print_error(message):
    print(f"{RED}❌ {message}{RESET}")

def print_success(message):
    print(f"{GREEN}✅ {message}{RESET}")

def check_dependencies():
    """Проверка наличия PyInstaller и PyQt6, установка если нет"""
    print_step("Проверка зависимостей...")
    try:
        import PyInstaller
        print_success("PyInstaller найден")
    except ImportError:
        print_step("Установка PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print_success("PyInstaller установлен")

    try:
        import PyQt6
        print_success("PyQt6 найден")
    except ImportError:
        print_step("Установка PyQt6...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "PyQt6"])
        print_success("PyQt6 установлен")

def clean_old_builds():
    """Удаление старых папок dist, build и .spec файлов"""
    print_step("Очистка старых сборок...")
    for folder in ['dist', 'build']:
        if os.path.exists(folder):
            shutil.rmtree(folder)
            print_success(f"Удалена папка {folder}")
    for f in os.listdir('.'):
        if f.endswith('.spec'):
            os.remove(f)
            print_success(f"Удалён файл {f}")

def get_python_path():
    """
    Определяет путь к python.exe из активированного виртуального окружения.
    Возвращает строку с путём или None, если не удалось определить.
    """
    # Если мы внутри виртуального окружения, то sys.prefix указывает на него
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        # Мы внутри venv
        if os.name == 'nt':  # Windows
            python_exe = os.path.join(sys.prefix, 'Scripts', 'python.exe')
        else:
            python_exe = os.path.join(sys.prefix, 'bin', 'python')
        if os.path.exists(python_exe):
            return python_exe

    # Альтернативный способ: проверить переменную окружения VIRTUAL_ENV
    venv_path = os.environ.get('VIRTUAL_ENV')
    if venv_path:
        if os.name == 'nt':
            python_exe = os.path.join(venv_path, 'Scripts', 'python.exe')
        else:
            python_exe = os.path.join(venv_path, 'bin', 'python')
        if os.path.exists(python_exe):
            return python_exe

    # Если ничего не нашли, возвращаем None
    return None

def create_launcher(python_path):
    """
    Создаёт файл launcher.py с абсолютными путями к python.exe и main.py.
    """
    print_step("Создание лаунчера...")
    project_dir = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
    main_py_path = os.path.join(project_dir, 'main.py').replace('\\', '/')
    python_path_escaped = python_path.replace('\\', '/')

    launcher_code = f'''import sys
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
            # Используем переданный путь к python.exe
            python_exe = r"{python_path_escaped}"
            if not os.path.exists(python_exe):
                self.status_label.setText("❌ Ошибка: python.exe не найден!")
                return

            self.server_process = QProcess()
            self.server_process.readyReadStandardOutput.connect(self.handle_stdout)
            self.server_process.readyReadStandardError.connect(self.handle_stderr)
            self.server_process.finished.connect(self.process_finished)

            # Запускаем main.py
            self.server_process.start(python_exe, [r"{main_py_path}"])

            self.start_btn.setText("⏹️ Остановить сервер")
            self.open_btn.setEnabled(True)
            self.status_label.setText("Статус: 🟢 Запущен (подождите...)")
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

    def handle_stdout(self):
        data = self.server_process.readAllStandardOutput()
        stdout = bytes(data).decode("utf8")
        print(f"SERVER: {{stdout}}")
        if "Uvicorn running on" in stdout:
            self.status_label.setText("Статус: 🟢 Запущен (готов)")

    def handle_stderr(self):
        data = self.server_process.readAllStandardError()
        stderr = bytes(data).decode("utf8")
        print(f"SERVER ERROR: {{stderr}}")

    def process_finished(self):
        self.start_btn.setText("🚀 Запустить сервер")
        self.open_btn.setEnabled(False)
        self.status_label.setText("Статус: ⚪ Остановлен")

def main():
    app = QApplication(sys.argv)
    window = LauncherWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
'''
    with open('launcher.py', 'w', encoding='utf-8') as f:
        f.write(launcher_code)
    print_success("Лаунчер создан (launcher.py)")

def build_exe():
    """Сборка exe с помощью PyInstaller (без --windowed для отладки)"""
    print_step("Сборка EXE файла...")

    cmd = [
        'pyinstaller',
        '--name=CompetitionMonitor',
        '--onefile',
        # '--windowed',   # пока убираем, чтобы видеть консольные ошибки
        '--add-data=data;data',
        '--hidden-import=openai',
        '--hidden-import=selenium',
        '--hidden-import=uvicorn',
        '--hidden-import=fastapi',
        '--hidden-import=PyQt6',
        '--collect-all=openai',
        '--collect-all=fastapi',
        '--collect-all=selenium',
        'launcher.py'
    ]

    try:
        subprocess.check_call(cmd)
        print_success("EXE файл создан в папке dist")
        return True
    except Exception as e:
        print_error(f"Ошибка при сборке: {e}")
        return False

def main():
    print(f"{GREEN}{'='*60}{RESET}")
    print(f"{GREEN}🚀 СБОРКА DESKTOP-ПРИЛОЖЕНИЯ{RESET}")
    print(f"{GREEN}{'='*60}{RESET}")

    # 1. Проверка зависимостей
    check_dependencies()

    # 2. Очистка старых сборок
    clean_old_builds()

    # 3. Автоматическое определение пути к python.exe из venv
    python_path = get_python_path()
    if python_path is None:
        print_error("Не удалось определить путь к python.exe из виртуального окружения.")
        print("Убедитесь, что виртуальное окружение активировано, или укажите путь вручную.")
        # Можно запросить ввод
        user_path = input("Введите полный путь к python.exe (или нажмите Enter для выхода): ").strip()
        if user_path and os.path.exists(user_path):
            python_path = user_path
        else:
            print_error("Путь не указан или не существует. Выход.")
            return

    print_step(f"Используется python: {python_path}")

    # 4. Создание лаунчера
    create_launcher(python_path)

    # 5. Сборка exe
    if build_exe():
        print(f"\n{GREEN}✅ ГОТОВО!{RESET}")
        print(f"📦 Файл: {YELLOW}dist/CompetitionMonitor.exe{RESET}")
        print("\n👉 Запусти CompetitionMonitor.exe, нажми 'Запустить сервер', подожди 5-10 секунд, затем 'Открыть в браузере'.")
        print("   Если сервер не запускается, посмотри сообщения в консоли (мы временно отключили --windowed).")
        print("   Когда убедишься, что всё работает, можешь включить --windowed в build.py (убрать комментарий) и пересобрать.")
    else:
        print_error("Сборка не удалась. Проверь ошибки выше.")

if __name__ == "__main__":
    main()
    