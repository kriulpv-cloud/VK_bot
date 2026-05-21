from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import os.path
import random
import nltk
import json
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from vk_api.longpoll import VkLongPoll, VkEventType
import vk_api
import re
import time
import sys
import threading

class WORK():
    extraction = None
    sizer = None
    dataset = {}
    chance = 0.15  # Порог уверенности классификатора
    stats = {"intent": 0, "generative": 0}
    
    # Группы VK для парсинга
    FILM_GROUPS = [
        '-58170807',   # Кино и сериалы
        '-36455846',   # Что посмотреть
        '-133586119',  # Фильмы и сериалы
    ]
    
    RECIPE_GROUPS = [
        '-106846791',  # prostye_recepty      — 8 рецептов из 10 постов
        '-224318454',  # vkusnaya_eda          — 8 рецептов из 10 постов
        '-36888803',   # recepty_s_foto        — 7 рецептов из 10 постов
        '-83271428',   # kulinarnye_sovety     — 5 рецептов из 10 постов
        '-119895',     # domashnie_recepty     — 4 рецепта из 10 постов
        '-48315600',   # recepty_blyud         — 2 рецепта из 10 постов
    ]
    
    def __init__(self, token, demo_mode=False, auto_parse=True, continuous_learning=False):
        super().__init__()
        
        # Инициализация VK API
        self.token = token
        self.demo_mode = demo_mode
        self.auto_parse = auto_parse
        self.continuous_learning = continuous_learning
        self.parsing_active = False
        self.parsing_thread = None
        self._pending_question = {}   # user_id -> последний неотвеченный вопрос
        self.learning_stats = {
            'total_parsed': 0,
            'films_parsed': 0,
            'recipes_parsed': 0,
            'last_update': None
        }
        
        if not demo_mode:
            # Отключаем проверку SSL — решает проблему с корпоративными/самоподписанными сертификатами
            import ssl
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            
            session_kwargs = {}
            try:
                import requests
                s = requests.Session()
                s.verify = False
                session_kwargs['session'] = s
            except Exception:
                pass
            
            self.vk_session = vk_api.VkApi(token=token, **session_kwargs)
            self.vk = self.vk_session.get_api()
            
            # Long Poll недоступен для сервисного токена — не пытаемся его запустить
            self.long_poll = None
        else:
            self.vk_session = None
            self.vk = None
            self.long_poll = None
        
        # Загрузка конфигурации бота
        with open("bot_corpus/mybot.json", encoding="utf-8") as file:
            self.mybot = json.load(file)
        
        # Загрузка рецептов
        self.recipes = self.load_recipes()
        
        # Загрузка фильмов
        self.films = self.load_films()
        
        # Автоматический парсинг VK при подключении
        if not demo_mode and auto_parse:
            print("\n" + "=" * 70)
            print("🔄 АВТОМАТИЧЕСКОЕ ОБУЧЕНИЕ ИЗ VK")
            print("=" * 70)
            self.parse_and_learn_from_vk()
        
        # Обучение бота
        self.datasetBot()
        self.datasetDialog()
        
        print("\n✅ Бот успешно инициализирован!")
        self.print_stats()
        
        # Запуск непрерывного обучения в фоновом режиме
        if not demo_mode and continuous_learning:
            self.start_continuous_learning()
    
    def print_stats(self):
        """Вывод статистики базы данных"""
        print(f"📊 СТАТИСТИКА БАЗЫ ДАННЫХ:")
        print(f"   📚 Рецептов: {len(self.recipes)}")
        print(f"   🎬 Фильмов: {len(self.films)}")
        print(f"   💬 Интентов: {len(self.mybot['intents'])}")
        print(f"   📖 Слов в датасете диалогов: {len(self.dataset)}")
        print(f"   🎓 Примеров интентов: {sum(len(intent['examples']) for intent in self.mybot['intents'].values())}")
        if self.learning_stats['total_parsed'] > 0:
            print(f"   🔄 Спарсено всего: {self.learning_stats['total_parsed']} (фильмов: {self.learning_stats['films_parsed']}, рецептов: {self.learning_stats['recipes_parsed']})")
            if self.learning_stats['last_update']:
                print(f"   ⏰ Последнее обновление: {self.learning_stats['last_update']}")
    
    def get_stats(self):
        """Получение статистики для GUI"""
        import user_memory as um
        users = um.list_users()
        total_custom = 0
        for uid in users:
            p = um.load(uid)
            total_custom += len(p.get("custom_pairs", []))
        return {
            'recipes': len(self.recipes),
            'films': len(self.films),
            'intents': len(self.mybot['intents']),
            'dataset_words': len(self.dataset),
            'intent_examples': sum(len(intent['examples']) for intent in self.mybot['intents'].values()),
            'total_parsed': self.learning_stats['total_parsed'],
            'films_parsed': self.learning_stats['films_parsed'],
            'recipes_parsed': self.learning_stats['recipes_parsed'],
            'last_update': self.learning_stats['last_update'],
            'parsing_active': self.parsing_active,
            'users': len(users),
            'custom_pairs': total_custom,
        }
    
    def start_continuous_learning(self):
        """Запуск непрерывного обучения в фоновом режиме"""
        print("\n🔄 Запуск непрерывного обучения в фоновом режиме...")
        print("   Бот будет автоматически парсить новые данные каждые 5 минут")
        
        self.parsing_active = True
        
        def continuous_parse():
            import datetime
            while self.parsing_active:
                try:
                    print(f"\n{'=' * 70}")
                    print(f"🔄 ФОНОВОЕ ОБУЧЕНИЕ - {datetime.datetime.now().strftime('%H:%M:%S')}")
                    print(f"{'=' * 70}")
                    
                    # Парсинг с меньшим количеством постов для фонового режима
                    new_films = self.parse_vk_films(max_posts_per_group=5)
                    new_recipes = self.parse_vk_recipes(max_posts_per_group=5)
                    
                    if new_films:
                        self.films.extend(new_films)
                        self.save_films_to_file(new_films)
                        self.learning_stats['films_parsed'] += len(new_films)
                        self.learning_stats['total_parsed'] += len(new_films)
                    
                    if new_recipes:
                        self.recipes.extend(new_recipes)
                        self.save_recipes_to_file(new_recipes)
                        self.learning_stats['recipes_parsed'] += len(new_recipes)
                        self.learning_stats['total_parsed'] += len(new_recipes)
                    
                    self.learning_stats['last_update'] = datetime.datetime.now().strftime('%H:%M:%S')
                    
                    print(f"\n📊 Обновленная статистика:")
                    self.print_stats()
                    
                    # Переобучение моделей с новыми данными
                    if new_films or new_recipes:
                        print("\n🧠 Переобучение моделей с новыми данными...")
                        self.datasetBot()
                        print("✅ Модели обновлены!")
                    
                    # Ожидание 5 минут перед следующим парсингом
                    print(f"\n⏰ Следующее обучение через 5 минут...")
                    time.sleep(300)  # 5 минут
                    
                except Exception as e:
                    print(f"\n⚠️  Ошибка в фоновом обучении: {e}")
                    time.sleep(60)  # Подождать минуту при ошибке
        
        self.parsing_thread = threading.Thread(target=continuous_parse, daemon=True)
        self.parsing_thread.start()
    
    def stop_continuous_learning(self):
        """Остановка непрерывного обучения"""
        print("\n⏹️  Остановка непрерывного обучения...")
        self.parsing_active = False
    
    def parse_and_learn_from_vk(self):
        """Автоматический парсинг VK и обучение на новых данных"""
        try:
            print("\n📡 Подключение к VK API...")
            
            # Парсинг фильмов
            print("\n🎬 Парсинг фильмов из VK групп...")
            new_films = self.parse_vk_films(max_posts_per_group=10)
            
            if new_films:
                print(f"✅ Найдено новых фильмов: {len(new_films)}")
                self.films.extend(new_films)
                self.save_films_to_file(new_films)
            else:
                print("ℹ️  Новые фильмы не найдены (возможно, нужен токен пользователя)")
            
            # Парсинг рецептов
            print("\n🍳 Парсинг рецептов из VK групп...")
            new_recipes = self.parse_vk_recipes(max_posts_per_group=10)
            
            if new_recipes:
                print(f"✅ Найдено новых рецептов: {len(new_recipes)}")
                self.recipes.extend(new_recipes)
                self.save_recipes_to_file(new_recipes)
            else:
                print("ℹ️  Новые рецепты не найдены (возможно, нужен токен пользователя)")
            
            print("\n✅ Автоматическое обучение завершено!")
            
        except Exception as e:
            print(f"\n⚠️  Ошибка при парсинге VK: {e}")
            print("ℹ️  Продолжаем работу с существующими данными...")
    
    def parse_vk_films(self, max_posts_per_group=10):
        """Парсинг фильмов из VK групп"""
        films = []
        
        for i, group_id in enumerate(self.FILM_GROUPS, 1):
            try:
                print(f"  [{i}/{len(self.FILM_GROUPS)}] Группа {group_id}...", end=" ")
                sys.stdout.flush()
                
                posts = self.vk.wall.get(
                    owner_id=group_id,
                    count=max_posts_per_group,
                    filter='owner'
                )['items']
                
                count = 0
                for post in posts:
                    text = post.get('text', '')
                    
                    if len(text) > 100 and len(text) < 2000:
                        film_info = self.extract_film_info(text)
                        
                        if film_info and len(film_info) > 50:
                            films.append(film_info)
                            count += 1
                
                print(f"✓ {count} фильмов")
                time.sleep(0.3)
                
            except vk_api.exceptions.ApiError as e:
                print(f"✗ Ошибка API")
            except Exception as e:
                print(f"✗ Ошибка")
        
        return films
    
    def parse_vk_recipes(self, max_posts_per_group=15):
        """Парсинг рецептов из проверенных VK групп"""
        recipes = []

        # Кулинарные ключевые слова — достаточно 1 совпадения
        # (группы уже проверены и публикуют рецепты)
        recipe_keywords = [
            'ингредиент', 'приготовлен', 'рецепт', 'варить', 'жарить',
            'запекать', 'смешать', 'добавить', 'нарезать', 'ст.л',
            'тесто', 'мука', 'яйц', 'молоко', 'масло', 'соль', 'сахар',
            'перец', 'чеснок', 'лук', 'морковь', 'картофель', 'духовк',
            'сковород', 'кастрюл', 'варим', 'жарим', 'режем', 'нарезаем',
            'минут', 'порци', 'подавать', 'украсить', 'посыпать',
            'кбжу', 'калори', 'белк', 'жир', 'углевод',
        ]

        for i, group_id in enumerate(self.RECIPE_GROUPS, 1):
            try:
                print(f"  [{i}/{len(self.RECIPE_GROUPS)}] Группа {group_id}...", end=" ")
                sys.stdout.flush()

                posts = self.vk.wall.get(
                    owner_id=group_id,
                    count=max_posts_per_group,
                    filter='owner'
                )['items']

                count = 0
                for post in posts:
                    text = post.get('text', '')

                    if len(text) > 60:
                        text_lower = text.lower()
                        hits = sum(1 for kw in recipe_keywords if kw in text_lower)
                        if hits >= 1:
                            recipe_text = self.clean_text(text)
                            if len(recipe_text) > 60:
                                recipes.append(recipe_text)
                                count += 1

                print(f"✓ {count} рецептов")
                time.sleep(0.3)

            except vk_api.exceptions.ApiError:
                print(f"✗ Ошибка API")
            except Exception:
                print(f"✗ Ошибка")

        return recipes
    
    def clean_text(self, text):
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
    
    def extract_film_info(self, text):
        """Извлечение информации о фильме из текста"""
        lines = text.split('\n')
        
        title = ''
        genre = ''
        year = ''
        
        # Поиск названия
        for line in lines[:3]:
            line = line.strip()
            if len(line) > 5 and len(line) < 100:
                clean_line = re.sub(r'[^\w\s\-\(\):]', '', line)
                if clean_line:
                    title = clean_line
                    break
        
        # Поиск года
        year_match = re.search(r'\b(19\d{2}|20\d{2})\b', text)
        if year_match:
            year = year_match.group(1)
        
        # Поиск жанра
        genres = ['комедия', 'драма', 'ужасы', 'триллер', 'фантастика', 
                  'боевик', 'мелодрама', 'детектив', 'приключения', 'фэнтези',
                  'криминал', 'семейный', 'мультфильм']
        
        text_lower = text.lower()
        found_genres = []
        for g in genres:
            if g in text_lower:
                found_genres.append(g)
        
        if found_genres:
            genre = ', '.join(found_genres[:2])
        
        # Формирование текста фильма
        description = self.clean_text(text)[:500]
        
        if title and description:
            result = f"Название: {title}\n"
            if genre:
                result += f"Жанр: {genre}\n"
            if year:
                result += f"Год: {year}\n"
            result += f"Описание: {description}"
            return result
        
        return None
    
    def save_films_to_file(self, new_films):
        """Сохранение новых фильмов в файл"""
        try:
            with open('postandcom/films.txt', 'a', encoding='utf-8') as f:
                for film in new_films:
                    f.write('\n!!!\n' + film + '\n')
            print("💾 Новые фильмы сохранены в файл")
        except Exception as e:
            print(f"⚠️  Ошибка сохранения фильмов: {e}")
    
    def save_recipes_to_file(self, new_recipes):
        """Сохранение новых рецептов в файл"""
        try:
            with open('postandcom/postandcom.txt', 'a', encoding='utf-8') as f:
                for recipe in new_recipes:
                    f.write('\n!!!\n' + recipe + '\n')
            print("💾 Новые рецепты сохранены в файл")
        except Exception as e:
            print(f"⚠️  Ошибка сохранения рецептов: {e}")
    
    def load_recipes(self):
        """Загрузка рецептов из файла"""
        recipes = []
        try:
            with open("postandcom/postandcom.txt", encoding="utf-8", errors='ignore') as f:
                content = f.read()
                recipe_blocks = content.split("!!!")
                for block in recipe_blocks:
                    block = block.strip()
                    if block:
                        recipes.append(block)
        except FileNotFoundError:
            print("Файл с рецептами не найден")
        return recipes
    
    def load_films(self):
        """Загрузка фильмов из файла"""
        films = []
        try:
            with open("postandcom/films.txt", encoding="utf-8", errors='ignore') as f:
                content = f.read()
                film_blocks = content.split("!!!")
                for block in film_blocks:
                    block = block.strip()
                    if block:
                        films.append(block)
        except FileNotFoundError:
            print("Файл с фильмами не найден")
        return films
    
    def sendmes(self, user_id, message, keyboard=None):
        """Отправка сообщения пользователю"""
        post = {
            "user_id": user_id,
            "message": message,
            "random_id": 0
        }
        
        if keyboard != None:
            post["keyboard"] = keyboard.get_keyboard()
        
        self.vk.messages.send(**post)
    
    def create_main_keyboard(self):
        """Создание основной клавиатуры"""
        keyboard = VkKeyboard()
        buttons = ["💬", "🍳", "🎬"]
        button_colors = [
            VkKeyboardColor.PRIMARY,
            VkKeyboardColor.POSITIVE,
            VkKeyboardColor.PRIMARY
        ]
        
        for btn, btn_color in zip(buttons, button_colors):
            keyboard.add_button(btn, btn_color)
        
        return keyboard
    
    def starting(self):
        """Основной цикл работы бота"""
        print("Бот запущен и ожидает сообщений...")
        
        for event in self.long_poll.listen():
            if event.type == VkEventType.MESSAGE_NEW and event.to_me:
                text = event.text.lower()
                user_id = event.user_id
                
                # Команда start
                if text == "start" or text == "начать":
                    keyboard = self.create_main_keyboard()
                    self.sendmes(
                        user_id,
                        "Привет! Я умею общаться, подсказывать рецепты и советовать фильмы. "
                        "Выбери раздел, который тебе интересен.\n\n"
                        "💬 - Общение\n"
                        "🍳 - Рецепты\n"
                        "🎬 - Фильмы",
                        keyboard
                    )
                
                # Режим общения
                elif text == "💬":
                    self.sendmes(user_id, "Общаться я люблю больше всего. Давай поговорим)")
                    self.commun()
                
                # Режим рецептов
                elif text == "🍳":
                    self.sendmes(
                        user_id,
                        "Я помогу тебе с приготовлением еды. Рецепт какого блюда тебе подсказать?\n"
                        "Напиши название блюда (например: пицца, борщ, омлет) или напиши RANDOM для случайного рецепта."
                    )
                    self.retsepty()
                
                # Режим фильмов
                elif text == "🎬":
                    self.sendmes(
                        user_id,
                        "Могу подсказать, какой фильм посмотреть. Какой жанр предпочитаешь?\n"
                        "(комедия, драма, ужасы, фантастика, боевик и т.д.)"
                    )
                    self.film()
                
                # Обычное общение
                else:
                    bot_response = self.otvet(event.text)
                    self.sendmes(user_id, bot_response)
                    print(f"Статистика: {self.stats}")
    
    def commun(self):
        """Режим общения"""
        for event in self.long_poll.listen():
            if event.type == VkEventType.MESSAGE_NEW and event.to_me and event.text:
                text = event.text.lower()
                
                if text == "🎬":
                    self.sendmes(
                        event.user_id,
                        "Могу подсказать, какой фильм посмотреть. Какой жанр предпочитаешь?"
                    )
                    self.film()
                
                elif text == "🍳":
                    self.sendmes(
                        event.user_id,
                        "Я помогу тебе с приготовлением еды. Рецепт какого блюда тебе подсказать?"
                    )
                    self.retsepty()
                
                else:
                    bot_response = self.otvet(event.text)
                    self.sendmes(event.user_id, bot_response)
                    print(f"Статистика: {self.stats}")
    
    def retsepty(self):
        """Режим рецептов"""
        for event in self.long_poll.listen():
            if event.type == VkEventType.MESSAGE_NEW and event.to_me and event.text:
                text = event.text.lower()
                
                if text == "💬":
                    self.sendmes(event.user_id, "Общаться я люблю больше всего. Давай поговорим)")
                    self.commun()
                
                elif text == "🎬":
                    self.sendmes(
                        event.user_id,
                        "Могу подсказать, какой фильм посмотреть. Какой жанр предпочитаешь?"
                    )
                    self.film()
                
                elif text == "random":
                    recipe = random.choice(self.recipes)
                    self.sendmes(event.user_id, f"Вот случайный рецепт:\n\n{recipe}")
                
                else:
                    # Поиск рецепта по названию
                    found = False
                    for recipe in self.recipes:
                        if text in recipe.lower():
                            self.sendmes(event.user_id, recipe)
                            found = True
                            break
                    
                    if not found:
                        self.sendmes(
                            event.user_id,
                            "К сожалению, я не нашел такой рецепт. Попробуй другое блюдо или напиши RANDOM."
                        )
    
    def film(self):
        """Режим фильмов"""
        for event in self.long_poll.listen():
            if event.type == VkEventType.MESSAGE_NEW and event.to_me and event.text:
                text = event.text.lower()
                
                if text == "💬":
                    self.sendmes(event.user_id, "Общаться я люблю больше всего. Давай поговорим)")
                    self.commun()
                
                elif text == "🍳":
                    self.sendmes(
                        event.user_id,
                        "Я помогу тебе с приготовлением еды. Рецепт какого блюда тебе подсказать?"
                    )
                    self.retsepty()
                
                else:
                    # Поиск фильма по жанру
                    found_films = []
                    for film in self.films:
                        if text in film.lower():
                            found_films.append(film)
                    
                    if found_films:
                        film = random.choice(found_films)
                        self.sendmes(event.user_id, f"Вот что я нашел:\n\n{film}")
                    else:
                        self.sendmes(
                            event.user_id,
                            "Не нашел фильмов по этому запросу. Попробуй другой жанр (комедия, драма, ужасы, фантастика)."
                        )
    
    def otvet(self, query: str, user_id: str = "gui"):
        """
        Генерация ответа на запрос.
        user_id — идентификатор пользователя для персональной памяти.
        """
        import user_memory as um

        # 1. Проверяем, не называет ли пользователь своё имя
        name_response = self._check_name_mention(query, user_id)
        if name_response:
            um.add_dialog(user_id, query, name_response)
            return name_response

        # 2. Сначала ищем в персональных парах этого пользователя
        personal = self._personal_answer(query, user_id)
        if personal:
            self.stats["generative"] += 1
            um.add_dialog(user_id, query, personal)
            return personal

        # 3. Классификация интента
        intent = self.probability(query)
        if intent:
            self.stats["intent"] += 1

            # Специальные интенты — возвращают реальные данные
            if intent == "show_new_films":
                return self._new_films_text(5)
            if intent == "random_film":
                return random.choice(self.films) if self.films else "Фильмов пока нет в базе."
            if intent == "random_recipe":
                return random.choice(self.recipes) if self.recipes else "Рецептов пока нет в базе."

            response = self.randomi(intent)
            # Персонализируем приветствие, если знаем имя
            if intent == "greeting":
                name = um.get_name(user_id)
                if name:
                    response = f"Привет, {name}! Как дела?"
            um.add_dialog(user_id, query, response)
            return response

        # 4. Генеративный ответ из общего датасета
        # Используем только если запрос достаточно похож (score < 0.3, не 0.4)
        response = self.answer(query, strict=True)
        if response:
            self.stats["generative"] += 1
            um.add_dialog(user_id, query, response)
            return response

        # 5. Не знаем ответа — ищем в интернете, потом запоминаем
        # Передаём оригинальный запрос (не стандартизированный) для точного поиска
        fallback = self._search_and_learn(query, user_id)
        um.add_dialog(user_id, query, fallback)
        self._pending_question[user_id] = query
        return fallback

    def _search_and_learn(self, query: str, user_id: str) -> str:
        """
        Поиск ответа в интернете:
        1. Wikipedia (прямой запрос по ключевым словам)
        2. Wikipedia (полнотекстовый поиск + сниппет)
        3. Яндекс Suggest (факты)
        4. DuckDuckGo Instant Answer
        """
        import urllib.request
        import urllib.parse
        import json as _json
        import re as _re

        answer = None
        source = ""

        # Извлекаем ключевые слова — убираем вопросительные слова
        # Сохраняем оригинальный регистр для точного поиска
        stop_words = {
            'что', 'такое', 'кто', 'такой', 'такая', 'как', 'где', 'когда',
            'почему', 'зачем', 'сколько', 'какой', 'какая', 'какие', 'это',
            'расскажи', 'про', 'о', 'об', 'мне', 'ты', 'я', 'он', 'она',
            'есть', 'ли', 'бывает', 'значит', 'означает', 'является',
        }
        # Разбиваем оригинальный запрос (не lower) чтобы сохранить регистр
        orig_words = query.split()
        keywords = [w for w in orig_words if w.lower() not in stop_words and len(w) > 2]
        search_term = ' '.join(keywords) if keywords else query

        # ── 1. Wikipedia: прямой запрос по ключевым словам ───────────────────
        for term in ([search_term] if search_term != query else []) + [query]:
            if answer:
                break
            try:
                # Для коротких запросов (1-2 слова) используем поиск, не прямой запрос
                if len(term.split()) <= 2:
                    raise ValueError("short — use search instead")
                q = urllib.parse.quote(term)
                url = f"https://ru.wikipedia.org/api/rest_v1/page/summary/{q}"
                req = urllib.request.Request(
                    url, headers={"User-Agent": "Mozilla/5.0 ChatBot/1.0"})
                with urllib.request.urlopen(req, timeout=5) as resp:
                    data = _json.loads(resp.read().decode())

                extract = data.get("extract", "").strip()
                title   = data.get("title", "").strip()

                if extract and len(extract) > 40:
                    for ent, ch in [("&#039;","'"),("&amp;","&"),
                                    ("&quot;",'"'),("&lt;","<"),("&gt;",">")]:
                        extract = extract.replace(ent, ch)
                    sentences = _re.split(r'(?<=[.!?])\s+', extract)
                    short = ' '.join(sentences[:2])
                    if len(short) > 450:
                        short = short[:450].rsplit(' ', 1)[0] + '...'
                    if title and title.lower() not in short.lower():
                        answer = f"{title} — {short}"
                    else:
                        answer = short
                    source = "Wikipedia"
            except Exception:
                pass

        # ── 2. Wikipedia: полнотекстовый поиск + загрузка статьи ─────────────
        if not answer:
            try:
                q = urllib.parse.quote(search_term)
                url = (
                    "https://ru.wikipedia.org/w/api.php"
                    f"?action=query&list=search&srsearch={q}"
                    "&format=json&utf8=1&srlimit=1&srprop=snippet"
                )
                req = urllib.request.Request(
                    url, headers={"User-Agent": "Mozilla/5.0 ChatBot/1.0"})
                with urllib.request.urlopen(req, timeout=5) as resp:
                    data = _json.loads(resp.read().decode())
                results = data.get("query", {}).get("search", [])
                if results:
                    title = results[0].get("title", "")
                    # Загружаем полную статью по найденному заголовку
                    t = urllib.parse.quote(title)
                    url2 = f"https://ru.wikipedia.org/api/rest_v1/page/summary/{t}"
                    req2 = urllib.request.Request(
                        url2, headers={"User-Agent": "Mozilla/5.0 ChatBot/1.0"})
                    with urllib.request.urlopen(req2, timeout=5) as resp2:
                        data2 = _json.loads(resp2.read().decode())
                    extract = data2.get("extract", "").strip()
                    if extract and len(extract) > 40:
                        for ent, ch in [("&#039;","'"),("&amp;","&"),("&quot;",'"')]:
                            extract = extract.replace(ent, ch)
                        sentences = _re.split(r'(?<=[.!?])\s+', extract)
                        short = ' '.join(sentences[:2])
                        if len(short) > 450:
                            short = short[:450].rsplit(' ', 1)[0] + '...'
                        if title and title.lower() not in short.lower():
                            answer = f"{title} — {short}"
                        else:
                            answer = short
                        source = "Wikipedia"
                    else:
                        snippet = results[0].get("snippet", "")
                        snippet = _re.sub(r'<[^>]+>', '', snippet).strip()
                        for ent, ch in [("&#039;","'"),("&amp;","&"),("&quot;",'"')]:
                            snippet = snippet.replace(ent, ch)
                        if snippet and len(snippet) > 30:
                            answer = f"{title}: {snippet}"
                            source = "Wikipedia"
            except Exception:
                pass

        # ── 3. Яндекс Suggest — факты ─────────────────────────────────────────
        if not answer:
            try:
                q = urllib.parse.quote(query)
                url = (
                    "https://suggest.yandex.ru/suggest-ya.cgi"
                    f"?part={q}&uil=ru&fact=1&v=4&lr=213"
                )
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=4) as resp:
                    raw = resp.read().decode("utf-8", errors="ignore")
                data = _json.loads(raw)
                if len(data) >= 4:
                    for fact in data[3].get("facts", []):
                        text = fact.get("text", "").strip()
                        if text and len(text) > 30:
                            answer = text[:400]
                            source = "Яндекс"
                            break
            except Exception:
                pass

        # ── 4. DuckDuckGo Instant Answer ──────────────────────────────────────
        if not answer:
            try:
                q = urllib.parse.quote(query)
                url = (
                    f"https://api.duckduckgo.com/?q={q}"
                    "&format=json&no_html=1&skip_disambig=1"
                )
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=4) as resp:
                    data = _json.loads(resp.read().decode())
                text = data.get("AbstractText", "").strip()
                if not text:
                    for t in data.get("RelatedTopics", []):
                        t_text = t.get("Text", "").strip()
                        if t_text and len(t_text) > 30:
                            text = t_text
                            break
                if text:
                    if len(text) > 400:
                        text = text[:400].rsplit(" ", 1)[0] + "..."
                    answer = text
                    source = "DuckDuckGo"
            except Exception:
                pass

        # ── Сохраняем и возвращаем ────────────────────────────────────────────
        if answer and len(answer) > 20:
            result = f"Нашёл в интернете ({source}):\n{answer}"
            import user_memory as um
            um.learn_pair(user_id, query, result)
            # НЕ добавляем в self.dataset — там хранятся только диалоги,
            # результаты поиска берутся из custom_pairs через _personal_answer
            return result

        return (
            "Эта тема мне пока незнакома, но я запомню твой вопрос "
            "и постараюсь научиться!\n"
            "Попробуй переформулировать или спроси что-нибудь другое."
        )

    def _new_films_text(self, count: int = 5) -> str:
        """Вернуть N фильмов с наибольшим годом выпуска."""
        def extract_year(film_text: str) -> int:
            m = re.search(r'\b(19\d{2}|20\d{2})\b', film_text)
            return int(m.group(1)) if m else 0

        sorted_films = sorted(self.films, key=extract_year, reverse=True)
        top = sorted_films[:count]
        if not top:
            return "Фильмов в базе пока нет."
        lines = [f"🎬 Топ-{count} новых фильмов:\n"]
        for i, film in enumerate(top, 1):
            preview = "\n".join(film.strip().splitlines()[:2])
            lines.append(f"{i}. {preview}")
        return "\n\n".join(lines)

    def learn_from_reply(self, user_id: str, user_reply: str):
        """
        Если предыдущий вопрос остался без хорошего ответа,
        следующее сообщение пользователя используем как обучающую пару.
        """
        import user_memory as um
        pending = self._pending_question.pop(user_id, None)
        if pending and len(user_reply.strip()) > 3:
            # Учимся: вопрос -> ответ пользователя
            um.learn_pair(user_id, pending, user_reply)
            # Добавляем в оперативный датасет без перезагрузки
            q_std = self.standart(pending)
            words = q_std.split()
            for word in words:
                if word not in self.dataset:
                    self.dataset[word] = []
                self.dataset[word].append([q_std, user_reply.strip()])

    def _check_name_mention(self, query: str, user_id: str):
        """Определяет, называет ли пользователь своё имя."""
        import user_memory as um
        q = query.lower().strip()
        # Стоп-слова — не имена
        NOT_NAMES = {
            'устал', 'злюсь', 'рад', 'дома', 'здесь', 'там', 'тут',
            'один', 'одна', 'занят', 'занята', 'готов', 'готова',
            'студент', 'школьник', 'программист', 'врач', 'учитель',
            'счастлив', 'счастлива', 'влюблён', 'влюблена', 'доволен',
            'нервничаю', 'боюсь', 'думаю', 'знаю', 'понимаю', 'хочу',
            'иду', 'еду', 'бегу', 'сижу', 'лежу', 'стою', 'работаю',
        }
        triggers = ["меня зовут ", "моё имя ", "мое имя "]
        for t in triggers:
            if q.startswith(t):
                candidate = query[len(t):].strip().split()[0] if query[len(t):].strip() else ""
                if 2 <= len(candidate) <= 20 and candidate.isalpha() and candidate.lower() not in NOT_NAMES:
                    um.set_name(user_id, candidate.capitalize())
                    return f"Приятно познакомиться, {candidate.capitalize()}! Чем могу помочь?"
        return None

    def _personal_answer(self, query: str, user_id: str):
        """Ищет ответ в персональных парах пользователя (из JSON-профиля)."""
        import user_memory as um
        profile = um.load(user_id)
        custom = profile.get("custom_pairs", [])
        if not custom:
            return None
        q_lower = query.lower().strip()
        best, best_score = None, 0.25  # строгий порог
        for pair in custom:
            # Сравниваем по нижнему регистру оригинала
            dist = nltk.edit_distance(pair["q"], q_lower)
            score = dist / max(len(pair["q"]), 1)
            if score < best_score:
                best = pair["a"]
                best_score = score
        return best
    
    def probability(self, request: str):
        """Определение намерения пользователя"""
        matter = self.sizer.predict_proba(self.extraction.transform([request]))[0]
        second = max(matter)
        
        if second > self.chance:
            plan = list(matter).index(second)
            plans = self.sizer.classes_[plan]
            return plans
        
        return None
    
    def randomi(self, intent: str):
        """Случайный ответ из интента"""
        phrases = self.mybot["intents"][intent]["responses"]
        return random.choice(phrases)
    
    def standart(self, query):
        """Стандартизация текста"""
        a = query.lower().strip()
        # Оставляем русские, латинские буквы, цифры, пробел и дефис
        allowed = set(" -0123456789"
                      "йцукенгшщзхъфывапролджэёячсмитьбюЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЁЯЧСМИТЬБЮ"
                      "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
        return "".join(c for c in a if c in allowed)
    
    def answer(self, query: str, strict: bool = False):
        """Генеративный ответ на основе диалогов"""
        phrase = self.standart(query)
        words = phrase.split(" ")

        mini_dataset = []
        for word in words:
            if word in self.dataset:
                mini_dataset += self.dataset[word]

        # Порог: strict=True — 0.25 (только близкие совпадения),
        #        strict=False — 0.4 (широкий поиск)
        threshold = 0.25 if strict else 0.4

        candidates = []
        for question, answer in mini_dataset:
            if abs(len(question) - len(query)) / max(len(question), 1) < threshold:
                distance = nltk.edit_distance(question, query)
                score = distance / max(len(question), 1)

                if score < threshold:
                    candidates.append([question, answer, score])

        if candidates:
            return min(candidates, key=lambda candidate: candidate[2])[1]

        return None
    
    def datasetBot(self):
        """Обучение на интентах"""
        fund = []
        y = []
        
        for intent, intent_data in self.mybot["intents"].items():
            for example in intent_data["examples"]:
                fund.append(example)
                y.append(intent)
        
        self.extraction = TfidfVectorizer(analyzer="char", ngram_range=(3, 4))
        x = self.extraction.fit_transform(fund)
        
        self.sizer = LogisticRegression(max_iter=1000)
        self.sizer.fit(x, y)
        
        print("Модель интентов обучена!")
    
    def datasetDialog(self):
        """Обучение на диалогах"""
        if not os.path.isfile("mysms/result.txt"):
            print("Файл с диалогами не найден")
            return

        with open("mysms/result.txt", encoding="utf-8", errors='ignore') as file:
            content = file.read()

        dialogues = content.strip().split("\n\n")
        questions = set()

        for dialogue in dialogues:
            phrases = [p.strip() for p in dialogue.strip().split("\n") if p.strip()][:2]

            if len(phrases) == 2:
                q_raw, a_raw = phrases
                # Убираем префикс "- " строго: только первые два символа если это "- "
                def strip_prefix(s):
                    if s.startswith('- '):
                        return s[2:]
                    if s.startswith('-'):
                        return s[1:]
                    return s

                question = self.standart(strip_prefix(q_raw))
                answer = strip_prefix(a_raw)

                if question and question not in questions:
                    questions.add(question)
                    words = question.split(" ")

                    for word in words:
                        if word not in self.dataset:
                            self.dataset[word] = []
                        self.dataset[word].append([question, answer])

        # Удаление слишком частых слов
        public = {w for w, v in self.dataset.items() if len(v) > 10000}
        for word in public:
            del self.dataset[word]

        print("Модель диалогов обучена!")


def launch_gui():
    """Запуск графического интерфейса с VK"""
    import tkinter as tk
    import os

    token = os.environ.get("VK_TOKEN",
        "3b1f9d983b1f9d983b1f9d9825385f5b5433b1f3b1f9d9852e7a685a44a0626bdfcb5be")

    try:
        from bot_gui_with_vk import BotGUIWithVK
        root = tk.Tk()
        app = BotGUIWithVK(root, vk_token=token)
        root.mainloop()
    except Exception as e:
        try:
            from tkinter import messagebox
            messagebox.showerror("Ошибка запуска", str(e))
        except Exception:
            pass
        raise


def main():
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == '--console':
        # ── Консольный режим ──────────────────────────────────────────────
        print("=" * 50)
        print("ДИАЛОГОВЫЙ БОТ - КОНСОЛЬНЫЙ РЕЖИМ")
        print("=" * 50)
        print()

        token = input("Введите токен VK (Enter = демо-режим): ").strip()

        if not token:
            print("\n⚠️  ДЕМО-РЕЖИМ")
            bot = WORK("demo_token", demo_mode=True)
            test_queries = ["привет", "как дела", "спасибо", "пока"]
            for q in test_queries:
                print(f"Q: {q}\nA: {bot.otvet(q)}\n")
            return

        try:
            bot = WORK(token)
            print("\n✅ Бот готов! Отправьте 'start' в VK.")
            bot.starting()
        except KeyboardInterrupt:
            print("\n⏹️  Бот остановлен.")
        except Exception as e:
            print(f"\n❌ Ошибка: {e}")
    else:
        # ── GUI режим (по умолчанию) ──────────────────────────────────────
        launch_gui()


if __name__ == "__main__":
    main()
