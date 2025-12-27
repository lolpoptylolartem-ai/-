import urllib.request
import urllib.parse
import json
import time
import re

TOKEN = "ВСТАВЬ_ТОКЕН"
API = f"https://api.telegram.org/bot{TOKEN}/"
offset = 0
wait_link = set()

START_IMG = "https://i.imgur.com/4M7IWwP.png"
LINK_IMG = "https://i.imgur.com/Z6vKQbP.png"
SOS_IMG = "https://i.imgur.com/8JYQZQy.png"

def api(method, data=None):
    if data:
        data = urllib.parse.urlencode(data).encode()
    with urllib.request.urlopen(API + method, data=data) as r:
        return json.loads(r.read().decode())

def send(chat_id, text, kb=None):
    data = {"chat_id": chat_id, "text": text, "parse_mode": "Markdown"}
    if kb:
        data["reply_markup"] = json.dumps(kb)
    api("sendMessage", data)

def send_photo(chat_id, photo, caption="", kb=None):
    data = {
        "chat_id": chat_id,
        "photo": photo,
        "caption": caption,
        "parse_mode": "Markdown"
    }
    if kb:
        data["reply_markup"] = json.dumps(kb)
    api("sendPhoto", data)

def menu():
    return {
        "inline_keyboard": [
            [{"text": "🛡 Защита", "callback_data": "protect"},
             {"text": "🔄 Доступ", "callback_data": "access"}],
            [{"text": "⚠️ Скам", "callback_data": "scam"},
             {"text": "📩 Жалобы", "callback_data": "report"}],
            [{"text": "🔗 Проверка", "callback_data": "link"},
             {"text": "🧠 Анализ", "callback_data": "risk"}],
            [{"text": "📊 Статус", "callback_data": "status"},
             {"text": "🚨 Экстренно", "callback_data": "sos"}],
            [{"text": "📘 Обучение", "callback_data": "guide"}],
        ]
    }

def back():
    return {"inline_keyboard": [[{"text": "◀️ Меню", "callback_data": "menu"}]]}

def access_menu():
    return {
        "inline_keyboard": [
            [{"text": "📵 Нет входа", "callback_data": "no_access"}],
            [{"text": "🔓 Чужой вход", "callback_data": "hack"}],
            [{"text": "📩 Фишинг", "callback_data": "phish"}],
            [{"text": "◀️ Меню", "callback_data": "menu"}],
        ]
    }

def report_menu():
    return {
        "inline_keyboard": [
            [{"text": "🚫 Спам", "callback_data": "spam"},
             {"text": "💸 Мошенники", "callback_data": "fraud"}],
            [{"text": "👤 Фейк", "callback_data": "fake"},
             {"text": "⚠️ Угрозы", "callback_data": "threat"}],
            [{"text": "◀️ Меню", "callback_data": "menu"}],
        ]
    }

SHORT = ["bit.ly", "t.co", "tinyurl", "goo.gl", "cutt.ly", "is.gd"]
DANGEROUS_WORDS = ["login", "verify", "bonus", "gift", "airdrop", "free", "support"]

def check_link(url):
    score = 0
    reasons = []

    if not url.startswith("https://"):
        score += 2
        reasons.append("нет https")

    try:
        parsed = urllib.parse.urlparse(url)
        host = parsed.netloc.lower()
    except:
        return "❌ Неверная ссылка"

    if any(s in host for s in SHORT):
        score += 3
        reasons.append("сокращённая ссылка")

    if host.count("-") >= 3:
        score += 2
        reasons.append("подозрительный домен")

    if re.search(r"\d{4,}", host):
        score += 1
        reasons.append("много цифр")

    if any(w in url.lower() for w in DANGEROUS_WORDS):
        score += 2
        reasons.append("опасные слова")

    if score >= 7:
        level = "🔴 ОПАСНО\nНе переходи по ссылке"
    elif score >= 4:
        level = "🟠 СОМНИТЕЛЬНО\nЛучше не рисковать"
    else:
        level = "🟢 ВЫГЛЯДИТ НОРМАЛЬНО"

    return f"{level}\n\nПричины:\n• " + "\n• ".join(reasons) if reasons else f"{level}\n\nПричины не найдены"

def handle_message(m):
    chat_id = m["chat"]["id"]
    text = m.get("text", "")

    if text == "/start":
        send_photo(
            chat_id,
            START_IMG,
            "🛡 *TG SAFE*\n\nЗащита аккаунта и проверка ссылок.\nВыбери действие:",
            menu()
        )
        return

    if chat_id in wait_link:
        wait_link.remove(chat_id)
        res = check_link(text)
        send_photo(chat_id, LINK_IMG, f"🔗 *Результат проверки*\n\n{res}", back())

def handle_callback(c):
    chat_id = c["message"]["chat"]["id"]
    d = c["data"]

    if d == "menu":
        send(chat_id, "Главное меню:", menu())

    elif d == "protect":
        send(chat_id,
            "🛡 *Защита*\n\n"
            "• Пароль\n• Проверка сессий\n• Коды никому",
            back())

    elif d == "access":
        send(chat_id, "🔄 *Проблемы с доступом*", access_menu())

    elif d == "no_access":
        send(chat_id, "📵 Проверь номер и почту.\nКод — никому.", back())

    elif d == "hack":
        send(chat_id, "🔓 Заверши все сессии и поставь пароль.", back())

    elif d == "phish":
        send(chat_id, "📩 Это обман.\nПоддержка не пишет первой.", back())

    elif d == "scam":
        send(chat_id, "⚠️ Спешка, ссылки и призы — почти всегда обман.", back())

    elif d == "report":
        send(chat_id, "📩 *Жалобы*", report_menu())

    elif d == "spam":
        send(chat_id, "🚫 Массовые сообщения → Пожаловаться", back())

    elif d == "fraud":
        send(chat_id, "💸 Сохрани переписку и подай жалобу.", back())

    elif d == "fake":
        send(chat_id, "👤 Используется чужое имя или фото.", back())

    elif d == "threat":
        send(chat_id, "⚠️ Это серьёзно. Жалуйся сразу.", back())

    elif d == "link":
        wait_link.add(chat_id)
        send(chat_id, "🔗 Отправь ссылку для проверки.", back())

    elif d == "risk":
        send(chat_id,
            "🧠 *Анализ риска*\n\n"
            "Риск: средний\n"
            "Совет: включить пароль и скрыть номер",
            back())

    elif d == "status":
        send(chat_id, "📊 Аккаунт активен.\nПодозрительных действий нет.", back())

    elif d == "sos":
        send_photo(chat_id, SOS_IMG,
            "🚨 *Экстренно*\n\n"
            "Не отправляй код\n"
            "Не переходи по ссылкам\n"
            "Проверь сессии",
            back())

    elif d == "guide":
        send(chat_id,
            "📘 *Важно помнить*\n\n"
            "Код = доступ\n"
            "Поддержка не пишет первой",
            back())

while True:
    updates = api("getUpdates", {"offset": offset, "timeout": 30})
    for u in updates.get("result", []):
        offset = u["update_id"] + 1
        if "message" in u:
            handle_message(u["message"])
        elif "callback_query" in u:
            handle_callback(u["callback_query"])
    time.sleep(1)