import json
import os
from datetime import datetime
from typing import List, Optional
from models.schemas import Message
from config import config

class HistoryService:
    def __init__(self):
        """Инициализация сервиса истории"""
        self.history_file = config.HISTORY_FILE_PATH
        self.max_messages = config.MAX_HISTORY_MESSAGES
        self.messages: List[Message] = []
        self._load_history()

    def _load_history(self):
        """Загружает историю из файла при запуске"""
        try:
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Преобразуем словари обратно в объекты Message
                    self.messages = [Message(**msg) for msg in data]
                    print(f"📚 Загружено {len(self.messages)} сообщений из истории")
        except Exception as e:
            print(f"⚠️ Ошибка при загрузке истории: {e}")
            self.messages = []

    def _save_history(self):
        """Сохраняет историю в файл"""
        try:
            # Преобразуем Message в словари для JSON
            data = [msg.dict() for msg in self.messages]
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            print(f"⚠️ Ошибка при сохранении истории: {e}")

    def add_message(self, role: str, content: str):
        """
        Добавляет новое сообщение в историю
        
        Args:
            role: "user" или "assistant"
            content: текст сообщения
        """
        message = Message(role=role, content=content)
        self.messages.append(message)
        
        # Ограничиваем размер истории
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages:]
        
        # Сохраняем в файл
        self._save_history()
        print(f"💾 Добавлено сообщение от {role}")

    def get_history(self, limit: Optional[int] = None) -> List[Message]:
        """
        Возвращает историю сообщений
        
        Args:
            limit: максимальное количество последних сообщений
        
        Returns:
            Список сообщений
        """
        if limit:
            return self.messages[-limit:]
        return self.messages

    def get_messages_for_context(self, limit: int = 10) -> List[dict]:
        """
        Возвращает историю в формате для OpenAI (role/content)
        
        Args:
            limit: количество последних сообщений для контекста
        
        Returns:
            Список словарей с role и content
        """
        messages = self.messages[-limit:]
        return [
            {"role": msg.role, "content": msg.content}
            for msg in messages
        ]

    def clear_history(self):
        """Очищает всю историю"""
        self.messages = []
        self._save_history()
        print("🧹 История очищена")

    def get_stats(self) -> dict:
        """
        Возвращает статистику по истории
        
        Returns:
            Словарь со статистикой
        """
        user_messages = sum(1 for msg in self.messages if msg.role == "user")
        assistant_messages = sum(1 for msg in self.messages if msg.role == "assistant")
        
        return {
            "total_messages": len(self.messages),
            "user_messages": user_messages,
            "assistant_messages": assistant_messages,
            "first_message": self.messages[0].timestamp if self.messages else None,
            "last_message": self.messages[-1].timestamp if self.messages else None
        }

# Создаём глобальный экземпляр сервиса истории
history_service = HistoryService()
