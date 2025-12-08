import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message

from config import settings, Messages
from config.constants import TicketStatus
from database import Database

logger = logging.getLogger(__name__)

admin_router = Router()


def setup_admin_handlers(db: Database, bot: Bot):
    """Инициализация обработчиков для администратора"""
    
    @admin_router.message(Command("start"), F.from_user.id == settings.ADMIN_ID)
    async def admin_start(message: Message):
        await message.answer(Messages.ADMIN_START)
    
    @admin_router.message(Command("status"), F.from_user.id == settings.ADMIN_ID)
    async def admin_status(message: Message):
        """Получение информации о тикете"""
        try:
            args = message.text.split()
            if len(args) < 2:
                await message.answer("Использование: /status <ticket_id>")
                return
            
            ticket_id = int(args[1])
            ticket = db.get_ticket_by_id(ticket_id)
            
            if not ticket:
                await message.answer(Messages.ADMIN_TICKET_NOT_FOUND)
                return
            
            message_count = db.get_message_count(ticket_id)
            
            status_text = Messages.TICKET_STATUS_TEMPLATE.format(
                ticket_id=ticket.id,
                status=ticket.status,
                user_id=ticket.user_id,
                created_at=ticket.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                message_count=message_count
            )
            
            await message.answer(status_text)
        except ValueError:
            await message.answer("Неверный формат ID тикета")
        except Exception as e:
            logger.error(f"Ошибка в admin_status: {e}")
            await message.answer(Messages.ADMIN_ERROR)
    
    @admin_router.message(Command("close"), F.from_user.id == settings.ADMIN_ID)
    async def admin_close(message: Message):
        """Закрытие тикета"""
        try:
            args = message.text.split()
            if len(args) < 2:
                await message.answer("Использование: /close <ticket_id>")
                return
            
            ticket_id = int(args[1])
            ticket = db.get_ticket_by_id(ticket_id)
            
            if not ticket:
                await message.answer(Messages.ADMIN_TICKET_NOT_FOUND)
                return
            
            db.update_ticket_status(ticket_id, TicketStatus.CLOSED)
            
            # Уведомляем пользователя
            try:
                await bot.send_message(ticket.user_id, Messages.USER_TICKET_CLOSED)
            except Exception as e:
                logger.warning(f"Не удалось уведомить пользователя {ticket.user_id}: {e}")
            
            await message.answer(Messages.ADMIN_TICKET_CLOSED.format(ticket_id=ticket_id))
            logger.info(f"Тикет #{ticket_id} закрыт админом")
        except ValueError:
            await message.answer("Неверный формат ID тикета")
        except Exception as e:
            logger.error(f"Ошибка в admin_close: {e}")
            await message.answer(Messages.ADMIN_ERROR)
    
    @admin_router.message(Command("history"), F.from_user.id == settings.ADMIN_ID)
    async def admin_history(message: Message):
        """Получение истории обращений пользователя"""
        try:
            args = message.text.split()
            if len(args) < 2:
                await message.answer("Использование: /history <user_id>")
                return
            
            user_id = int(args[1])
            tickets = db.get_user_tickets(user_id, limit=10)
            
            if not tickets:
                await message.answer(Messages.ADMIN_NO_HISTORY.format(user_id=user_id))
                return
            
            history_text = f"📋 История обращений пользователя {user_id}:\n\n"
            
            for ticket in tickets:
                msg_count = db.get_message_count(ticket.id)
                history_text += (
                    f"🎫 Тикет #{ticket.id}\n"
                    f"   Статус: {ticket.status}\n"
                    f"   Создан: {ticket.created_at.strftime('%Y-%m-%d %H:%M')}\n"
                    f"   Сообщений: {msg_count}\n\n"
                )
            
            await message.answer(history_text)
        except ValueError:
            await message.answer("Неверный формат user_id")
        except Exception as e:
            logger.error(f"Ошибка в admin_history: {e}")
            await message.answer(Messages.ADMIN_ERROR)
    
    @admin_router.message(F.reply_to_message, F.from_user.id == settings.ADMIN_ID)
    async def admin_reply(message: Message):
        """
        Ответ админа на тикет через Reply
        Поддерживает текст и медиа
        """
        try:
            admin_msg_id = message.reply_to_message.message_id
            ticket = db.get_ticket_by_admin_msg(admin_msg_id)
            
            if not ticket:
                await message.answer(Messages.ADMIN_NO_TICKET)
                return
            
            # Обновляем статус на "в работе", если был "открыт"
            if ticket.status == TicketStatus.OPEN:
                db.update_ticket_status(ticket.id, TicketStatus.IN_PROGRESS)
            
            # Определяем тип контента
            text_content = message.text or message.caption or ""
            reply_text = Messages.ADMIN_ANSWER_PREFIX + text_content
            
            media_type = None
            media_file_id = None
            
            # Отправляем пользователю
            if message.photo:
                media_type = "photo"
                media_file_id = message.photo[-1].file_id
                await bot.send_photo(ticket.user_id, media_file_id, caption=reply_text)
            elif message.document:
                media_type = "document"
                media_file_id = message.document.file_id
                await bot.send_document(ticket.user_id, media_file_id, caption=reply_text)
            elif message.video:
                media_type = "video"
                media_file_id = message.video.file_id
                await bot.send_video(ticket.user_id, media_file_id, caption=reply_text)
            elif message.audio:
                media_type = "audio"
                media_file_id = message.audio.file_id
                await bot.send_audio(ticket.user_id, media_file_id, caption=reply_text)
            elif message.voice:
                media_type = "voice"
                media_file_id = message.voice.file_id
                await bot.send_voice(ticket.user_id, media_file_id, caption=reply_text)
            elif message.video_note:
                media_type = "video_note"
                media_file_id = message.video_note.file_id
                await bot.send_video_note(ticket.user_id, media_file_id)
                if text_content:
                    await bot.send_message(ticket.user_id, reply_text)
            elif message.sticker:
                media_type = "sticker"
                media_file_id = message.sticker.file_id
                await bot.send_sticker(ticket.user_id, media_file_id)
                if text_content:
                    await bot.send_message(ticket.user_id, reply_text)
            else:
                await bot.send_message(ticket.user_id, reply_text)
            
            # Сохраняем в историю
            db.add_message(
                ticket_id=ticket.id,
                user_id=settings.ADMIN_ID,
                message_text=text_content,
                media_type=media_type,
                media_file_id=media_file_id,
                is_from_admin=True
            )
            
            await message.answer(Messages.ADMIN_REPLY_SENT)
            logger.info(f"Админ ответил на тикет #{ticket.id}")
        except Exception as e:
            logger.error(f"Ошибка в admin_reply: {e}")
            await message.answer(Messages.ADMIN_ERROR)
    
    @admin_router.message(F.from_user.id == settings.ADMIN_ID)
    async def admin_plain_message(message: Message):
        """Обработка обычных сообщений админа"""
        await message.answer(Messages.ADMIN_PLAIN_MESSAGE)
    
    return admin_router
