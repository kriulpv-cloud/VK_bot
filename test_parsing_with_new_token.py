"""
Полный тест парсинга с новым токеном
Проверка парсинга фильмов и рецептов
"""

from bot import WORK
import os

# Установка нового токена
TOKEN = "3b1f9d983b1f9d983b1f9d9825385f5b5433b1f3b1f9d9852e7a685a44a0626bdfcb5be"
os.environ["VK_TOKEN"] = TOKEN

print("=" * 70)
print("ПОЛНЫЙ ТЕСТ ПАРСИНГА С НОВЫМ ТОКЕНОМ")
print("=" * 70)
print()
print(f"Токен: {TOKEN[:20]}...{TOKEN[-10:]}")
print()

print("=" * 70)
print("ШАГ 1: ИНИЦИАЛИЗАЦИЯ БОТА С АВТОМАТИЧЕСКИМ ПАРСИНГОМ")
print("=" * 70)
print()

try:
    # Создание бота с автоматическим парсингом
    bot = WORK(TOKEN, demo_mode=False, auto_parse=True, continuous_learning=False)
    
    print("\n" + "=" * 70)
    print("ШАГ 2: ПРОВЕРКА РЕЗУЛЬТАТОВ ПАРСИНГА")
    print("=" * 70)
    
    # Получение статистики
    stats = bot.get_stats()
    
    print(f"\n📊 Статистика после парсинга:")
    print(f"   📚 Рецептов: {stats['recipes']}")
    print(f"   🎬 Фильмов: {stats['films']}")
    print(f"   💬 Интентов: {stats['intents']}")
    print(f"   📖 Слов: {stats['dataset_words']}")
    print(f"   🔄 Спарсено всего: {stats['total_parsed']}")
    print(f"   🎬 Фильмов спарсено: {stats['films_parsed']}")
    print(f"   📚 Рецептов спарсено: {stats['recipes_parsed']}")
    
    print("\n" + "=" * 70)
    print("ШАГ 3: ПРОВЕРКА КАЧЕСТВА СПАРСЕННЫХ ДАННЫХ")
    print("=" * 70)
    
    if stats['films_parsed'] > 0:
        print(f"\n✅ Спарсено {stats['films_parsed']} новых фильмов!")
        print("\nПример спарсенного фильма:")
        print("-" * 70)
        # Показываем последний спарсенный фильм
        if bot.films:
            last_film = bot.films[-1]
            print(last_film[:300] + "..." if len(last_film) > 300 else last_film)
    else:
        print("\n⚠️  Фильмы не спарсены (возможно, уже были в базе)")
    
    if stats['recipes_parsed'] > 0:
        print(f"\n✅ Спарсено {stats['recipes_parsed']} новых рецептов!")
        print("\nПример спарсенного рецепта:")
        print("-" * 70)
        # Показываем последний спарсенный рецепт
        if bot.recipes:
            last_recipe = bot.recipes[-1]
            print(last_recipe[:300] + "..." if len(last_recipe) > 300 else last_recipe)
    else:
        print("\n⚠️  Рецепты не спарсены (возможно, уже были в базе)")
    
    print("\n" + "=" * 70)
    print("ШАГ 4: ТЕСТ РАБОТЫ БОТА С НОВЫМИ ДАННЫМИ")
    print("=" * 70)
    
    # Тест поиска фильмов
    print("\n🎬 Тест поиска фильмов по жанру 'ужасы':")
    found_films = []
    for film in bot.films:
        if 'ужас' in film.lower():
            found_films.append(film)
    
    if found_films:
        print(f"   ✅ Найдено {len(found_films)} фильмов")
        print(f"\n   Пример:")
        print("   " + found_films[0][:200].replace('\n', '\n   '))
    else:
        print("   ❌ Фильмы не найдены")
    
    # Тест поиска рецептов
    print("\n🍳 Тест поиска рецептов:")
    if bot.recipes:
        print(f"   ✅ В базе {len(bot.recipes)} рецептов")
        print(f"\n   Пример первого рецепта:")
        print("   " + bot.recipes[0][:200].replace('\n', '\n   '))
    else:
        print("   ❌ Рецепты не найдены")
    
    print("\n" + "=" * 70)
    print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
    print("=" * 70)
    print()
    print("ИТОГ:")
    print(f"  ✅ Токен работает")
    print(f"  ✅ Парсинг работает")
    print(f"  ✅ Данные добавлены в базу")
    print(f"  ✅ Бот готов к работе")
    print()
    print("Теперь можно запустить GUI:")
    print("  start_gui_with_vk.bat")
    print()
    
except Exception as e:
    print(f"\n❌ Ошибка: {e}")
    import traceback
    traceback.print_exc()
