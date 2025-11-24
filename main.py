import asyncio
import logging
import os
import sqlite3
from contextlib import closing

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv

# ==============================
#  НАСТРОЙКИ
# ==============================
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))

if not BOT_TOKEN or not ADMIN_ID:
    raise ValueError("Необходимо указать BOT_TOKEN и ADMIN_ID в файле .env")

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

bot = Bot(BOT_TOKEN)
dp = Dispatcher()

user_router = Router()
admin_router = Router()

# ==============================
#  БАЗА ДАННЫХ SQLITE
# ==============================

DB_PATH = "support.db"


def init_db():
    """Инициализация базы данных"""
    with closing(sqlite3.connect(DB_PATH)) as db:
        with closing(db.cursor()) as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tickets (
                    admin_msg_id INTEGER PRIMARY KEY,
                    user_id      INTEGER NOT NULL
                )
            """)
            db.commit()
    logger.info("База данных инициализирована")


def save_ticket(admin_msg_id: int, user_id: int):
    """Сохранение тикета в БД"""
    try:
        with closing(sqlite3.connect(DB_PATH)) as db:
            with closing(db.cursor()) as cursor:
                cursor.execute(
                    "INSERT OR REPLACE INTO tickets(admin_msg_id, user_id) VALUES (?, ?)",
                    (admin_msg_id, user_id)
                )
                db.commit()
        logger.info(f"Тикет сохранен: admin_msg_id={admin_msg_id}, user_id={user_id}")
    except Exception as e:
        logger.error(f"Ошибка сохранения тикета: {e}")


def get_user_id(admin_msg_id: int) -> int | None:
    """Получение user_id по admin_msg_id"""
    try:
        with closing(sqlite3.connect(DB_PATH)) as db:
            with closing(db.cursor()) as cursor:
                cursor.execute("SELECT user_id FROM tickets WHERE admin_msg_id = ?", (admin_msg_id,))
                row = cursor.fetchone()
                return row[0] if row else None
    except Exception as e:
        logger.error(f"Ошибка получения user_id: {e}")
        return None


# ==============================
#  ОБЩАЯ КЛАВИАТУРА ДЛЯ ЮЗЕРА
# ==============================

def main_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📞 Позвать человека")],
            [KeyboardButton(text="💳 Купить / Пополнить баланс")],
        ],
        resize_keyboard=True
    )


# ==============================
#  ХЕНДЛЕРЫ ДЛЯ ПОЛЬЗОВАТЕЛЕЙ
#  (ВСЕ, КРОМЕ ADMIN_ID)
# ==============================

@user_router.message(Command("start"), F.from_user.id != ADMIN_ID)
async def user_start(message: Message):
    try:
        await message.answer(
            "Вы обращаетесь в поддержку EZCryptTeam.\n\n"
            "Напишите ваш вопрос или выберите действие снизу.",
            reply_markup=main_kb()
        )
        logger.info(f"Пользователь {message.from_user.id} запустил бота")
    except Exception as e:
        logger.error(f"Ошибка в user_start: {e}")


@user_router.message(F.text == "📞 Позвать человека", F.from_user.id != ADMIN_ID)
async def user_call_support(message: Message):
    await message.answer(
        "Не нужно никого звать.\n"
        "Просто напишите ваш вопрос в этот чат, и поддержка рассмотрит его в ближайшее время.\n\n"
        "Пока вы не напишете цель обращения — человек не придёт!"
    )


@user_router.message(F.text == "💳 Купить / Пополнить баланс", F.from_user.id != ADMIN_ID)
async def user_buy(message: Message):
    await message.answer(
        "Список доступных товаров и цены — в @botmybot\n\n"
        "Доступные методы оплаты:\n"
        "• СБП (РФ банк)\n"
        "• USDT (TRC20 / TON)\n"
        "• TRX / TON / LTC / XMR\n"
        "• @send\n\n"
        "Напишите, какой метод пополнения вам нужен и на какую сумму.\n"
        "Затем ожидайте ответа саппорта."
    )


@user_router.message(F.from_user.id != ADMIN_ID)
async def user_any_message(message: Message):
    """
    Любое сообщение от обычного пользователя:
    - отправляем админу
    - сохраняем admin_msg_id -> user_id в SQLite
    """
    try:
        text_content = message.text or message.caption or "<без текста>"
        username = message.from_user.username or "Без username"

        ticket_text = (
            "НОВОЕ ОБРАЩЕНИЕ\n\n"
            f"User: @{username}\n"
            f"ID: {message.from_user.id}\n\n"
            f"Сообщение:\n{text_content}"
        )

        admin_msg = await bot.send_message(ADMIN_ID, ticket_text)
        save_ticket(admin_msg.message_id, message.from_user.id)

        await message.answer("Ваше сообщение отправлено в поддержку. Ожидайте ответ.")
        logger.info(f"Новое обращение от {message.from_user.id}")
    except Exception as e:
        logger.error(f"Ошибка в user_any_message: {e}")
        await message.answer("Произошла ошибка при отправке сообщения. Попробуйте позже.")


# ==============================
#  ХЕНДЛЕРЫ ДЛЯ АДМИНА (ADMIN_ID)
# ==============================

@admin_router.message(Command("start"), F.from_user.id == ADMIN_ID)
async def admin_start(message: Message):
    await message.answer("Ты админ. Чтобы ответить клиенту — нажимай reply на сообщение с 'НОВОЕ ОБРАЩЕНИЕ'.")


@admin_router.message(F.reply_to_message, F.from_user.id == ADMIN_ID)
async def admin_reply(message: Message):
    """
    Админ отвечает reply на тикет:
    - находим user_id по admin_msg_id
    - отправляем ответ пользователю
    """
    try:
        admin_msg_id = message.reply_to_message.message_id
        user_id = get_user_id(admin_msg_id)

        if not user_id:
            await message.answer("Это сообщение не связано ни с одним тикетом. Ответь реплаем именно на 'НОВОЕ ОБРАЩЕНИЕ'.")
            return

        text_content = message.text or message.caption or "<без текста>"

        await bot.send_message(user_id, f"Ответ поддержки:\n{text_content}")
        await message.answer("Ответ отправлен клиенту.")
        logger.info(f"Админ ответил на тикет {admin_msg_id}, user {user_id}")
    except Exception as e:
        logger.error(f"Ошибка в admin_reply: {e}")
        await message.answer("Произошла ошибка при отправке ответа.")


# (опционально) если админ просто пишет что-то в бота без reply — игнорим или можно сделать инфо
@admin_router.message(F.from_user.id == ADMIN_ID)
async def admin_plain_message(message: Message):
    await message.answer("Чтобы ответить пользователю — нажми reply на сообщение 'НОВОЕ ОБРАЩЕНИЕ'.")


# ==============================
#  ЗАПУСК БОТА
# ==============================

async def main():
    init_db()
    
    dp.include_router(user_router)
    dp.include_router(admin_router)

    logger.info("Support bot started...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")