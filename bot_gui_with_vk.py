"""
GUI интерфейс для диалогового бота с VK API
Графический интерфейс с автоматическим парсингом VK
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
from bot import WORK
import threading
import time
import os
import random

class BotGUIWithVK:
    def __init__(self, root, vk_token=None):
        self.root = root
        self.root.title("Диалоговый чат-бот - Непрерывное обучение из VK")
        self.root.geometry("800x700")
        self.root.resizable(True, True)

        # Иконка приложения
        try:
            icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bot_icon.ico')
            self.root.iconbitmap(icon_path)
        except Exception:
            try:
                from PIL import ImageTk
                icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bot_icon.png')
                img = ImageTk.PhotoImage(file=icon_path)
                self.root.iconphoto(True, img)
            except Exception:
                pass
        
        # Инициализация бота в отдельном потоке
        self.bot = None
        self.bot_ready = False
        self.vk_token = vk_token or os.environ.get("VK_TOKEN")
        
        # Настройка стилей
        self.setup_styles()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Инициализация бота
        self.init_bot()
        
        # Запуск обновления статистики
        self.update_stats_display()
    
    def setup_styles(self):
        """Настройка стилей интерфейса"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Цветовая схема
        self.colors = {
            'bg': '#f0f0f0',
            'chat_bg': '#ffffff',
            'user_msg': '#DCF8C6',
            'bot_msg': '#E8E8E8',
            'button': '#25D366',
            'button_hover': '#128C7E',
            'text': '#000000'
        }
    
    def create_widgets(self):
        """Создание элементов интерфейса"""
        
        # Заголовок
        header_frame = tk.Frame(self.root, bg='#075E54', height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(
            header_frame,
            text="🤖 Диалоговый чат-бот с VK",
            font=('Arial', 16, 'bold'),
            bg='#075E54',
            fg='white'
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        subtitle_label = tk.Label(
            header_frame,
            text="Непрерывное обучение",
            font=('Arial', 10),
            bg='#075E54',
            fg='white'
        )
        subtitle_label.pack(side=tk.LEFT, padx=5, pady=10)
        
        # Статус бота
        self.status_label = tk.Label(
            header_frame,
            text="⏳ Инициализация...",
            font=('Arial', 10, 'bold'),
            bg='#075E54',
            fg='yellow'
        )
        self.status_label.pack(side=tk.RIGHT, padx=20, pady=10)
        
        # Панель статистики базы данных
        stats_frame = tk.Frame(self.root, bg='#E3F2FD', height=80)
        stats_frame.pack(fill=tk.X)
        stats_frame.pack_propagate(False)
        
        stats_title = tk.Label(
            stats_frame,
            text="📊 БАЗА ДАННЫХ",
            font=('Arial', 11, 'bold'),
            bg='#E3F2FD',
            fg='#1565C0'
        )
        stats_title.pack(pady=5)
        
        # Контейнер для статистики
        stats_container = tk.Frame(stats_frame, bg='#E3F2FD')
        stats_container.pack(fill=tk.X, padx=20)
        
        # Левая колонка
        left_stats = tk.Frame(stats_container, bg='#E3F2FD')
        left_stats.pack(side=tk.LEFT, expand=True)
        
        self.stats_recipes = tk.Label(
            left_stats,
            text="📚 Рецептов: 0",
            font=('Arial', 9),
            bg='#E3F2FD',
            fg='#424242'
        )
        self.stats_recipes.pack(anchor=tk.W)
        
        self.stats_films = tk.Label(
            left_stats,
            text="🎬 Фильмов: 0",
            font=('Arial', 9),
            bg='#E3F2FD',
            fg='#424242'
        )
        self.stats_films.pack(anchor=tk.W)
        
        # Средняя колонка
        middle_stats = tk.Frame(stats_container, bg='#E3F2FD')
        middle_stats.pack(side=tk.LEFT, expand=True)
        
        self.stats_intents = tk.Label(
            middle_stats,
            text="💬 Интентов: 0",
            font=('Arial', 9),
            bg='#E3F2FD',
            fg='#424242'
        )
        self.stats_intents.pack(anchor=tk.W)
        
        self.stats_words = tk.Label(
            middle_stats,
            text="📖 Слов: 0",
            font=('Arial', 9),
            bg='#E3F2FD',
            fg='#424242'
        )
        self.stats_words.pack(anchor=tk.W)
        
        # Правая колонка
        right_stats = tk.Frame(stats_container, bg='#E3F2FD')
        right_stats.pack(side=tk.LEFT, expand=True)
        
        self.stats_parsed = tk.Label(
            right_stats,
            text="🔄 Спарсено: 0",
            font=('Arial', 9),
            bg='#E3F2FD',
            fg='#424242'
        )
        self.stats_parsed.pack(anchor=tk.W)
        
        self.stats_learning = tk.Label(
            right_stats,
            text="⏰ Обучение: неактивно",
            font=('Arial', 9),
            bg='#E3F2FD',
            fg='#424242'
        )
        self.stats_learning.pack(anchor=tk.W)

        # Четвёртая колонка — персональное обучение
        personal_stats = tk.Frame(stats_container, bg='#E3F2FD')
        personal_stats.pack(side=tk.LEFT, expand=True)

        self.stats_users = tk.Label(
            personal_stats,
            text="👤 Пользователей: 0",
            font=('Arial', 9),
            bg='#E3F2FD',
            fg='#424242'
        )
        self.stats_users.pack(anchor=tk.W)

        self.stats_custom = tk.Label(
            personal_stats,
            text="🧠 Выучено пар: 0",
            font=('Arial', 9),
            bg='#E3F2FD',
            fg='#424242'
        )
        self.stats_custom.pack(anchor=tk.W)
        
        # Панель прогресса парсинга
        self.progress_frame = tk.Frame(self.root, bg='#FFF3CD', height=40)
        self.progress_frame.pack(fill=tk.X)
        self.progress_frame.pack_propagate(False)

        self.progress_label = tk.Label(
            self.progress_frame,
            text="",
            font=('Arial', 9),
            bg='#FFF3CD',
            fg='#856404'
        )
        self.progress_label.pack(pady=10)

        # Скрываем панель прогресса по умолчанию
        self.progress_frame.pack_forget()
        
        # Панель режимов
        mode_frame = tk.Frame(self.root, bg=self.colors['bg'], height=50)
        mode_frame.pack(fill=tk.X)
        mode_frame.pack_propagate(False)
        
        # Кнопки режимов
        self.btn_chat = tk.Button(
            mode_frame,
            text="💬 Общение",
            font=('Arial', 11, 'bold'),
            bg='#25D366',
            fg='white',
            relief=tk.RAISED,
            bd=2,
            padx=20,
            pady=5,
            command=lambda: self.switch_mode("chat")
        )
        self.btn_chat.pack(side=tk.LEFT, padx=10, pady=10)
        
        self.btn_recipes = tk.Button(
            mode_frame,
            text="🍳 Рецепты",
            font=('Arial', 11, 'bold'),
            bg='#E8E8E8',
            fg='black',
            relief=tk.FLAT,
            bd=2,
            padx=20,
            pady=5,
            command=lambda: self.switch_mode("recipes")
        )
        self.btn_recipes.pack(side=tk.LEFT, padx=10, pady=10)
        
        self.btn_films = tk.Button(
            mode_frame,
            text="🎬 Фильмы",
            font=('Arial', 11, 'bold'),
            bg='#E8E8E8',
            fg='black',
            relief=tk.FLAT,
            bd=2,
            padx=20,
            pady=5,
            command=lambda: self.switch_mode("films")
        )
        self.btn_films.pack(side=tk.LEFT, padx=10, pady=10)
        
        # Область чата
        chat_frame = tk.Frame(self.root, bg=self.colors['chat_bg'])
        chat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Текстовое поле для сообщений
        self.chat_display = scrolledtext.ScrolledText(
            chat_frame,
            wrap=tk.WORD,
            font=('Arial', 11),
            bg=self.colors['chat_bg'],
            state=tk.DISABLED,
            relief=tk.FLAT
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Настройка тегов для стилизации сообщений
        self.chat_display.tag_config('user', background=self.colors['user_msg'], 
                                     foreground=self.colors['text'], 
                                     lmargin1=10, lmargin2=10, rmargin=10,
                                     spacing1=5, spacing3=5, font=('Arial', 11))
        
        self.chat_display.tag_config('bot', background=self.colors['bot_msg'], 
                                     foreground=self.colors['text'],
                                     lmargin1=10, lmargin2=10, rmargin=10,
                                     spacing1=5, spacing3=5, font=('Arial', 11))
        
        # Панель ввода
        input_frame = tk.Frame(self.root, bg=self.colors['bg'])
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.input_field = tk.Entry(
            input_frame,
            font=('Arial', 12),
            relief=tk.SOLID,
            bd=1
        )
        self.input_field.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.input_field.bind('<Return>', lambda e: self.send_message())
        
        self.send_button = tk.Button(
            input_frame,
            text="Отправить",
            font=('Arial', 11, 'bold'),
            bg=self.colors['button'],
            fg='white',
            relief=tk.FLAT,
            padx=20,
            pady=5,
            command=self.send_message
        )
        self.send_button.pack(side=tk.RIGHT)
        
        # Привязка горячих клавиш
        self.root.bind('<Control-q>', lambda e: self.root.quit())
    
    def init_bot(self):
        """Инициализация бота в отдельном потоке с парсингом VK"""
        def init_thread():
            try:
                self.update_status("⏳ Подключение к VK...", "yellow")
                
                if self.vk_token:
                    # Создание бота с VK API, автоматическим парсингом и непрерывным обучением
                    self.show_progress("🔄 Инициализация бота с VK API...")
                    
                    # Перехват вывода парсинга
                    import sys
                    from io import StringIO
                    
                    old_stdout = sys.stdout
                    sys.stdout = StringIO()
                    
                    try:
                        self.bot = WORK(
                            self.vk_token, 
                            demo_mode=False, 
                            auto_parse=True,
                            continuous_learning=True  # Включаем непрерывное обучение
                        )
                    finally:
                        output = sys.stdout.getvalue()
                        sys.stdout = old_stdout
                        
                        # Показываем вывод парсинга
                        for line in output.split('\n'):
                            if line.strip():
                                self.show_progress(line.strip())
                                time.sleep(0.05)
                    
                    self.hide_progress()
                else:
                    # Создание бота в демо-режиме
                    self.show_progress("⏳ Инициализация бота (демо-режим)...")
                    self.bot = WORK("demo_token", demo_mode=True)
                    self.hide_progress()
                
                self.bot_ready = True
                self.update_status("✅ Бот готов к работе", "lightgreen")
                
                # Обновление статистики
                self.update_stats_display()
                
                # Приветственное сообщение
                stats = self.bot.get_stats()
                welcome_msg = "Привет! Я диалоговый бот с искусственным интеллектом.\n\n"

                if self.vk_token:
                    welcome_msg += (
                        f"✅ Подключен к VK API\n"
                        f"🔄 Непрерывное обучение активно!\n\n"
                        f"📊 База данных:\n"
                        f"   📚 Рецептов: {stats['recipes']}\n"
                        f"   🎬 Фильмов: {stats['films']}\n"
                        f"   💬 Интентов: {stats['intents']}\n"
                        f"   📖 Слов: {stats['dataset_words']}\n\n"
                    )

                welcome_msg += (
                    "Просто напиши мне что угодно!\n\n"
                    "Например:\n"
                    "• «рецепт пиццы» или «что приготовить» — найду рецепт\n"
                    "• «посоветуй фильм» или «новинки кино» — порекомендую фильм\n"
                    "• «кто такой Илон Маск» — найду в интернете\n"
                    "• Или просто поговорим!"
                )
                
                self.root.after(100, lambda: self.add_message(welcome_msg, "bot"))
                
            except Exception as e:
                self.bot_ready = False
                self.hide_progress()
                self.update_status(f"❌ Ошибка: {str(e)[:30]}", "red")
                messagebox.showerror("Ошибка", f"Не удалось инициализировать бота:\n{e}")
        
        thread = threading.Thread(target=init_thread, daemon=True)
        thread.start()
    
    def update_stats_display(self):
        """Обновление отображения статистики каждую секунду"""
        if self.bot and self.bot_ready:
            try:
                stats = self.bot.get_stats()
                
                self.stats_recipes.config(text=f"📚 Рецептов: {stats['recipes']}")
                self.stats_films.config(text=f"🎬 Фильмов: {stats['films']}")
                self.stats_intents.config(text=f"💬 Интентов: {stats['intents']}")
                self.stats_words.config(text=f"📖 Слов: {stats['dataset_words']}")
                
                if stats['total_parsed'] > 0:
                    self.stats_parsed.config(
                        text=f"🔄 Спарсено: {stats['total_parsed']} (🎬{stats['films_parsed']} 📚{stats['recipes_parsed']})"
                    )
                else:
                    self.stats_parsed.config(text="🔄 Спарсено: 0")
                
                if stats['parsing_active']:
                    if stats['last_update']:
                        self.stats_learning.config(
                            text=f"⏰ Обновлено: {stats['last_update']}",
                            fg='#2E7D32'
                        )
                    else:
                        self.stats_learning.config(
                            text="🔄 Обучение активно",
                            fg='#2E7D32'
                        )
                else:
                    self.stats_learning.config(
                        text="⏰ Обучение: неактивно",
                        fg='#424242'
                    )

                # Персональная статистика
                self.stats_users.config(text=f"👤 Пользователей: {stats.get('users', 0)}")
                custom = stats.get('custom_pairs', 0)
                color = '#2E7D32' if custom > 0 else '#424242'
                self.stats_custom.config(text=f"🧠 Выучено пар: {custom}", fg=color)

            except Exception:
                pass
        
        # Обновлять каждую секунду
        self.root.after(1000, self.update_stats_display)
    
    def show_progress(self, text):
        """Показать панель прогресса с текстом"""
        def update():
            self.progress_label.config(text=text)
            self.progress_frame.pack(after=self.root.winfo_children()[0], fill=tk.X)
            self.root.update()
        
        self.root.after(0, update)
    
    def hide_progress(self):
        """Скрыть панель прогресса"""
        def update():
            self.progress_frame.pack_forget()
        
        self.root.after(0, update)
    
    def update_status(self, text, color):
        """Обновление статуса бота"""
        def update():
            self.status_label.config(text=text, fg=color)
        
        self.root.after(0, update)
    
    def add_message(self, text, sender):
        """Добавление сообщения в чат"""
        self.chat_display.config(state=tk.NORMAL)
        
        # Добавление метки отправителя
        if sender == "user":
            self.chat_display.insert(tk.END, "Вы:\n", 'user')
            self.chat_display.insert(tk.END, text + "\n\n", 'user')
        else:
            self.chat_display.insert(tk.END, "Бот:\n", 'bot')
            self.chat_display.insert(tk.END, text + "\n\n", 'bot')
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def send_message(self):
        """Отправка сообщения боту"""
        if not self.bot_ready:
            messagebox.showwarning("Внимание", "Бот еще не готов. Подождите...")
            return

        message = self.input_field.get().strip()
        if not message:
            return

        self.input_field.delete(0, tk.END)
        self.add_message(message, "user")

        def process_message():
            try:
                response = self._handle(message)
                self.root.after(0, lambda: self.add_message(response, "bot"))
            except Exception as e:
                self.root.after(0, lambda: self.add_message(f"Ошибка: {e}", "bot"))

        threading.Thread(target=process_message, daemon=True).start()

    # ── Ключевые фразы для рецептов и фильмов ────────────────────────────────
    _RECIPE_TRIGGERS = {
        'рецепт', 'приготовить', 'приготовь', 'сготовить', 'сготовь',
        'что поесть', 'что покушать', 'что сварить', 'что испечь',
        'как приготовить', 'как сделать', 'блюдо', 'еда', 'кухня',
        'пицца', 'борщ', 'паста', 'омлет', 'блины', 'суп', 'салат',
        'торт', 'пирог', 'каша', 'котлеты', 'шашлык', 'роллы',
    }

    _FILM_TRIGGERS = {
        'фильм', 'кино', 'сериал', 'посмотреть', 'смотреть',
        'посоветуй фильм', 'что посмотреть', 'новинки кино',
        'новые фильмы', 'какой фильм', 'хороший фильм',
        'комедия', 'драма', 'ужасы', 'триллер', 'фантастика',
        'боевик', 'мелодрама', 'аниме', 'мультфильм',
    }

    _GLOBAL_TRIGGERS = {
        "новые фильмы":            "new_films",
        "покажи новые фильмы":     "new_films",
        "новинки фильмов":         "new_films",
        "новинки кино":            "new_films",
        "что нового в кино":       "new_films",
        "свежие фильмы":           "new_films",
        "последние фильмы":        "new_films",
        "что посмотреть сегодня":  "random_film",
        "что посмотреть":          "random_film",
        "посоветуй фильм":         "random_film",
        "какой фильм посмотреть":  "random_film",
        "выбери фильм":            "random_film",
        "хочу посмотреть фильм":   "random_film",
        "что приготовить сегодня": "random_recipe",
        "что приготовить":         "random_recipe",
        "посоветуй рецепт":        "random_recipe",
        "что поесть":              "random_recipe",
        "выбери рецепт":           "random_recipe",
        "хочу приготовить":        "random_recipe",
    }

    def _handle(self, message: str) -> str:
        """Единый обработчик — без режимов, бот сам определяет контекст."""
        msg_lower = message.strip().lower()

        # 1. «random» — случайный рецепт или фильм (50/50)
        if msg_lower == "random":
            if random.random() < 0.5 and self.bot.recipes:
                return "🍳 Случайный рецепт:\n\n" + random.choice(self.bot.recipes)
            elif self.bot.films:
                return "🎬 Случайный фильм:\n\n" + self._fmt_film(random.choice(self.bot.films))
            return self._handle_chat(message)

        # 2. Глобальные ключевые фразы
        for trigger, action in self._GLOBAL_TRIGGERS.items():
            if trigger in msg_lower:
                return self._run_action(action, msg_lower)

        # 3. Запрос рецепта по ключевым словам
        if any(t in msg_lower for t in self._RECIPE_TRIGGERS):
            result = self._handle_recipes(msg_lower)
            # Если рецепт не найден — идём в чат
            if "Не нашёл" not in result:
                return result

        # 4. Запрос фильма по ключевым словам
        if any(t in msg_lower for t in self._FILM_TRIGGERS):
            result = self._handle_films(msg_lower)
            if "Не нашёл" not in result:
                return result

        # 5. Общий чат
        return self._handle_chat(message)

    def _run_action(self, action: str, msg_lower: str) -> str:
        if action == "new_films":
            return self._get_new_films(5)
        if action == "random_film":
            return "🎬 " + self._fmt_film(random.choice(self.bot.films)) if self.bot.films else "Фильмов пока нет."
        if action == "random_recipe":
            return "🍳 " + random.choice(self.bot.recipes) if self.bot.recipes else "Рецептов пока нет."
        return "Не понял запрос."

    def _get_new_films(self, count: int = 5) -> str:
        import re as _re
        def extract_year(t):
            m = _re.search(r'\b(19\d{2}|20\d{2})\b', t)
            return int(m.group(1)) if m else 0
        top = sorted(self.bot.films, key=extract_year, reverse=True)[:count]
        if not top:
            return "Фильмов в базе пока нет."
        lines = [f"🎬 Топ-{count} новых фильмов:\n"]
        for i, film in enumerate(top, 1):
            preview = "\n".join(film.strip().splitlines()[:2])
            lines.append(f"{i}. {preview}")
        return "\n\n".join(lines)

    def _fmt_film(self, film_text: str) -> str:
        return film_text.strip()

    def _handle_films(self, msg_lower: str) -> str:
        import user_memory as um
        um.update_preference("gui_user", "film", msg_lower)
        found = [f for f in self.bot.films if msg_lower in f.lower()]
        if found:
            return "🎬 " + self._fmt_film(random.choice(found))
        return (
            "Не нашёл фильмов по этому запросу.\n"
            "Попробуй: комедия, драма, ужасы, фантастика, боевик"
        )

    def _handle_recipes(self, msg_lower: str) -> str:
        import user_memory as um
        um.update_preference("gui_user", "recipe", msg_lower)
        found = next((r for r in self.bot.recipes if msg_lower in r.lower()), None)
        if found:
            return "🍳 " + found
        # Ищем по отдельным словам запроса
        words = [w for w in msg_lower.split() if len(w) > 3]
        for word in words:
            found = next((r for r in self.bot.recipes if word in r.lower()), None)
            if found:
                return "🍳 " + found
        return (
            "Не нашёл такого рецепта.\n"
            "Попробуй: пицца, борщ, паста, омлет, блины, суп"
        )

    def _handle_chat(self, message: str) -> str:
        self.bot.learn_from_reply("gui_user", message)
        return self.bot.otvet(message, user_id="gui_user")


def main():
    root = tk.Tk()
    
    # Получение токена VK из переменной окружения
    vk_token = os.environ.get("VK_TOKEN")
    
    app = BotGUIWithVK(root, vk_token)
    root.mainloop()


if __name__ == "__main__":
    main()
