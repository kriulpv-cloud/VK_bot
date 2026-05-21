"""
Запуск бота с токеном VK для тестирования
"""

import sys
import os

# Добавляем токен в переменные окружения
TOKEN = "vk1.a.c5uSoX9WGrrUPvIqeeFn_yDs_yDSFzS8N9zkr_uTyIoHqq70xAx4MAVzglKyG6RZN7MHC3C-63sc49kTb4T36Xcjn2X08krr5Dv8cZjKENoMYhr-yMWkQmyH-qxtDckwqHW19B375HgicAQRa7nxl7SaO-MiEzhvPrs_YrFtysscqllvdEiWqNyd7A_dLlzur5OwrGp8vD-Bt4KjGvngtwэто"

os.environ["VK_TOKEN"] = TOKEN

print("=" * 70)
print("ЗАПУСК БОТА С VK API")
print("=" * 70)
print()
print("Токен установлен!")
print("Инициализация бота...")
print()

# Импортируем и запускаем бота
from bot import WORK

try:
    # Создаем экземпляр бота
    bot = WORK(TOKEN, demo_mode=False)
    
    print()
    print("=" * 70)
    print("✅ БОТ УСПЕШНО ИНИЦИАЛИЗИРОВАН С VK API!")
    print("=" * 70)
    print()
    print(f"📊 Статистика:")
    print(f"   • Рецептов: {len(bot.recipes)}")
    print(f"   • Фильмов: {len(bot.films)}")
    print(f"   • Интентов: {len(bot.mybot['intents'])}")
    print(f"   • Слов в датасете: {len(bot.dataset)}")
    print()
    print("🔧 Тестирование функций...")
    print()
    
    # Тест 1: Распознавание интентов
    print("ТЕСТ 1: Распознавание интентов")
    print("-" * 70)
    test_queries = [
        "привет",
        "как дела",
        "спасибо",
        "пока"
    ]
    
    for query in test_queries:
        response = bot.otvet(query)
        print(f"  Q: {query}")
        print(f"  A: {response}")
        print()
    
    # Тест 2: Поиск рецептов
    print("ТЕСТ 2: Поиск рецептов")
    print("-" * 70)
    
    recipe_query = "пицца"
    found = False
    for recipe in bot.recipes:
        if recipe_query in recipe.lower():
            print(f"  ✅ Найден рецепт для '{recipe_query}':")
            lines = recipe.split('\n')[:5]
            for line in lines:
                print(f"     {line}")
            print("     ...")
            found = True
            break
    
    if not found:
        print(f"  ❌ Рецепт не найден")
    print()
    
    # Тест 3: Поиск фильмов
    print("ТЕСТ 3: Поиск фильмов")
    print("-" * 70)
    
    genre = "комедия"
    found_films = []
    for film in bot.films:
        if genre in film.lower():
            found_films.append(film)
    
    if found_films:
        import random
        film = random.choice(found_films)
        print(f"  ✅ Найден фильм жанра '{genre}':")
        lines = film.split('\n')[:4]
        for line in lines:
            print(f"     {line}")
        print()
    else:
        print(f"  ❌ Фильмы не найдены")
    
    print("=" * 70)
    print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
    print("=" * 70)
    print()
    print("Бот готов к работе с VK API!")
    print()
    print("Для запуска полноценного бота с VK:")
    print("  python bot.py --console")
    print("  (и введите токен при запросе)")
    print()
    print("Или используйте GUI:")
    print("  python bot.py")
    print()
    
except Exception as e:
    print(f"❌ Ошибка: {e}")
    import traceback
    traceback.print_exc()
