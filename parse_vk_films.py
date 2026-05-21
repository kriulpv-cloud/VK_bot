"""
Скрипт для парсинга описаний фильмов из VK
Собирает посты из кино-сообществ и добавляет в базу бота
"""

import vk_api
import re
import time

# Популярные кино-сообщества VK
FILM_GROUPS = [
    '-58170807',   # Кино и сериалы
    '-36455846',   # Что посмотреть
    '-133586119',  # Фильмы и сериалы
    '-35615587',   # Кинопоиск
    '-62481395',   # Лучшие фильмы
    '-138993550',  # Топ фильмов
]

def clean_text(text):
    """Очистка текста от лишних символов"""
    # Удаление ссылок
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'vk\.com/\S+', '', text)
    text = re.sub(r'\[id\d+\|[^\]]+\]', '', text)
    text = re.sub(r'\[club\d+\|[^\]]+\]', '', text)
    
    # Удаление хештегов
    text = re.sub(r'#\S+', '', text)
    
    # Удаление множественных пробелов
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()

def extract_film_info(text):
    """Извлечение информации о фильме из текста"""
    lines = text.split('\n')
    
    film_info = {
        'title': '',
        'genre': '',
        'year': '',
        'description': ''
    }
    
    # Поиск названия (обычно в первых строках)
    for line in lines[:3]:
        line = line.strip()
        if len(line) > 5 and len(line) < 100:
            # Удаление эмодзи и спецсимволов
            clean_line = re.sub(r'[^\w\s\-\(\):]', '', line)
            if clean_line:
                film_info['title'] = clean_line
                break
    
    # Поиск года
    year_match = re.search(r'\b(19\d{2}|20\d{2})\b', text)
    if year_match:
        film_info['year'] = year_match.group(1)
    
    # Поиск жанра
    genres = ['комедия', 'драма', 'ужасы', 'триллер', 'фантастика', 
              'боевик', 'мелодрама', 'детектив', 'приключения', 'фэнтези',
              'криминал', 'семейный', 'мультфильм', 'документальный']
    
    text_lower = text.lower()
    found_genres = []
    for genre in genres:
        if genre in text_lower:
            found_genres.append(genre)
    
    if found_genres:
        film_info['genre'] = ', '.join(found_genres[:3])  # Максимум 3 жанра
    
    # Описание - весь текст, очищенный
    film_info['description'] = clean_text(text)
    
    return film_info

def parse_vk_films(token, max_posts_per_group=50):
    """Парсинг фильмов из VK групп"""
    print("=" * 70)
    print("ПАРСИНГ ФИЛЬМОВ ИЗ VK")
    print("=" * 70)
    
    try:
        vk_session = vk_api.VkApi(token=token)
        vk = vk_session.get_api()
        
        all_films = []
        
        for group_id in FILM_GROUPS:
            print(f"\n📁 Обработка группы {group_id}...")
            
            try:
                # Получение постов из группы
                posts = vk.wall.get(
                    owner_id=group_id,
                    count=max_posts_per_group,
                    filter='owner'
                )['items']
                
                print(f"   Найдено постов: {len(posts)}")
                
                for post in posts:
                    text = post.get('text', '')
                    
                    # Фильтрация: только посты с достаточным текстом
                    if len(text) > 100 and len(text) < 2000:
                        film_info = extract_film_info(text)
                        
                        # Проверка, что есть минимальная информация
                        if film_info['title'] and len(film_info['description']) > 50:
                            all_films.append(film_info)
                            print(f"   ✓ Добавлен: {film_info['title'][:50]}...")
                
                # Задержка между запросами
                time.sleep(0.5)
                
            except Exception as e:
                print(f"   ✗ Ошибка при обработке группы: {e}")
                continue
        
        print(f"\n✅ Всего собрано фильмов: {len(all_films)}")
        
        # Сохранение в файл
        if all_films:
            save_films(all_films)
        
        return all_films
        
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        return []

def save_films(films):
    """Сохранение фильмов в файл"""
    print("\n💾 Сохранение в файл...")
    
    # Чтение существующих фильмов
    existing_films = []
    try:
        with open('postandcom/films.txt', 'r', encoding='utf-8') as f:
            content = f.read()
            existing_films = content.split('!!!')
    except FileNotFoundError:
        pass
    
    # Добавление новых фильмов
    with open('postandcom/films_new.txt', 'w', encoding='utf-8') as f:
        # Сначала существующие
        for film in existing_films:
            if film.strip():
                f.write('!!!\n' + film.strip() + '\n\n')
        
        # Затем новые
        for film_info in films:
            f.write('!!!\n')
            
            if film_info['title']:
                f.write(f"Название: {film_info['title']}\n")
            
            if film_info['genre']:
                f.write(f"Жанр: {film_info['genre']}\n")
            
            if film_info['year']:
                f.write(f"Год: {film_info['year']}\n")
            
            if film_info['description']:
                # Ограничение длины описания
                desc = film_info['description'][:500]
                f.write(f"Описание: {desc}\n")
            
            f.write('\n')
    
    print(f"✅ Сохранено в файл: postandcom/films_new.txt")
    print(f"   Всего фильмов: {len(existing_films) + len(films)}")
    print("\n⚠️  Проверьте файл и замените films.txt на films_new.txt если всё ОК")

def main():
    print("=" * 70)
    print("СБОР ОПИСАНИЙ ФИЛЬМОВ ИЗ VK")
    print("=" * 70)
    print()
    print("Этот скрипт соберет описания фильмов из популярных кино-групп VK")
    print("и добавит их в базу данных бота.")
    print()
    print("Для работы нужен токен VK с правами на чтение сообществ.")
    print()
    
    # Способ 1: Токен сообщества
    print("СПОСОБ 1: Использовать токен сообщества (рекомендуется)")
    print("  1. Создайте сообщество VK")
    print("  2. Управление → Работа с API → Ключи доступа")
    print("  3. Создайте ключ с правами на чтение")
    print()
    
    # Способ 2: Токен пользователя
    print("СПОСОБ 2: Получить токен пользователя")
    print("  1. Откройте: https://vkhost.github.io/")
    print("  2. Нажмите 'Разрешить'")
    print("  3. Скопируйте токен из адресной строки")
    print()
    
    token = input("Введите токен VK: ").strip()
    
    if not token:
        print("\n❌ Токен не введен!")
        return
    
    print("\n🚀 Начинаем парсинг...")
    
    max_posts = input("\nСколько постов обработать из каждой группы? (по умолчанию 50): ").strip()
    max_posts = int(max_posts) if max_posts.isdigit() else 50
    
    films = parse_vk_films(token, max_posts)
    
    if films:
        print("\n" + "=" * 70)
        print("✅ ПАРСИНГ ЗАВЕРШЕН УСПЕШНО!")
        print("=" * 70)
        print(f"\nСобрано фильмов: {len(films)}")
        print("Файл сохранен: postandcom/films_new.txt")
        print("\nПроверьте файл и замените старый, если всё в порядке:")
        print("  1. Откройте postandcom/films_new.txt")
        print("  2. Проверьте качество данных")
        print("  3. Переименуйте films_new.txt → films.txt")
        print("  4. Перезапустите бота")
    else:
        print("\n❌ Не удалось собрать фильмы")
        print("Проверьте токен и права доступа")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Парсинг прерван пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()
