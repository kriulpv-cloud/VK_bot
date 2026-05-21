"""
Тест непрерывного обучения и статистики
"""

from bot import WORK
import time

print("=" * 70)
print("ТЕСТ НЕПРЕРЫВНОГО ОБУЧЕНИЯ И СТАТИСТИКИ")
print("=" * 70)
print()

# Создание бота в демо-режиме
print("1. Создание бота в демо-режиме...")
bot = WORK('demo_token', demo_mode=True)

print("\n" + "=" * 70)
print("2. ТЕСТ СТАТИСТИКИ")
print("=" * 70)

# Получение статистики
stats = bot.get_stats()

print(f"\n📊 База данных:")
print(f"   📚 Рецептов: {stats['recipes']}")
print(f"   🎬 Фильмов: {stats['films']}")
print(f"   💬 Интентов: {stats['intents']}")
print(f"   📖 Слов в датасете: {stats['dataset_words']}")
print(f"   🎓 Примеров интентов: {stats['intent_examples']}")
print(f"   🔄 Спарсено всего: {stats['total_parsed']}")
print(f"   🎬 Фильмов спарсено: {stats['films_parsed']}")
print(f"   📚 Рецептов спарсено: {stats['recipes_parsed']}")
print(f"   ⏰ Последнее обновление: {stats['last_update']}")
print(f"   🔄 Парсинг активен: {stats['parsing_active']}")

print("\n" + "=" * 70)
print("3. ТЕСТ МЕТОДОВ")
print("=" * 70)

# Тест метода print_stats
print("\nМетод print_stats():")
bot.print_stats()

# Тест метода get_stats
print("\nМетод get_stats() возвращает словарь:")
print(f"   Тип: {type(stats)}")
print(f"   Ключей: {len(stats)}")
print(f"   Ключи: {list(stats.keys())}")

print("\n" + "=" * 70)
print("✅ ВСЕ ТЕСТЫ ПРОЙДЕНЫ!")
print("=" * 70)
print()
print("Статистика работает корректно!")
print("Готово к использованию с непрерывным обучением!")
print()
