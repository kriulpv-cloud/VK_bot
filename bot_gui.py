"""
GUI интерфейс для диалогового бота
Графический интерфейс для общения с ботом без VK API
"""

import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
from bot import WORK
import threading
import time

class BotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Диалоговый чат-бот - Применение методов ИИ")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Инициализация бота в отдельном потоке
        self.bot = None
        self.bot_ready = False
        self.current_mode = "chat"  # chat, recipes, films
        
        # Настройка стилей
        self.setup_styles()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Инициализация бота
        self.init_bot()
    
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
            text="🤖 Диалоговый чат-бот",
            font=('Arial', 16, 'bold'),
            bg='#075E54',
            fg='white'
        )
        title_label.pack(side=tk.LEFT, padx=20, pady=10)
        
        subtitle_label = tk.Label(
            header_frame,
            text="Применение методов искусственного интеллекта",
            font=('Arial', 10),
            bg='#075E54',
            fg='white'
        )
        subtitle_label.pack(side=tk.LEFT, padx=5, pady=10)
        
        # Статус бота
        self.status_label = tk.Label(
            header_frame,
            text="⏳ Инициализация...",
            font=('Arial', 10),
            bg='#075E54',
            fg='yellow'
        )
        self.status_label.pack(side=tk.RIGHT, padx=20, pady=10)
        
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
            command=lambda: self.switch_mode('chat')
        )
        self.btn_chat.pack(side=tk.LEFT, padx=10, pady=10)
        
        self.btn_recipes = tk.Button(
            mode_frame,
            text="🍳 Рецепты",
            font=('Arial', 11),
            bg='#E8E8E8',
            fg='black',
            relief=tk.FLAT,
            bd=2,
            padx=20,
            pady=5,
            command=lambda: self.switch_mode('recipes')
        )
        self.btn_recipes.pack(side=tk.LEFT, padx=10, pady=10)
        
        self.btn_films = tk.Button(
            mode_frame,
            text="🎬 Фильмы",
            font=('Arial', 11),
            bg='#E8E8E8',
            fg='black',
            relief=tk.FLAT,
            bd=2,
            padx=20,
            pady=5,
            command=lambda: self.switch_mode('films')
        )
        self.btn_films.pack(side=tk.LEFT, padx=10, pady=10)
        
        # Информация о режиме
        self.mode_info_label = tk.Label(
            mode_frame,
            text="Режим общения: задавайте любые вопросы",
            font=('Arial', 9, 'italic'),
            bg=self.colors['bg'],
            fg='#666666'
        )
        self.mode_info_label.pack(side=tk.LEFT, padx=20, pady=10)
        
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
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.chat_display.pack(fill=tk.BOTH, expand=True)
        
        # Настройка тегов для стилизации сообщений
        self.chat_display.tag_config('user', 
            background=self.colors['user_msg'],
            foreground=self.colors['text'],
            font=('Arial', 11),
            spacing1=5,
            spacing3=5,
            lmargin1=10,
            lmargin2=10,
            rmargin=10
        )
        
        self.chat_display.tag_config('bot',
            background=self.colors['bot_msg'],
            foreground=self.colors['text'],
            font=('Arial', 11),
            spacing1=5,
            spacing3=5,
            lmargin1=10,
            lmargin2=10,
            rmargin=10
        )
        
        self.chat_display.tag_config('system',
            foreground='#666666',
            font=('Arial', 9, 'italic'),
            justify='center'
        )
        
        # Панель ввода
        input_frame = tk.Frame(self.root, bg=self.colors['bg'], height=80)
        input_frame.pack(fill=tk.X, padx=10, pady=10)
        input_frame.pack_propagate(False)
        
        # Поле ввода
        self.input_field = tk.Text(
            input_frame,
            height=2,
            font=('Arial', 11),
            wrap=tk.WORD,
            relief=tk.SOLID,
            bd=1
        )
        self.input_field.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        self.input_field.bind('<Return>', self.send_message_event)
        self.input_field.bind('<Shift-Return>', lambda e: None)
        
        # Кнопка отправки
        self.send_button = tk.Button(
            input_frame,
            text="Отправить ➤",
            font=('Arial', 11, 'bold'),
            bg='#25D366',
            fg='white',
            relief=tk.FLAT,
            padx=20,
            pady=10,
            command=self.send_message,
            state=tk.DISABLED
        )
        self.send_button.pack(side=tk.RIGHT)
        
        # Футер
        footer_frame = tk.Frame(self.root, bg='#f0f0f0', height=30)
        footer_frame.pack(fill=tk.X)
        footer_frame.pack_propagate(False)
        
        footer_label = tk.Label(
            footer_frame,
            text="Бадальянц А.Р. | Филиал МГТУ в поселке Яблоновском, 2026",
            font=('Arial', 8),
            bg='#f0f0f0',
            fg='#666666'
        )
        footer_label.pack(pady=5)
    
    def init_bot(self):
        """Инициализация бота в отдельном потоке"""
        def init():
            try:
                self.add_system_message("⏳ Инициализация бота...")
                self.bot = WORK("demo_token", demo_mode=True)
                self.bot_ready = True
                
                self.root.after(0, self.on_bot_ready)
                
            except Exception as e:
                self.root.after(0, lambda: self.on_bot_error(str(e)))
        
        thread = threading.Thread(target=init, daemon=True)
        thread.start()
    
    def on_bot_ready(self):
        """Вызывается когда бот готов"""
        self.status_label.config(text="✅ Бот готов", fg='lightgreen')
        self.send_button.config(state=tk.NORMAL)
        
        self.add_system_message("✅ Бот успешно инициализирован!")
        self.add_system_message(f"📊 Загружено: {len(self.bot.recipes)} рецептов, {len(self.bot.films)} фильмов, {len(self.bot.mybot['intents'])} интентов")
        self.add_system_message("")
        
        self.add_bot_message(
            "Привет! Я диалоговый бот, обученный на методах искусственного интеллекта.\n\n"
            "Я умею:\n"
            "💬 Общаться на разные темы\n"
            "🍳 Подсказывать рецепты блюд\n"
            "🎬 Советовать фильмы по жанрам\n\n"
            "Выбери режим работы кнопками выше или просто начни общение!"
        )
        
        self.input_field.focus()
    
    def on_bot_error(self, error):
        """Вызывается при ошибке инициализации"""
        self.status_label.config(text="❌ Ошибка", fg='red')
        self.add_system_message(f"❌ Ошибка инициализации: {error}")
        messagebox.showerror("Ошибка", f"Не удалось инициализировать бота:\n{error}")
    
    def switch_mode(self, mode):
        """Переключение режима работы"""
        self.current_mode = mode
        
        # Обновление кнопок
        buttons = {
            'chat': self.btn_chat,
            'recipes': self.btn_recipes,
            'films': self.btn_films
        }
        
        for m, btn in buttons.items():
            if m == mode:
                btn.config(bg='#25D366', fg='white', relief=tk.RAISED, font=('Arial', 11, 'bold'))
            else:
                btn.config(bg='#E8E8E8', fg='black', relief=tk.FLAT, font=('Arial', 11))
        
        # Обновление информации о режиме
        mode_info = {
            'chat': "Режим общения: задавайте любые вопросы",
            'recipes': "Режим рецептов: напишите название блюда или RANDOM",
            'films': "Режим фильмов: напишите жанр (комедия, драма, ужасы, фантастика, боевик)"
        }
        
        self.mode_info_label.config(text=mode_info[mode])
        
        # Сообщение в чат
        mode_messages = {
            'chat': "💬 Переключено на режим общения. Давай поговорим!",
            'recipes': "🍳 Переключено на режим рецептов. Какое блюдо тебя интересует?",
            'films': "🎬 Переключено на режим фильмов. Какой жанр предпочитаешь?"
        }
        
        self.add_bot_message(mode_messages[mode])
        self.input_field.focus()
    
    def send_message_event(self, event):
        """Обработка нажатия Enter"""
        if event.state & 0x1:  # Shift+Enter
            return
        else:
            self.send_message()
            return 'break'
    
    def send_message(self):
        """Отправка сообщения"""
        if not self.bot_ready:
            messagebox.showwarning("Внимание", "Бот еще не готов. Подождите...")
            return
        
        message = self.input_field.get('1.0', tk.END).strip()
        
        if not message:
            return
        
        # Очистка поля ввода
        self.input_field.delete('1.0', tk.END)
        
        # Добавление сообщения пользователя
        self.add_user_message(message)
        
        # Обработка в отдельном потоке
        def process():
            try:
                response = self.get_bot_response(message)
                self.root.after(0, lambda: self.add_bot_message(response))
            except Exception as e:
                self.root.after(0, lambda: self.add_bot_message(f"❌ Ошибка: {str(e)}"))
        
        thread = threading.Thread(target=process, daemon=True)
        thread.start()
    
    def get_bot_response(self, message):
        """Получение ответа от бота"""
        message_lower = message.lower()
        
        if self.current_mode == 'chat':
            # Режим общения
            return self.bot.otvet(message)
        
        elif self.current_mode == 'recipes':
            # Режим рецептов
            if message_lower == 'random':
                import random
                recipe = random.choice(self.bot.recipes)
                return f"🍳 Случайный рецепт:\n\n{recipe}"
            else:
                # Поиск рецепта
                for recipe in self.bot.recipes:
                    if message_lower in recipe.lower():
                        return f"🍳 Найден рецепт:\n\n{recipe}"
                
                return "😕 К сожалению, я не нашел такой рецепт.\n\nПопробуй другое блюдо или напиши RANDOM для случайного рецепта."
        
        elif self.current_mode == 'films':
            # Режим фильмов
            found_films = []
            for film in self.bot.films:
                if message_lower in film.lower():
                    found_films.append(film)
            
            if found_films:
                import random
                film = random.choice(found_films)
                return f"🎬 Вот что я нашел:\n\n{film}"
            else:
                return "😕 Не нашел фильмов по этому запросу.\n\nПопробуй другой жанр: комедия, драма, ужасы, фантастика, боевик."
    
    def add_user_message(self, message):
        """Добавление сообщения пользователя"""
        self.chat_display.config(state=tk.NORMAL)
        
        self.chat_display.insert(tk.END, "\n")
        self.chat_display.insert(tk.END, f"👤 Вы:\n{message}\n", 'user')
        self.chat_display.insert(tk.END, "\n")
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def add_bot_message(self, message):
        """Добавление сообщения бота"""
        self.chat_display.config(state=tk.NORMAL)
        
        self.chat_display.insert(tk.END, f"🤖 Бот:\n{message}\n", 'bot')
        self.chat_display.insert(tk.END, "\n")
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)
    
    def add_system_message(self, message):
        """Добавление системного сообщения"""
        self.chat_display.config(state=tk.NORMAL)
        
        self.chat_display.insert(tk.END, f"{message}\n", 'system')
        
        self.chat_display.config(state=tk.DISABLED)
        self.chat_display.see(tk.END)


def main():
    root = tk.Tk()
    app = BotGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
