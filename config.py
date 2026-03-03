import os
from dotenv import load_dotenv

# Загружаем переменные из .env файла
load_dotenv()

class Config:
    # OpenAI settings
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENAI_MODEL = "gpt-4-turbo-preview"  # или "gpt-3.5-turbo" для экономии
    OPENAI_VISION_MODEL = "gpt-4-vision-preview"
    
    # История сообщений
    MAX_HISTORY_MESSAGES = int(os.getenv("MAX_HISTORY_MESSAGES", 50))
    HISTORY_FILE_PATH = os.getenv("HISTORY_FILE_PATH", "history.json")
    
    # Сервер
    HOST = "127.0.0.1"
    PORT = 8000
    
    # Проверка наличия ключа
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY не найден в .env файле!")

config = Config()