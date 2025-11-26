import logging
import random
import json
import os
from datetime import datetime
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Импортируем конфигурацию
from config import TELEGRAM_BOT_TOKEN

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.WARNING
)

# Файл для хранения данных пользователей
USERS_FILE = "bot_users.json"

# Списки существительных для предсказаний
PREDICTIONS = [
    "удача", "сюрприз", "встреча", "подарок", "приключение", "успех",
    "радость", "открытие", "путешествие", "победа", "находка", "счастье",
    "изменение", "возможность", "вдохновение", "триумф", "откровение",
    "преодоление", "достижение", "преображение", "озарение", "прорыв",
    "гармония", "благополучие", "процветание", "любовь", "дружба",
    "мудрость", "сила", "терпение", "надежда", "вера", "мечта"
]


# Функции для работы с пользователями
def load_users():
    """Загружает данные пользователей из файла"""
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_users(users_data):
    """Сохраняет данные пользователей в файл"""
    with open(USERS_FILE, 'w', encoding='utf-8') as f:
        json.dump(users_data, f, ensure_ascii=False, indent=2)


def add_user(user_id, user_data):
    """Добавляет/обновляет пользователя"""
    users = load_users()

    if str(user_id) not in users:
        users[str(user_id)] = {
            'first_name': user_data.first_name,
            'last_name': user_data.last_name,
            'username': user_data.username,
            'first_seen': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'last_seen': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'usage_count': 1
        }
    else:
        users[str(user_id)]['last_seen'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        users[str(user_id)]['usage_count'] += 1
        users[str(user_id)]['first_name'] = user_data.first_name
        users[str(user_id)]['last_name'] = user_data.last_name
        users[str(user_id)]['username'] = user_data.username

    save_users(users)
    return users[str(user_id)]


# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_user(user.id, user)

    welcome_text = f"""
Привет, {user.first_name}! 👋

Я - бот-предсказатель! 🔮

Задай мне вопрос о своем будущем, и я открою завесу тайны!

Например:
• "Что меня ждет сегодня?"
• "Какое событие произойдет?"
• "Что скажешь про мой день?"

Я отвечаю только на вопросы! ❓
    """
    await update.message.reply_text(welcome_text)


# Команда /users - показывает статистику пользователей
async def users_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users = load_users()

    if not users:
        await update.message.reply_text("📊 Пока никто не пользовался ботом")
        return

    total_users = len(users)
    total_usage = sum(user_data['usage_count'] for user_data in users.values())

    response = f"📊 Статистика пользователей бота:\n\n"
    response += f"👥 Всего пользователей: {total_users}\n"
    response += f"📈 Всего использований: {total_usage}\n\n"

    response += "📋 Список пользователей:\n"
    for i, (user_id, user_data) in enumerate(users.items(), 1):
        name = user_data['first_name']
        if user_data.get('last_name'):
            name += f" {user_data['last_name']}"
        if user_data.get('username'):
            name += f" (@{user_data['username']})"

        response += f"{i}. {name}\n"
        response += f"   🆔 ID: {user_id}\n"
        response += f"   📅 Первый раз: {user_data['first_seen']}\n"
        response += f"   🔄 Использований: {user_data['usage_count']}\n"
        response += f"   ⏰ Последний раз: {user_data['last_seen']}\n\n"

    if len(response) > 4000:
        parts = [response[i:i + 4000] for i in range(0, len(response), 4000)]
        for part in parts:
            await update.message.reply_text(part)
    else:
        await update.message.reply_text(response)


# Команда /stats - краткая статистика
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    users = load_users()

    if not users:
        await update.message.reply_text("📊 Пока нет статистики")
        return

    total_users = len(users)
    total_usage = sum(user_data['usage_count'] for user_data in users.values())
    avg_usage = total_usage / total_users

    most_active = max(users.items(), key=lambda x: x[1]['usage_count'])

    response = f"📊 Краткая статистика:\n\n"
    response += f"👥 Всего пользователей: {total_users}\n"
    response += f"📈 Всего использований: {total_usage}\n"
    response += f"📊 Среднее использование: {avg_usage:.1f}\n\n"
    response += f"🏆 Самый активный:\n"
    response += f"   {most_active[1]['first_name']}"
    if most_active[1].get('username'):
        response += f" (@{most_active[1]['username']})"
    response += f" - {most_active[1]['usage_count']} раз\n"

    await update.message.reply_text(response)


# Проверка, является ли сообщение вопросом
def is_question(text: str) -> bool:
    text = text.strip()

    if text.endswith('?'):
        return True

    question_words = [
        'что', 'как', 'когда', 'где', 'куда', 'откуда', 'почему',
        'зачем', 'сколько', 'чей', 'который', 'какой', 'кто',
        'что меня ждет', 'что будет', 'что случится', 'что произойдет',
        'расскажи', 'предскажи', 'угадай'
    ]

    text_lower = text.lower()
    for word in question_words:
        if text_lower.startswith(word):
            return True

    return False


# Обработка текстовых сообщений
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    user = update.effective_user

    add_user(user.id, user)

    if is_question(user_message):
        prediction = random.choice(PREDICTIONS)
        response = f"🔮 {user.first_name}, сегодня тебя ждет:\n\n«{prediction}»"
        await update.message.reply_text(response)
    else:
        response = f"❓ {user.first_name}, задай вопрос о своем будущем!\n\nНапример: «Что меня ждет сегодня?»"
        await update.message.reply_text(response)


# Обработка команды /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_user(user.id, user)

    help_text = """
📖 Как пользоваться ботом:

Задай вопрос о своем будущем, и я дам предсказание!

Доступные команды:
/start - начать работу
/help - помощь
/predict - получить предсказание
/stats - статистика
/users - список пользователей
    """
    await update.message.reply_text(help_text)


# Команда /predict
async def predict_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_user(user.id, user)

    prediction = random.choice(PREDICTIONS)
    response = f"🔮 {user.first_name}, заглядываю в будущее...\n\nСегодня тебя ждет:\n\n«{prediction}»"
    await update.message.reply_text(response)


# Основная функция
def main():
    if not TELEGRAM_BOT_TOKEN:
        print("❌ Ошибка: TELEGRAM_BOT_TOKEN не найден!")
        return

    print("🔮 Бот-предсказатель запускается...")

    # Создание приложения
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Регистрация обработчиков
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("predict", predict_command))
    application.add_handler(CommandHandler("users", users_command))
    application.add_handler(CommandHandler("stats", stats_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("✅ Бот успешно запущен и готов к работе!")
    application.run_polling()


if __name__ == "__main__":
    main()