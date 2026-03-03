import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from datetime import datetime
from typing import List, Optional
from models.schemas import ParsingResult
import base64

class ParsingService:
    def __init__(self, headless: bool = True):
        """
        Инициализация сервиса парсинга
        
        Args:
            headless: если True, браузер не будет показываться (работает в фоне)
        """
        self.headless = headless
        self.driver = None
        self.screenshots_folder = "data/screenshots"
        
        # Создаём папку для скриншотов, если её нет
        os.makedirs(self.screenshots_folder, exist_ok=True)

    def _setup_driver(self):
        """Настраивает и запускает Chrome драйвер"""
        options = Options()
        
        if self.headless:
            options.add_argument("--headless=new")  # Новый режим headless
        
        # Полезные настройки для избежания обнаружения
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Автоматически скачивает подходящую версию ChromeDriver
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        
        # Исполняем скрипт, чтобы скрыть факт автоматизации
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    def _take_screenshot(self, url: str) -> str:
        """
        Делает скриншот страницы и сохраняет его
        
        Returns:
            Путь к сохранённому скриншоту
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # Очищаем URL от спецсимволов для имени файла
        clean_url = url.replace('https://', '').replace('http://', '').replace('/', '_').replace('.', '_')
        filename = f"{clean_url}_{timestamp}.png"
        filepath = os.path.join(self.screenshots_folder, filename)
        
        # Делаем скриншот всей страницы
        self.driver.save_screenshot(filepath)
        print(f"📸 Скриншот сохранён: {filepath}")
        
        return filepath

    def _extract_text_content(self) -> tuple:
        """
        Извлекает текстовый контент со страницы
        
        Returns:
            (title, h1_tags, paragraphs)
        """
        # Заголовок страницы
        title = self.driver.title
        
        # Все заголовки H1
        h1_tags = []
        h1_elements = self.driver.find_elements(By.TAG_NAME, "h1")
        for h1 in h1_elements[:5]:  # Берём первые 5
            if h1.text.strip():
                h1_tags.append(h1.text.strip())
        
        # Все параграфы
        paragraphs = []
        p_elements = self.driver.find_elements(By.TAG_NAME, "p")
        for p in p_elements[:20]:  # Берём первые 20
            if p.text.strip():
                paragraphs.append(p.text.strip())
        
        return title, h1_tags, paragraphs

    async def parse_website(self, url: str, take_screenshot: bool = True) -> ParsingResult:
        """
        Парсит сайт по указанному URL
        
        Args:
            url: адрес сайта для парсинга
            take_screenshot: делать ли скриншот
        
        Returns:
            ParsingResult с собранными данными
        """
        try:
            print(f"🌐 Начинаем парсинг: {url}")
            
            # Запускаем браузер
            self._setup_driver()
            
            # Переходим по URL
            self.driver.get(url)
            
            # Ждём загрузки страницы
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Даём дополнительное время для загрузки динамического контента
            time.sleep(3)
            
            # Извлекаем текстовый контент
            title, h1_tags, paragraphs = self._extract_text_content()
            
            # Собираем все ссылки
            links = []
            link_elements = self.driver.find_elements(By.TAG_NAME, "a")
            for link in link_elements[:50]:  # Берём первые 50 ссылок
                href = link.get_attribute("href")
                if href and href.startswith("http"):
                    links.append(href)
            
            # Делаем скриншот
            screenshots = []
            if take_screenshot:
                screenshot_path = self._take_screenshot(url)
                screenshots.append(screenshot_path)
            
            # Создаём результат
            result = ParsingResult(
                url=url,
                title=title,
                h1_tags=h1_tags,
                paragraphs=paragraphs,
                links=links[:20],  # Ограничиваем количество ссылок
                screenshots=screenshots,
                timestamp=datetime.now()
            )
            
            print(f"✅ Парсинг завершён: найдено {len(paragraphs)} параграфов, {len(h1_tags)} H1")
            return result
            
        except Exception as e:
            print(f"❌ Ошибка при парсинге {url}: {e}")
            # Возвращаем результат с ошибкой
            return ParsingResult(
                url=url,
                title="Ошибка парсинга",
                h1_tags=[],
                paragraphs=[f"Ошибка: {str(e)}"],
                links=[],
                screenshots=[],
                timestamp=datetime.now()
            )
        finally:
            # Всегда закрываем браузер
            if self.driver:
                self.driver.quit()
                print("🚪 Браузер закрыт")

    async def parse_multiple(self, urls: List[str]) -> List[ParsingResult]:
        """
        Парсит несколько сайтов последовательно
        
        Args:
            urls: список URL для парсинга
        """
        results = []
        for url in urls:
            result = await self.parse_website(url)
            results.append(result)
            # Пауза между запросами, чтобы не нагружать сайты
            time.sleep(5)
        return results

# Создаём глобальный экземпляр сервиса парсинга
parsing_service = ParsingService(headless=True)  # True = браузер не видно, False = видно