import os
import base64
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import Optional, List
import aiofiles
from datetime import datetime

# Импортируем наши сервисы и модели
from models.schemas import (
    TextAnalysisRequest, CompetitionAnalysis,
    ImageAnalysisRequest, ImageAnalysis,
    ParsingRequest, ParsingResult,
    HistoryResponse
)
from services.openai_service import openai_service
from services.history_service import history_service
from services.parsing_service import parsing_service
from config import config

# Создаём FastAPI приложение
app = FastAPI(
    title="AI Competition Monitor",
    description="Сервис для анализа конкурентов с помощью ИИ",
    version="1.0.0"
)

# Настраиваем CORS (чтобы фронтенд мог обращаться к API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене лучше указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Создаём папку для загрузок, если её нет
os.makedirs("data/uploads", exist_ok=True)

# ===== ГЛАВНАЯ СТРАНИЦА =====
@app.get("/", response_class=HTMLResponse)
async def root():
    """Главная страница с простым интерфейсом"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Competition Monitor</title>
        <meta charset="utf-8">
        <style>
            body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; background: #f5f5f5; }
            h1 { color: #333; }
            .card { background: white; border-radius: 8px; padding: 20px; margin: 20px 0; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            textarea, input[type=text] { width: 100%; padding: 10px; margin: 10px 0; border: 1px solid #ddd; border-radius: 4px; }
            button { background: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 4px; cursor: pointer; }
            button:hover { background: #0056b3; }
            .result { white-space: pre-wrap; background: #f8f9fa; padding: 15px; border-radius: 4px; margin-top: 20px; }
        </style>
    </head>
    <body>
        <h1>🤖 AI Competition Monitor</h1>
        
        <div class="card">
            <h2>Анализ текста</h2>
            <textarea id="text-input" rows="6" placeholder="Вставьте текст для анализа..."></textarea>
            <input type="text" id="competitor-name" placeholder="Название конкурента (необязательно)">
            <button onclick="analyzeText()">Анализировать текст</button>
            <div id="text-result" class="result"></div>
        </div>
        
        <div class="card">
            <h2>Анализ изображения</h2>
            <input type="file" id="image-input" accept="image/*">
            <input type="text" id="image-competitor" placeholder="Название конкурента (необязательно)">
            <button onclick="analyzeImage()">Анализировать изображение</button>
            <div id="image-result" class="result"></div>
        </div>
        
        <div class="card">
            <h2>Парсинг сайта</h2>
            <input type="text" id="url-input" placeholder="Введите URL сайта конкурента">
            <button onclick="parseWebsite()">Запустить парсинг</button>
            <div id="parse-result" class="result"></div>
        </div>
        
        <div class="card">
            <h2>История запросов</h2>
            <button onclick="loadHistory()">Показать историю</button>
            <button onclick="clearHistory()" style="background: #dc3545;">Очистить историю</button>
            <div id="history-result" class="result"></div>
        </div>
        
        <script>
            async function analyzeText() {
                const text = document.getElementById('text-input').value;
                const competitor = document.getElementById('competitor-name').value;
                
                const response = await fetch('/analyze/text', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({text: text, competitor_name: competitor})
                });
                
                const result = await response.json();
                document.getElementById('text-result').innerText = JSON.stringify(result, null, 2);
            }
            
            async function analyzeImage() {
                const file = document.getElementById('image-input').files[0];
                const competitor = document.getElementById('image-competitor').value;
                
                const reader = new FileReader();
                reader.onload = async function() {
                    const base64data = reader.result.split(',')[1];
                    
                    const response = await fetch('/analyze/image', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            image_data: base64data,
                            competitor_name: competitor
                        })
                    });
                    
                    const result = await response.json();
                    document.getElementById('image-result').innerText = JSON.stringify(result, null, 2);
                };
                reader.readAsDataURL(file);
            }
            
            async function parseWebsite() {
                const url = document.getElementById('url-input').value;
                
                const response = await fetch('/parse/demo', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({url: url})
                });
                
                const result = await response.json();
                document.getElementById('parse-result').innerText = JSON.stringify(result, null, 2);
            }
            
            async function loadHistory() {
                const response = await fetch('/history');
                const result = await response.json();
                document.getElementById('history-result').innerText = JSON.stringify(result, null, 2);
            }
            
            async function clearHistory() {
                await fetch('/history', {method: 'DELETE'});
                document.getElementById('history-result').innerText = 'История очищена';
            }
        </script>
    </body>
    </html>
    """

