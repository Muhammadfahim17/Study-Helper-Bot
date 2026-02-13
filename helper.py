import json
import csv
import os
import re
from datetime import datetime
from typing import List, Dict, Any
from datetime import datetime  # Добавьте эту строку в начало файла, если её нет


DATA_DIR = "data"

# Создаем папку data если её нет
os.makedirs(DATA_DIR, exist_ok=True)

# ========== РАБОТА С JSON ==========

def load_json(filename: str, default: Any = None) -> Any:
    """Загрузка данных из JSON файла"""
    path = os.path.join(DATA_DIR, filename)
    
    if default is None:
        default = [] if filename.endswith('.json') else {}
    
    if not os.path.exists(path):
        save_json(filename, default)
        return default
    
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:  # Если файл пустой
                return default
            return json.loads(content)
    except (json.JSONDecodeError, FileNotFoundError):
        return default

def save_json(filename: str, data: Any) -> None:
    """Сохранение данных в JSON файл"""
    path = os.path.join(DATA_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# ========== РАБОТА С ПОЛЬЗОВАТЕЛЯМИ ==========

def init_users_csv():
    """Инициализация CSV файла"""
    path = os.path.join(DATA_DIR, "users.csv")
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8", newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['user_id', 'username', 'first_name', 'joined_date'])

def add_user(user_id: int, username: str = "", first_name: str = "") -> bool:
    """Добавление нового пользователя"""
    init_users_csv()
    path = os.path.join(DATA_DIR, "users.csv")
    
    # Проверяем есть ли уже такой пользователь
    users = get_all_users()
    for user in users:
        if str(user['user_id']) == str(user_id):
            return False
    
    # Добавляем нового пользователя
    with open(path, "a", encoding="utf-8", newline='') as f:
        writer = csv.writer(f)
        writer.writerow([user_id, username or "", first_name or "", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
    return True

def get_all_users() -> List[Dict]:
    """Получение всех пользователей"""
    users = []
    path = os.path.join(DATA_DIR, "users.csv")
    
    if not os.path.exists(path):
        return users
    
    try:
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                users.append(row)
    except Exception as e:
        print(f"Ошибка чтения users.csv: {e}")
    
    return users

def get_user_ids() -> List[int]:
    """Получение списка ID всех пользователей"""
    users = get_all_users()
    return [int(user['user_id']) for user in users if user['user_id'].isdigit()]

def count_users() -> int:
    """Количество пользователей"""
    return len(get_all_users())

# ========== РАБОТА СО СПОНСОРАМИ ==========

def get_sponsors() -> List[Dict]:
    """Получение списка спонсоров"""
    data = load_json("sponsors.json", {"sponsors": []})
    if isinstance(data, dict):
        return data.get("sponsors", [])
    return []

def save_sponsors(sponsors: List[Dict]) -> None:
    """Сохранение списка спонсоров"""
    save_json("sponsors.json", {"sponsors": sponsors})

def add_sponsor(name: str, url: str) -> bool:
    """Добавление нового спонсора"""
    if not is_valid_telegram_url(url):
        return False
    
    sponsors = get_sponsors()
    
    # Проверяем нет ли уже такого спонсора
    for s in sponsors:
        if s['url'] == url or s['name'].lower() == name.lower():
            return False
    
    sponsors.append({
        'name': name,
        'url': format_sponsor_url(url),
        'added_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    
    save_sponsors(sponsors)
    return True

def remove_sponsor_by_name(name: str) -> bool:
    """Удаление спонсора по имени"""
    sponsors = get_sponsors()
    new_sponsors = [s for s in sponsors if s['name'] != name]
    
    if len(new_sponsors) == len(sponsors):
        return False
    
    save_sponsors(new_sponsors)
    return True

def is_valid_telegram_url(url: str) -> bool:
    """Проверка что ссылка ведет на Telegram канал"""
    patterns = [
        r'^https?://t\.me/[a-zA-Z0-9_]+$',
        r'^https?://telegram\.me/[a-zA-Z0-9_]+$',
        r'^@[a-zA-Z0-9_]+$',
        r'^[a-zA-Z0-9_]+$'
    ]
    
    for pattern in patterns:
        if re.match(pattern, url):
            return True
    return False

def format_sponsor_url(url: str) -> str:
    """Форматирование ссылки на спонсора"""
    if url.startswith('@'):
        return f"https://t.me/{url[1:]}"
    elif not url.startswith('http'):
        return f"https://t.me/{url}"
    return url

def extract_username(url: str) -> str:
    """Извлечение username из ссылки"""
    match = re.search(r'(?:https?://)?t\.me/([a-zA-Z0-9_]+)', url)
    if match:
        return match.group(1)
    
    match = re.search(r'@([a-zA-Z0-9_]+)', url)
    if match:
        return match.group(1)
    
    if re.match(r'^[a-zA-Z0-9_]+$', url):
        return url
    
    return ""

# ========== РАБОТА С РАССЫЛКАМИ ==========

def save_broadcast(broadcast_data: Dict) -> int:
    """Сохранение рассылки в историю"""
    broadcasts = load_json("broadcasts.json", [])
    if not isinstance(broadcasts, list):
        broadcasts = []
    
    broadcast_data['id'] = len(broadcasts) + 1
    broadcast_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    broadcasts.append(broadcast_data)
    save_json("broadcasts.json", broadcasts)
    
    return broadcast_data['id']

def get_broadcasts() -> List[Dict]:
    """Получение всех рассылок"""
    data = load_json("broadcasts.json", [])
    if not isinstance(data, list):
        return []
    return data

def count_broadcasts() -> int:
    """Количество рассылок"""
    return len(get_broadcasts())

# ========== СТАТИСТИКА ==========

def get_statistics() -> Dict:
    """Получение общей статистики"""
    users = get_all_users()
    sponsors = get_sponsors()
    broadcasts = get_broadcasts()
    
    stats = {
        'users_count': len(users),
        'sponsors_count': len(sponsors),
        'broadcasts_count': len(broadcasts),
        'users_list': [f"{u['user_id']} (@{u['username']})" for u in users if u.get('username')],
        'sponsors_list': [s['name'] for s in sponsors]
    }
    
    return stats

# ========== ПРОВЕРКА ПОДПИСКИ ==========

async def check_subscription(bot, user_id: int, sponsors: List[Dict]) -> bool:
    """Проверка подписки на всех спонсоров"""
    if not sponsors:
        return True
    
    for sponsor in sponsors:
        url = sponsor.get('url', '')
        username = extract_username(url)
        if not username:
            continue
        
        try:
            chat = await bot.get_chat(f"@{username}")
            member = await bot.get_chat_member(chat.id, user_id)
            if member.status in ['left', 'kicked']:
                return False
        except Exception as e:
            print(f"Ошибка проверки подписки: {e}")
            return False
    
    return True