import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

from config import settings
from database import Database
from handlers.user import setup_user_handlers
from handlers.admin import setup_admin_handlers
from handlers.callbacks import setup_callback_handlers
from utils import setup_logging

# Настройка логирования
setup_logging(settings.LOG_LEVEL, settings.LOG_DIR)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """Действия при запуске бота"""
    if settings.USE_WEBHOOK:
        webhook_url = f"{settings.WEBHOOK_HOST}{settings.WEBHOOK_PATH}"
        await bot.set_webhook(webhook_url)
        logger.info(f"Webhook установлен: {webhook_url}")
    else:
        await bot.delete_webhook()
        logger.info("Webhook удалён, работа в polling режиме")


async def on_shutdown(bot: Bot):
    """Действия при остановке бота"""
    logger.info("Остановка бота...")
    await bot.session.close()


async def main_polling():
    """Запуск бота в polling режиме"""
    bot = Bot(settings.BOT_TOKEN)
    dp = Dispatcher()
    db = Database(settings.DB_PATH)
    
    # Регистрация обработчиков
    user_router = setup_user_handlers(db, bot)
    admin_router = setup_admin_handlers(db, bot)
    callback_router = setup_callback_handlers(db, bot)
    
    dp.include_router(callback_router)
    dp.include_router(user_router)
    dp.include_router(admin_router)
    
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    logger.info("=== Support Bot Started (Polling) ===")
    logger.info(f"Admin ID: {settings.ADMIN_ID}")
    logger.info(f"Log Level: {settings.LOG_LEVEL}")
    logger.info(f"Rate Limit: {settings.RATE_LIMIT_MESSAGES} msg/{settings.RATE_LIMIT_WINDOW}s")
    
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await bot.session.close()


async def main_webhook():
    """Запуск бота в webhook режиме"""
    bot = Bot(settings.BOT_TOKEN)
    dp = Dispatcher()
    db = Database(settings.DB_PATH)
    
    # Регистрация обработчиков
    user_router = setup_user_handlers(db, bot)
    admin_router = setup_admin_handlers(db, bot)
    callback_router = setup_callback_handlers(db, bot)
    
    dp.include_router(callback_router)
    dp.include_router(user_router)
    dp.include_router(admin_router)
    
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)
    
    # Создание aiohttp приложения
    app = web.Application()
    
    # Регистрация webhook handler
    webhook_requests_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot
    )
    webhook_requests_handler.register(app, path=settings.WEBHOOK_PATH)
    
    # Настройка приложения
    setup_application(app, dp, bot=bot)
    
    logger.info("=== Support Bot Started (Webhook) ===")
    logger.info(f"Admin ID: {settings.ADMIN_ID}")
    logger.info(f"Webhook: {settings.WEBHOOK_HOST}{settings.WEBHOOK_PATH}")
    logger.info(f"Port: {settings.WEBHOOK_PORT}")
    
    # Запуск веб-сервера
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, '0.0.0.0', settings.WEBHOOK_PORT)
    await site.start()
    
    logger.info("Webhook server running...")
    
    # Держим сервер запущенным
    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        if settings.USE_WEBHOOK:
            asyncio.run(main_webhook())
        else:
            asyncio.run(main_polling())
    except KeyboardInterrupt:
        logger.info("Бот остановлен пользователем")
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}", exc_info=True)
