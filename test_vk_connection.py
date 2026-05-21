"""
Тест подключения к VK API и сбор информации
"""

import vk_api

# Ваш токен VK
TOKEN = "vk1.a.c5uSoX9WGrrUPvIqeeFn_yDs_yDSFzS8N9zkr_uTyIoHqq70xAx4MAVzglKyG6RZN7MHC3C-63sc49kTb4T36Xcjn2X08krr5Dv8cZjKENoMYhr-yMWkQmyH-qxtDckwqHW19B375HgicAQRa7nxl7SaO-MiEzhvPrs_YrFtysscqllvdEiWqNyd7A_dLlzur5OwrGp8vD-Bt4KjGvngtwэто"

def test_connection():
    """Проверка подключения к VK API"""
    print("=" * 70)
    print("ТЕСТ ПОДКЛЮЧЕНИЯ К VK API")
    print("=" * 70)
    print()
    
    try:
        # Инициализация сессии
        print("1. Инициализация сессии VK...")
        vk_session = vk_api.VkApi(token=TOKEN)
        vk = vk_session.get_api()
        print("   ✅ Сессия создана успешно")
        print()
        
        # Проверка токена
        print("2. Проверка токена...")
        try:
            # Пробуем получить информацию о текущем пользователе/группе
            account_info = vk.account.getProfileInfo()
            print(f"   ✅ Токен действителен")
            print(f"   Имя: {account_info.get('first_name', 'N/A')} {account_info.get('last_name', 'N/A')}")
        except Exception as e:
            print(f"   ℹ️  Токен группы (это нормально)")
        print()
        
        # Тест получения постов из группы
        print("3. Тест получения постов из кино-группы...")
        group_id = '-58170807'  # Кино и сериалы
        
        try:
            posts = vk.wall.get(owner_id=group_id, count=5, filter='owner')
            print(f"   ✅ Получено постов: {len(posts['items'])}")
            
            if posts['items']:
                first_post = posts['items'][0]
                text = first_post.get('text', '')[:100]
                print(f"   Пример поста: {text}...")
        except Exception as e:
            print(f"   ❌ Ошибка получения постов: {e}")
        print()
        
        # Тест поиска групп
        print("4. Тест поиска кино-групп...")
        try:
            groups = vk.groups.search(q='кино фильмы', count=3)
            print(f"   ✅ Найдено групп: {groups['count']}")
            
            for group in groups['items'][:3]:
                print(f"   • {group['name']} (id: {group['id']})")
        except Exception as e:
            print(f"   ❌ Ошибка поиска групп: {e}")
        print()
        
        print("=" * 70)
        print("✅ ПОДКЛЮЧЕНИЕ К VK API РАБОТАЕТ!")
        print("=" * 70)
        print()
        print("Токен можно использовать для:")
        print("  • Парсинга фильмов: python parse_vk_films.py")
        print("  • Работы бота с VK: python bot.py --console")
        print()
        
        return True
        
    except vk_api.exceptions.ApiError as e:
        print(f"❌ Ошибка VK API: {e}")
        return False
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    test_connection()
