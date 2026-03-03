from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

# === Схемы для анализа текста ===
class TextAnalysisRequest(BaseModel):
    """Запрос на анализ текста"""
    text: str
    competitor_name: Optional[str] = None

class CompetitionAnalysis(BaseModel):
    """Ответ с анализом конкурента (текст)"""
    strengths: List[str]
    weaknesses: List[str]
    unique_offers: List[str]
    recommendations: List[str]
    summary: str

# === Схемы для анализа изображений ===
class ImageAnalysisRequest(BaseModel):
    """Запрос на анализ изображения"""
    image_url: Optional[str] = None  # URL изображения
    image_data: Optional[str] = None  # или base64 данные
    competitor_name: Optional[str] = None

class ImageAnalysis(BaseModel):
    """Ответ с анализом изображения"""
    description: str
    marketing_insights: List[str]
    visual_style_score: int  # от 0 до 10
    visual_style_analysis: str
    recommendations: List[str]

# === Схемы для парсинга ===
class ParsingRequest(BaseModel):
    """Запрос на парсинг сайта"""
    url: str
    competitor_name: Optional[str] = None

class ParsingResult(BaseModel):
    """Результат парсинга"""
    url: str
    title: Optional[str] = None
    h1_tags: List[str] = []
    paragraphs: List[str] = []
    links: List[str] = []
    screenshots: List[str] = []
    timestamp: datetime = datetime.now()

# === Схемы для истории ===
class Message(BaseModel):
    """Одно сообщение в истории"""
    role: str  # "user" или "assistant"
    content: str
    timestamp: datetime = datetime.now()

class HistoryResponse(BaseModel):
    """Ответ с историей диалога"""
    messages: List[Message]
    total: int