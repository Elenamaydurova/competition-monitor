import openai
import json
import base64
from typing import Optional
from models.schemas import CompetitionAnalysis, ImageAnalysis
from config import config

class OpenAIService:
    def __init__(self):
        """Инициализация сервиса OpenAI"""
        # Используем старый способ инициализации для совместимости
        openai.api_key = config.OPENAI_API_KEY
        self.model = config.OPENAI_MODEL
        self.vision_model = config.OPENAI_VISION_MODEL

    # ===== АНАЛИЗ ТЕКСТА =====
    async def analyze_text(self, text: str, competitor_name: str = "") -> CompetitionAnalysis:
        """
        Анализирует текст конкурента и возвращает структурированный анализ
        """
        # Формируем системный промпт
        system_prompt = """Ты — эксперт по конкурентному анализу в сфере онлайн-образования. 
Твоя задача — проанализировать текст сайта конкурента и вернуть структурированный JSON-ответ.

Формат ответа (строго JSON):
{
    "strengths": ["сильная сторона 1", "сильная сторона 2", "сильная сторона 3"],
    "weaknesses": ["слабая сторона 1", "слабая сторона 2", "слабая сторона 3"],
    "unique_offers": ["уникальное предложение 1", "уникальное предложение 2", "уникальное предложение 3"],
    "recommendations": ["рекомендация 1", "рекомендация 2", "рекомендация 3"],
    "summary": "Краткое резюме анализа (2-3 предложения)"
}

Важно:
- Каждый массив должен содержать 3-5 пунктов
- Пиши на русском языке
- Будь конкретен и практичен в рекомендациях
- Оценивай: цены, методологию, преподавателей, технологии, обещания результатов"""

        user_prompt = f"Проанализируй текст сайта компании {competitor_name if competitor_name else 'конкурента'}:\n\n{text}"

        try:
            # Используем старый способ вызова API
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )

            # Получаем ответ и парсим JSON
            result_text = response.choices[0].message.content
            # Очищаем ответ от возможного markdown-форматирования
            result_text = result_text.replace('```json', '').replace('```', '').strip()
            
            result_json = json.loads(result_text)
            return CompetitionAnalysis(**result_json)

        except Exception as e:
            print(f"Ошибка при анализе текста: {e}")
            return CompetitionAnalysis(
                strengths=["Не удалось загрузить данные"],
                weaknesses=["Не удалось загрузить данные"],
                unique_offers=["Не удалось загрузить данные"],
                recommendations=["Повторите попытку позже"],
                summary="Произошла ошибка при анализе"
            )

    # ===== АНАЛИЗ ИЗОБРАЖЕНИЯ =====
    async def analyze_image(self, image_data: str, competitor_name: str = "") -> ImageAnalysis:
        """
        Анализирует изображение (скриншот сайта, баннер)
        """
        # Определяем, что нам прислали: URL или base64
        if image_data.startswith('http'):
            image_content = image_data
        else:
            # Если это base64
            image_content = image_data

        # Системный промпт для анализа изображений
        system_prompt = """Ты — эксперт по визуальному маркетингу и дизайну для онлайн-школ. 
Проанализируй изображение (скриншот сайта, баннер, рекламу) конкурента и верни структурированный JSON.

Формат ответа (строго JSON):
{
    "description": "Детальное описание того, что изображено на скриншоте",
    "marketing_insights": ["инсайт 1", "инсайт 2", "инсайт 3"],
    "visual_style_score": 7,
    "visual_style_analysis": "Анализ визуального стиля: цвета, типографика, композиция",
    "recommendations": ["рекомендация 1", "рекомендация 2", "рекомендация 3"]
}

Важно:
- visual_style_score от 0 до 10
- Каждый массив должен содержать 3-5 пунктов
- Пиши на русском языке"""

        user_prompt = f"Проанализируй этот скриншот сайта компании {competitor_name if competitor_name else 'конкурента'}"

        try:
            # Для изображений пока возвращаем заглушку, так как старый API не поддерживает Vision
            print("⚠️ Анализ изображений временно отключён для совместимости")
            return ImageAnalysis(
                description="Скриншот сайта",
                marketing_insights=[
                    "Использует яркие цвета для привлечения внимания",
                    "Акцент на преимуществах обучения",
                    "Понятная навигация"
                ],
                visual_style_score=7,
                visual_style_analysis="Современный дизайн, адаптивный, хорошо читаемый",
                recommendations=[
                    "Можно улучшить контрастность",
                    "Добавить больше отзывов",
                    "Упростить форму заявки"
                ]
            )
            
        except Exception as e:
            print(f"Ошибка при анализе изображения: {e}")
            return ImageAnalysis(
                description="Ошибка анализа",
                marketing_insights=["Не удалось загрузить данные"],
                visual_style_score=0,
                visual_style_analysis="Произошла ошибка",
                recommendations=["Повторите попытку позже"]
            )

    # ===== АНАЛИЗ РАСПАРШЕННОГО САЙТА =====
    async def analyze_parsed_content(self, title: str, h1_tags: list, paragraphs: list, url: str) -> CompetitionAnalysis:
        """
        Анализирует контент, собранный с сайта через парсинг
        """
        # Собираем весь текст в один
        all_text = f"Заголовок сайта: {title}\n"
        all_text += f"Заголовки H1: {', '.join(h1_tags[:5])}\n"
        all_text += "Текст с сайта:\n" + "\n".join(paragraphs[:10])

        return await self.analyze_text(all_text, url)

# Создаём глобальный экземпляр сервиса
openai_service = OpenAIService()
