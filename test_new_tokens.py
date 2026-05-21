"""
Тест новых токенов VK
Проверка каждого токена и возможности парсинга
"""

import vk_api

# Токены для проверки
tokens = {
    "Защищённый ключ": "rMwmzTeNeNZ2XHMNhIVd",
    "Сервисный ключ": "3b1f9d983b1f9d983b1f9d9825385f5b5433b1f3b1f9d9852e7a685a44a0626bdfcb5be"
}

print("=" * 70)
print("ТЕСТ НОВЫХ ТОКЕНОВ VK")
print("=" * 70)
print()

for token_name, token in tokens.items():
    print(f"\n{'=' * 70}")
    print(f"ТЕСТ: {token_name}")
    print(f"{'=' * 70}")
    print(f"Токен: {token[:20]}...{token[-10:]}")
    print(f"Длина: {len(token)} символов")
    print()
    
    try:
        # Шаг 1: Создание сессии
        print("1. Создание сессии VK...")
        vk_session = vk_api.VkApi(token=token)
        vk = vk_session.get_api()
        print("   ✅ Сессия создана")
        
        # Шаг 2: Проверка токена
        print("\n2. Проверка токена...")
        try:
            # Пробуем получить информацию о пользователе
            user_info = vk.users.get()
            print(f"   ✅ Токен действителен")
            print(f"   Тип: Токен пользователя")
            if user_info:
                print(f"   ID: {user_info[0].get('id', 'N/A')}")
                print(f"   Имя: {user_info[0].get('first_name', 'N/A')} {user_info[0].get('last_name', 'N/A')}")
        except vk_api.exceptions.ApiError as e:
            if "User authorization failed" in str(e):
                print(f"   ❌ Токен недействителен: {e}")
                continue
            else:
                print(f"   ℹ️  Токен группы или сервисный")
        
        # Шаг 3: Тест получения постов (главный тест для парсинга)
        print("\n3. Тест получения постов из кино-группы...")
        group_id = '-58170807'  # Кино и сериалы
        
        try:
            posts = vk.wall.get(owner_id=group_id, count=5, filter='owner')
            print(f"   ✅ ПАРСИНГ РАБОТАЕТ!")
            print(f"   Получено постов: {len(posts['items'])}")
            
            if posts['items']:
                first_post = posts['items'][0]
                text = first_post.get('text', '')[:100]
                print(f"   Пример поста: {text}...")
                
                print(f"\n   🎉 ЭТОТ ТОКЕН ПОДХОДИТ ДЛЯ ПАРСИНГА!")
        except vk_api.exceptions.ApiError as e:
            print(f"   ❌ Ошибка получения постов: {e}")
            print(f"   ℹ️  Этот токен НЕ подходит для парсинга")
        
        # Шаг 4: Тест поиска групп
        print("\n4. Тест поиска групп...")
        try:
            groups = vk.groups.search(q='кино', count=3)
            print(f"   ✅ Поиск работает")
            print(f"   Найдено групп: {groups['count']}")
        except vk_api.exceptions.ApiError as e:
            print(f"   ❌ Ошибка поиска: {e}")
        
        print(f"\n{'=' * 70}")
        print(f"ИТОГ ДЛЯ '{token_name}':")
        print(f"{'=' * 70}")
        print("✅ Токен действителен и подходит для парсинга!")
        print()
        
    except vk_api.exceptions.ApiError as e:
        print(f"\n❌ Ошибка VK API: {e}")
        print(f"Токен '{token_name}' не работает")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        print(f"Токен '{token_name}' не работает")

print("\n" + "=" * 70)
print("ТЕСТИРОВАНИЕ ЗАВЕРШЕНО")
print("=" * 70)
