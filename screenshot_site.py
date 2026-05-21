"""
Скрипт для создания скриншота сайта.
Требует установки: pip install selenium webdriver-manager Pillow
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
import os

def take_screenshot(url: str, filename: str, width: int = 1280, height: int = 900):
    """Делает скриншот указанного сайта и сохраняет в папку проекта."""
    
    options = Options()
    options.add_argument("--headless")          # без открытия окна браузера
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"--window-size={width},{height}")
    options.add_argument("--lang=ru-RU")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )

    print(f"Открываю браузер и загружаю {url} ...")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    try:
        driver.get(url)
        time.sleep(3)  # ждём загрузки страницы

        # Путь для сохранения — папка проекта (рядом со скриптом)
        save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
        driver.save_screenshot(save_path)
        print(f"Скриншот сохранён: {save_path}")
    finally:
        driver.quit()


if __name__ == "__main__":
    take_screenshot(
        url="https://dzen.ru",
        filename="dzen_screenshot.png"
    )
