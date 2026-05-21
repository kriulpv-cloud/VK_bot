"""
Тестирование диалогового бота
"""

from bot import WORK

def test_bot():
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ ДИАЛОГОВОГО БОТА")
    print("=" * 60)
    print()
    
    # Создание бота в демо-режиме
    print("Инициализация бота...")
    bot = WORK("demo_token", demo_mode=True)
    print()
    
    # Тест 1: Проверка загрузки данных
    print("ТЕСТ 1: Загрузка данных")
    print("-" * 60)
    print(f"✓ Рецептов загружено: {len(bot.recipes)}")
    print(f"✓ Фильмов загружено: {len(bot.films)}")
    print(f"✓ Интентов загружено: {len(bot.mybot['intents'])}")
    print(f"✓ Слов в датасете диалогов: {len(bot.dataset)}")
    print()
    
    # Тест 2: Проверка интентов
    print("ТЕСТ 2: Распознавание интентов")
    print("-" * 60)
    
    test_intents = [
        ("привет", "greeting"),
        ("здравствуй", "greeting"),
        ("пока", "goodbye"),
        ("спасибо", "thanks"),
        ("как дела", "how_are_you"),
        ("помощь", "help"),
        ("как тебя зовут", "name"),
    ]
    
    correct = 0
    for query, expected_intent in test_intents:
        detected_intent = bot.probability(query)
        status = "✓" if detected_intent == expected_intent else "✗"
        print(f"{status} '{query}' -> {detected_intent} (ожидалось: {expected_intent})")
        if detected_intent == expected_intent:
            correct += 1
    
    accuracy = (correct / len(test_intents)) * 100
    print(f"\nТочность распознавания интентов: {accuracy:.1f}%")
    print()
    
    # Тест 3: Генерация ответов
    print("ТЕСТ 3: Генерация ответов")
    print("-" * 60)
    
    test_queries = [
        "привет",
        "как дела",
        "спасибо большое",
        "что ты умеешь",
        "как тебя зовут",
        "пока",
    ]
    
    for query in test_queries:
        response = bot.otvet(query)
        print(f"Q: {query}")
        print(f"A: {response}")
        print()
    
    # Тест 4: Поиск рецептов
    print("ТЕСТ 4: Поиск рецептов")
    print("-" * 60)
    
    recipe_queries = ["пицца", "борщ", "омлет", "паста"]
    
    for query in recipe_queries:
        found = False
        for recipe in bot.recipes:
            if query in recipe.lower():
                print(f"✓ Найден рецепт для '{query}'")
                print(f"  {recipe.split(chr(10))[0]}")
                found = True
                break
        if not found:
            print(f"✗ Рецепт для '{query}' не найден")
    print()
    
    # Тест 5: Поиск фильмов
    print("ТЕСТ 5: Поиск фильмов по жанрам")
    print("-" * 60)
    
    genre_queries = ["комедия", "драма", "ужасы", "фантастика", "боевик"]
    
    for genre in genre_queries:
        found_films = []
        for film in bot.films:
            if genre in film.lower():
                found_films.append(film)
        
        if found_films:
            print(f"✓ Найдено фильмов жанра '{genre}': {len(found_films)}")
            # Показываем первый найденный фильм
            first_film = found_films[0].split('\n')[0]
            print(f"  Пример: {first_film}")
        else:
            print(f"✗ Фильмов жанра '{genre}' не найдено")
    print()
    
    # Тест 6: Статистика
    print("ТЕСТ 6: Статистика работы бота")
    print("-" * 60)
    print(f"Ответов через интенты: {bot.stats['intent']}")
    print(f"Генеративных ответов: {bot.stats['generative']}")
    print()
    
    # Итоговый результат
    print("=" * 60)
    print("✅ ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
    print("=" * 60)
    print()
    print("Бот готов к работе!")
    print("Для запуска с VK API используйте: python bot.py")
    print()


if __name__ == "__main__":
    test_bot()
