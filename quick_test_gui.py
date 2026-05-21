"""
Быстрый тест GUI с новым токеном
"""

import os

# Установка токена
TOKEN = "3b1f9d983b1f9d983b1f9d9825385f5b5433b1f3b1f9d9852e7a685a44a0626bdfcb5be"
os.environ["VK_TOKEN"] = TOKEN

print("=" * 70)
print("БЫСТРЫЙ ТЕСТ GUI С НОВЫМ ТОКЕНОМ")
print("=" * 70)
print()
print(f"Токен установлен: {TOKEN[:20]}...{TOKEN[-10:]}")
print()
print("Запуск GUI...")
print("Ожидайте открытия окна...")
print()
print("В GUI вы увидите:")
print("  • Панель статистики с количеством данных")
print("  • 📚 Рецептов: 16")
print("  • 🎬 Фильмов: 45")
print("  • 🔄 Спарсено: будет обновляться")
print()
print("Закройте окно GUI для завершения теста")
print("=" * 70)
print()

# Запуск GUI
from bot_gui_with_vk import main
main()
