"""
Персональная память пользователей.
Хранит историю диалогов и профиль каждого пользователя отдельно.
"""

import json
import os
import datetime


MEMORY_DIR = "user_memory"


def _ensure_dir():
    os.makedirs(MEMORY_DIR, exist_ok=True)


def _path(user_id: str) -> str:
    _ensure_dir()
    # Безопасное имя файла
    safe = "".join(c for c in str(user_id) if c.isalnum() or c in "-_")
    return os.path.join(MEMORY_DIR, f"{safe}.json")


def load(user_id: str) -> dict:
    """Загрузить профиль пользователя."""
    p = _path(user_id)
    if os.path.exists(p):
        try:
            with open(p, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "user_id": str(user_id),
        "name": None,
        "created": datetime.datetime.now().isoformat(),
        "last_seen": None,
        "message_count": 0,
        "topics": {},          # тема -> сколько раз упоминал
        "preferences": {},     # жанр/блюдо -> счётчик
        "dialogs": [],         # последние 200 пар [вопрос, ответ]
        "custom_pairs": []     # пары, которым бот научился от этого юзера
    }


def save(user_id: str, profile: dict):
    """Сохранить профиль пользователя."""
    profile["last_seen"] = datetime.datetime.now().isoformat()
    p = _path(user_id)
    _ensure_dir()
    with open(p, "w", encoding="utf-8") as f:
        json.dump(profile, f, ensure_ascii=False, indent=2)


def add_dialog(user_id: str, question: str, answer: str):
    """Добавить пару вопрос-ответ в историю пользователя."""
    profile = load(user_id)
    profile["message_count"] += 1
    profile["dialogs"].append({
        "q": question,
        "a": answer,
        "ts": datetime.datetime.now().strftime("%H:%M:%S")
    })
    # Храним только последние 200 пар
    if len(profile["dialogs"]) > 200:
        profile["dialogs"] = profile["dialogs"][-200:]
    save(user_id, profile)


def learn_pair(user_id: str, question: str, answer: str):
    """
    Бот научился новой паре от этого пользователя.
    Сохраняем в его профиль и в общий файл диалогов.
    """
    profile = load(user_id)
    pair = {"q": question.lower().strip(), "a": answer.strip()}
    # Не дублируем
    existing = [p["q"] for p in profile["custom_pairs"]]
    if pair["q"] not in existing:
        profile["custom_pairs"].append(pair)
        save(user_id, profile)
        # Дописываем в общий датасет — только если это не результат поиска
        # (результаты поиска хранятся в custom_pairs, не в result.txt)
        try:
            if 'Нашёл в интернете' not in answer:
                answer_oneline = answer.strip().replace('\n', ' ')
                with open("mysms/result.txt", "a", encoding="utf-8") as f:
                    f.write(f"\n- {question.strip()}\n- {answer_oneline}\n")
        except Exception:
            pass


def update_preference(user_id: str, category: str, value: str):
    """Запомнить предпочтение пользователя (жанр, блюдо и т.д.)."""
    profile = load(user_id)
    key = f"{category}:{value.lower()}"
    profile["preferences"][key] = profile["preferences"].get(key, 0) + 1
    save(user_id, profile)


def get_top_preference(user_id: str, category: str) -> str | None:
    """Вернуть самое частое предпочтение пользователя в категории."""
    profile = load(user_id)
    best, best_count = None, 0
    prefix = f"{category}:"
    for key, count in profile["preferences"].items():
        if key.startswith(prefix) and count > best_count:
            best = key[len(prefix):]
            best_count = count
    return best


def set_name(user_id: str, name: str):
    """Запомнить имя пользователя."""
    profile = load(user_id)
    profile["name"] = name.strip()
    save(user_id, profile)


def get_name(user_id: str) -> str | None:
    """Получить имя пользователя."""
    return load(user_id).get("name")


def get_stats(user_id: str) -> dict:
    """Статистика пользователя."""
    profile = load(user_id)
    return {
        "name": profile.get("name"),
        "message_count": profile.get("message_count", 0),
        "custom_pairs": len(profile.get("custom_pairs", [])),
        "last_seen": profile.get("last_seen"),
        "top_film_genre": get_top_preference(user_id, "film"),
        "top_recipe": get_top_preference(user_id, "recipe"),
    }


def list_users() -> list:
    """Список всех пользователей."""
    _ensure_dir()
    users = []
    for fname in os.listdir(MEMORY_DIR):
        if fname.endswith(".json"):
            uid = fname[:-5]
            users.append(uid)
    return users
