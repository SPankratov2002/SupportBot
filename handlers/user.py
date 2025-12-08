import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message

from config import settings, Messages
from config.constants import TicketStatus
from database import Database
from utils import create_main_keyboard

logger = logging.getLogger(__name__)

user_router = Router()


def setup_user_handlers(db: Database, bot: Bot):
    """Инициализация обработчиков для пользователей"""
    
    @user_router.message(Command("start"), F.from_user.id != settings.ADMIN_ID)
    async def user_start(message: Message):
        try:
            await message.answer(
                Messages.USER_START,
                reply_markup=create_main_keyboard()
            )
            logger.info(f"Пользователь {message.from_user.id} запустил бота")
        except Exception as e:
            logger.error(f"Ошибка в user_start: {e}")
    
    @user_router.message(F.text == Messages.BTN_CALL_SUPPORT, F.from_user.id != settings.ADMIN_ID)
    async def user_call_support(message: Message):
        await message.answer(Messages.USER_CALL_SUPPORT)
    
    @user_router.message(F.text == Messages.BTN_BUY, F.from_user.id != settings.ADMIN_ID)
    async def user_buy(message: Message):
        await message.answer(Messages.USER_BUY)
    
    @user_router.message(F.from_user.id != settings.ADMIN_ID)
    async def user_any_message(message: Message):
        """
        Обработка любых сообщений от пользователей (текст + медиа)
        """
        try:
            user_id = message.from_user.id
            username = message.from_user.username or "Без username"
            
            # Определяем тип контента
            text_content = message.text or message.caption or "<без текста>"
            media_type = None
            media_file_id = None
            
            # Проверяем тип медиа
            if message.photo:
                media_type = "photo"
                media_file_id = message.photo[-1].file_id
            elif message.document:
                media_type = "document"
                media_file_id = message.document.file_id
            elif message.video:
                media_type = "video"
                media_file_id = message.video.file_id
            elif message.audio:
                media_type = "audio"
                media_file_id = message.audio.file_id
            elif message.voice:
                media_type = "voice"
                media_file_id = message.voice.file_id
            elif message.video_note:
                media_type = "video_note"
                media_file_id = message.video_note.file_id
            elif message.sticker:
                media_type = "sticker"
                media_file_id = message.sticker.file_id
            
            # Создаем временный тикет для получения ID
            ticket_id = 0  # Будет присвоен после отправки админу
            
            # Формируем текст для админа
            ticket_text = Messages.NEW_TICKET_TEMPLATE.format(
                ticket_id="{ticket_id}",  # Заполним позже
                status=TicketStatus.OPEN,
                username=username,
                user_id=user_id,
                text=text_content
            )
            
            # Отправляем админу в зависимости от типа контента
            if media_type == "photo":
                admin_msg = await bot.send_photo(settings.ADMIN_ID, media_file_id, caption=ticket_text)
            elif media_type == "document":
                admin_msg = await bot.send_document(settings.ADMIN_ID, media_file_id, caption=ticket_text)
            elif media_type == "video":
                admin_msg = await bot.send_video(settings.ADMIN_ID, media_file_id, caption=ticket_text)
            elif media_type == "audio":
                admin_msg = await bot.send_audio(settings.ADMIN_ID, media_file_id, caption=ticket_text)
            elif media_type == "voice":
                admin_msg = await bot.send_voice(settings.ADMIN_ID, media_file_id, caption=ticket_text)
            elif media_type == "video_note":
                admin_msg = await bot.send_video_note(settings.ADMIN_ID, media_file_id)
                await bot.send_message(settings.ADMIN_ID, ticket_text)
            elif media_type == "sticker":
                admin_msg = await bot.send_sticker(settings.ADMIN_ID, media_file_id)
                await bot.send_message(settings.ADMIN_ID, ticket_text)
            else:
                admin_msg = await bot.send_message(settings.ADMIN_ID, ticket_text)
            
            # Создаем тикет в БД
            ticket_id = db.create_ticket(user_id, admin_msg.message_id, TicketStatus.OPEN)
            
            # Сохраняем сообщение в историю
            db.add_message(
                ticket_id=ticket_id,
                user_id=user_id,
                message_text=text_content,
                media_type=media_type,
                media_file_id=media_file_id,
                is_from_admin=False
            )
            
            # Обновляем сообщение админа с правильным ID тикета
            updated_ticket_text = Messages.NEW_TICKET_TEMPLATE.format(
                ticket_id=ticket_id,
                status=TicketStatus.OPEN,
                username=username,
                user_id=user_id,
                text=text_content
            )
            
            try:
                if media_type in ["photo", "document", "video", "audio", "voice"]:
                    await admin_msg.edit_caption(caption=updated_ticket_text)
                elif media_type not in ["video_note", "sticker"]:
                    await admin_msg.edit_text(updated_ticket_text)
            except Exception as e:
                logger.warning(f"Не удалось обновить сообщение с ID тикета: {e}")
            
            await message.answer(Messages.USER_MESSAGE_SENT)
            logger.info(f"Новое обращение от {user_id}, тикет #{ticket_id}")
        except Exception as e:
            logger.error(f"Ошибка в user_any_message: {e}")
            await message.answer(Messages.USER_ERROR)
    
    return user_router