# ===== ЭНДПОИНТЫ ДЛЯ АНАЛИЗА =====

@app.post("/analyze/text", response_model=CompetitionAnalysis)
async def analyze_text(request: TextAnalysisRequest):
    """
    Анализирует текст конкурента
    """
    # Добавляем запрос пользователя в историю
    history_service.add_message("user", f"Анализ текста: {request.text[:100]}...")
    
    try:
        # Вызываем сервис OpenAI
        result = await openai_service.analyze_text(
            text=request.text,
            competitor_name=request.competitor_name or ""
        )
        
        # Добавляем ответ в историю
        history_service.add_message("assistant", f"Результат анализа: {result.summary}")
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/analyze/image", response_model=ImageAnalysis)
async def analyze_image(request: ImageAnalysisRequest):
    """
    Анализирует изображение (скриншот сайта, баннер)
    """
    history_service.add_message("user", f"Анализ изображения для {request.competitor_name or 'конкурента'}")
    
    try:
        # Определяем источник изображения
        image_source = request.image_data if request.image_data else request.image_url
        if not image_source:
            raise HTTPException(status_code=400, detail="Не указано изображение")
        
        result = await openai_service.analyze_image(
            image_data=image_source,
            competitor_name=request.competitor_name or ""
        )
        
        history_service.add_message("assistant", f"Анализ изображения: {result.description[:100]}...")
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/parse/demo", response_model=ParsingResult)
async def parse_demo(request: ParsingRequest):
    """
    Демо-парсинг сайта (для тестирования)
    """
    history_service.add_message("user", f"Парсинг сайта: {request.url}")
    
    try:
        # Запускаем парсинг
        result = await parsing_service.parse_website(
            url=request.url,
            take_screenshot=True
        )
        
        # Анализируем полученный контент с помощью OpenAI
        if result.paragraphs:
            analysis = await openai_service.analyze_parsed_content(
                title=result.title or "",
                h1_tags=result.h1_tags,
                paragraphs=result.paragraphs,
                url=request.url
            )
            
            # Добавляем анализ в результат
            result_dict = result.dict()
            result_dict['ai_analysis'] = analysis.dict()
            
            history_service.add_message("assistant", f"Парсинг завершён. Найдено {len(result.paragraphs)} параграфов")
            
            return ParsingResult(**result_dict)
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ===== ЭНДПОИНТЫ ДЛЯ ИСТОРИИ =====

@app.get("/history", response_model=HistoryResponse)
async def get_history(limit: Optional[int] = None):
    """
    Получить историю диалогов
    """
    messages = history_service.get_history(limit)
    return HistoryResponse(
        messages=messages,
        total=len(messages)
    )

@app.delete("/history")
async def clear_history():
    """
    Очистить историю диалогов
    """
    history_service.clear_history()
    return {"status": "ok", "message": "История очищена"}

# ===== ЭНДПОИНТ ДЛЯ ПРОВЕРКИ ЗДОРОВЬЯ =====

@app.get("/health")
async def health_check():
    """
    Проверка, что сервер работает
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "history_size": len(history_service.get_history())
    }

# ===== ЗАПУСК ПРИЛОЖЕНИЯ =====
if __name__ == "__main__":
    import uvicorn
    print("🚀 Запуск AI Competition Monitor...")
    print(f"📚 Загружено {len(history_service.get_history())} сообщений из истории")
    print(f"🔑 OpenAI ключ: {'✅ найден' if config.OPENAI_API_KEY else '❌ не найден'}")
    print(f"🌐 Сервер запустится на http://{config.HOST}:{config.PORT}")
    uvicorn.run(app, host=config.HOST, port=config.PORT)
    