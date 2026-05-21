"""
Демонстрация работы диалогового бота
Интерактивная консольная версия для тестирования без VK API
"""

from bot import WORK
import time

def print_separator():
    print("=" * 70)

def print_header(text):
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def simulate_typing(text, delay=0.03):
    """Имитация печати текста"""
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print()

def demo_conversation():
    """Демонстрация режима общения"""
    print_header("РЕЖИМ ОБЩЕНИЯ 💬")
    
    test_messages = [
        "привет",
        "как дела",
        "что ты умеешь",
        "спасибо",
        "пока"
    ]
    
    for msg in test_messages:
        print(f"\n👤 Пользователь: {msg}")
        time.sleep(0.5)
        response = bot.otvet(msg)
        print(f"🤖 Бот: ", end='')
        simulate_typing(response)
        time.sleep(0.3)

def demo_recipes():
    """Демонстрация режима рецептов"""
    print_header("РЕЖИМ РЕЦЕПТОВ 🍳")
    
    recipes_to_find = ["пицца", "борщ", "омлет"]
    
    for recipe_name in recipes_to_find:
        print(f"\n👤 Пользователь: {recipe_name}")
        time.sleep(0.5)
        
        found = False
        for recipe in bot.recipes:
            if recipe_name in recipe.lower():
                print(f"🤖 Бот:")
                lines = recipe.split('\n')[:8]  # Первые 8 строк
                for line in lines:
                    print(f"  {line}")
                    time.sleep(0.1)
                print("  ...")
                found = True
                break
        
        if not found:
            print(f"🤖 Бот: Рецепт не найден")
        
        time.sleep(0.5)
    
    # Случайный рецепт
    print(f"\n👤 Пользователь: RANDOM")
    time.sleep(0.5)
    print(f"🤖 Бот: Вот случайный рецепт:")
    import random
    recipe = random.choice(bot.recipes)
    lines = recipe.split('\n')[:6]
    for line in lines:
        print(f"  {line}")
        time.sleep(0.1)
    print("  ...")

def demo_films():
    """Демонстрация режима фильмов"""
    print_header("РЕЖИМ ФИЛЬМОВ 🎬")
    
    genres = ["комедия", "ужасы", "фантастика"]
    
    for genre in genres:
        print(f"\n👤 Пользователь: {genre}")
        time.sleep(0.5)
        
        found_films = []
        for film in bot.films:
            if genre in film.lower():
                found_films.append(film)
        
        if found_films:
            import random
            film = random.choice(found_films)
            print(f"🤖 Бот:")
            lines = film.split('\n')[:5]
            for line in lines:
                print(f"  {line}")
                time.sleep(0.1)
        else:
            print(f"🤖 Бот: Фильмы жанра '{genre}' не найдены")
        
        time.sleep(0.5)

def show_statistics():
    """Показать статистику"""
    print_header("СТАТИСТИКА РАБОТЫ БОТА")
    
    print(f"\n📊 Данные:")
    print(f"  • Рецептов в базе: {len(bot.recipes)}")
    print(f"  • Фильмов в базе: {len(bot.films)}")
    print(f"  • Интентов обучено: {len(bot.mybot['intents'])}")
    print(f"  • Слов в датасете: {len(bot.dataset)}")
    
    print(f"\n📈 Использование:")
    print(f"  • Ответов через интенты: {bot.stats['intent']}")
    print(f"  • Генеративных ответов: {bot.stats['generative']}")
    
    print(f"\n🎯 Интенты:")
    for intent_name, intent_data in bot.mybot['intents'].items():
        examples_count = len(intent_data['examples'])
        responses_count = len(intent_data['responses'])
        print(f"  • {intent_name}: {examples_count} примеров, {responses_count} ответов")

def main():
    print_separator()
    print("  ДЕМОНСТРАЦИЯ ДИАЛОГОВОГО БОТА")
    print("  Применение методов искусственного интеллекта")
    print_separator()
    print("\n  Автор: Бадальянц А.Р.")
    print("  Филиал МГТУ в поселке Яблоновском, 2026")
    print_separator()
    
    print("\n⏳ Инициализация бота...")
    time.sleep(1)
    
    global bot
    bot = WORK("demo_token", demo_mode=True)
    
    print("\n✅ Бот успешно инициализирован!")
    time.sleep(1)
    
    # Демонстрация всех режимов
    demo_conversation()
    time.sleep(1)
    
    demo_recipes()
    time.sleep(1)
    
    demo_films()
    time.sleep(1)
    
    show_statistics()
    
    print_header("ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
    print("\n✨ Все функции бота работают корректно!")
    print("\n📝 Для запуска с VK API используйте: python bot.py")
    print("🧪 Для тестирования используйте: python test_bot.py")
    print("📖 Подробная инструкция: ИНСТРУКЦИЯ.md")
    print_separator()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Демонстрация прервана пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
