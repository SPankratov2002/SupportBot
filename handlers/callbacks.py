"""
Обработчики callback запросов от inline кнопок
"""
import logging
from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery

from config import settings, i18n
from config.constants import TicketStatus
from database import Database
from utils import (
    create_main_keyboard,
    create_language_keyboard,
    create_rating_keyboard,
    create_faq_keyboard
)

logger = logging.getLogger(__name__)

callback_router = Router()


def setup_callback_handlers(db: Database, bot: Bot):
    """Инициализация обработчиков callback"""
    
    # === Пользовательские callbacks ===
    
    @callback_router.callback_query(F.data == "call_support")
    async def callback_call_support(callback: CallbackQuery):
        """Кнопка 'Позвать человека'"""
        user_id = callback.from_user.id
        lang = db.get_user_language(user_id)
        
        await callback.message.answer(i18n.get('user_call_support', lang))
        await callback.answer()
    
    @callback_router.callback_query(F.data == "buy")
    async def callback_buy(callback: CallbackQuery):
        """Кнопка 'Купить'"""
        user_id = callback.from_user.id
        lang = db.get_user_language(user_id)
        
        await callback.message.answer(i18n.get('user_buy', lang))
        await callback.answer()
    
    @callback_router.callback_query(F.data == "faq")
    async def callback_faq(callback: CallbackQuery):
        """Показать FAQ"""
        user_id = callback.from_user.id
        lang = db.get_user_language(user_id)
        
        faq_items = db.get_faq(lang)
        
        if not faq_items:
            await callback.message.answer(
                i18n.get('admin_no_history', lang).format(user_id="FAQ")
            )
            await callback.answer()
            return
        
        text = i18n.get('user_faq', lang) + "\n\n"
        keyboard = create_faq_keyboard(faq_items, lang)
        
        await callback.message.edit_text(text, reply_markup=keyboard)
        await callback.answer()
    
    @callback_router.callback_query(F.data.startswith("faq_"))
    async def callback_faq_item(callback: CallbackQuery):
        """Показать конкретный FAQ"""
        faq_id = int(callback.data.split("_")[1])
        user_id = callback.from_user.id
        lang = db.get_user_language(user_id)
        
        # Получаем FAQ
        faq_items = db.get_faq(lang)
        faq_item = next((item for item in faq_items if item[0] == faq_id), None)
        
        if faq_item:
            question, answer = faq_item[1], faq_item[2]
            text = f"❓ {question}\n\n💬 {answer}"
            
            # Возвращаемся к списку FAQ
            keyboard = create_faq_keyboard(faq_items, lang)
            
            await callback.message.edit_text(text, reply_markup=keyboard)
        
        await callback.answer()
    
    @callback_router.callback_query(F.data == "back_to_main")
    async def callback_back_to_main(callback: CallbackQuery):
        """Вернуться в главное меню"""
        user_id = callback.from_user.id
        lang = db.get_user_language(user_id)
        
        keyboard = create_main_keyboard(lang)
        await callback.message.edit_text(
            i18n.get('user_start', lang),
            reply_markup=keyboard
        )
        await callback.answer()
    
    @callback_router.callback_query(F.data == "change_language")
    async def callback_change_language(callback: CallbackQuery):
        """Сменить язык"""
        keyboard = create_language_keyboard()
        await callback.message.edit_text(
            i18n.get('user_select_language'),
            reply_markup=keyboard
        )
        await callback.answer()
    
    @callback_router.callback_query(F.data.startswith("lang_"))
    async def callback_set_language(callback: CallbackQuery):
        """Установить язык"""
        lang = callback.data.split("_")[1]
        user_id = callback.from_user.id
        
        db.set_user_language(user_id, lang)
        
        keyboard = create_main_keyboard(lang)
        await callback.message.edit_text(
            i18n.get('user_language_changed', lang),
            reply_markup=keyboard
        )
        await callback.answer(i18n.get('user_language_changed', lang))
        logger.info(f"Пользователь {user_id} сменил язык на {lang}")
    
    @callback_router.callback_query(F.data.startswith("rate_"))
    async def callback_rate(callback: CallbackQuery):
        """Оценка поддержки"""
        parts = callback.data.split("_")
        ticket_id = int(parts[1])
        rating = int(parts[2])
        
        user_id = callback.from_user.id
        lang = db.get_user_language(user_id)
        
        # Проверяем, что тикет принадлежит пользователю
        ticket = db.get_ticket_by_id(ticket_id)
        if not ticket or ticket.user_id != user_id:
            await callback.answer("Ошибка: тикет не найден")
            return
        
        # Сохраняем рейтинг
        db.set_ticket_rating(ticket_id, rating)
        
        # Уведомляем пользователя
        await callback.message.edit_text(
            i18n.get('user_rate_thanks', lang) + f"\n\n⭐ {rating}/5"
        )
        
        # Уведомляем админа
        try:
            await bot.send_message(
                settings.ADMIN_ID,
                f"📊 Тикет #{ticket_id} оценен: {'⭐' * rating} ({rating}/5)"
            )
        except Exception as e:
            logger.error(f"Не удалось уведомить админа о рейтинге: {e}")
        
        await callback.answer()
        logger.info(f"Тикет #{ticket_id} оценен на {rating}")
    
    # === Админские callbacks ===
    
    @callback_router.callback_query(F.data.startswith("priority_"), F.from_user.id == settings.ADMIN_ID)
    async def callback_set_priority(callback: CallbackQuery):
        """Установить приоритет тикета"""
        parts = callback.data.split("_")
        ticket_id = int(parts[1])
        priority = parts[2]
        
        db.set_ticket_priority(ticket_id, priority)
        
        priority_text = i18n.get(f'priority_{priority}', 'ru')
        
        await callback.answer(
            i18n.get('admin_priority_updated', 'ru').format(
                ticket_id=ticket_id,
                priority=priority_text
            )
        )
        
        # Обновляем текст сообщения
        try:
            new_text = callback.message.text.replace(
                "Приоритет: ",
                f"Приоритет: {priority_text} "
            )
            await callback.message.edit_text(new_text)
        except Exception as e:
            logger.warning(f"Не удалось обновить текст сообщения: {e}")
        
        logger.info(f"Админ установил приоритет {priority} для тикета #{ticket_id}")
    
    @callback_router.callback_query(F.data.startswith("close_"), F.from_user.id == settings.ADMIN_ID)
    async def callback_close_ticket(callback: CallbackQuery):
        """Закрыть тикет"""
        ticket_id = int(callback.data.split("_")[1])
        
        ticket = db.get_ticket_by_id(ticket_id)
        if not ticket:
            await callback.answer(i18n.get('admin_ticket_not_found', 'ru'))
            return
        
        # Закрываем тикет
        db.update_ticket_status(ticket_id, TicketStatus.CLOSED)
        
        # Уведомляем пользователя
        lang = db.get_user_language(ticket.user_id)
        try:
            await bot.send_message(
                ticket.user_id,
                i18n.get('user_ticket_closed', lang)
            )
            
            # Предлагаем оценить
            keyboard = create_rating_keyboard(ticket_id)
            await bot.send_message(
                ticket.user_id,
                i18n.get('user_rate_prompt', lang),
                reply_markup=keyboard
            )
        except Exception as e:
            logger.warning(f"Не удалось уведомить пользователя {ticket.user_id}: {e}")
        
        await callback.answer(
            i18n.get('admin_ticket_closed', 'ru').format(ticket_id=ticket_id)
        )
        
        # Обновляем сообщение
        try:
            new_text = callback.message.text.replace(
                f"Статус: {TicketStatus.IN_PROGRESS}",
                f"Статус: {TicketStatus.CLOSED}"
            ).replace(
                f"Статус: {TicketStatus.OPEN}",
                f"Статус: {TicketStatus.CLOSED}"
            )
            await callback.message.edit_text(new_text)
        except Exception as e:
            logger.warning(f"Не удалось обновить сообщение: {e}")
        
        logger.info(f"Админ закрыл тикет #{ticket_id}")
    
    @callback_router.callback_query(F.data == "noop")
    async def callback_noop(callback: CallbackQuery):
        """Пустой callback (для неактивных кнопок)"""
        await callback.answer()
    
    return callback_router
