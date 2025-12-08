from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)
from config.i18n import i18n


def create_main_keyboard(language: str = 'ru') -> InlineKeyboardMarkup:
    """Создание основной inline клавиатуры для пользователя"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text=i18n.get('btn_call_support', language),
                callback_data='call_support'
            )
        ],
        [
            InlineKeyboardButton(
                text=i18n.get('btn_buy', language),
                callback_data='buy'
            )
        ],
        [
            InlineKeyboardButton(
                text=i18n.get('btn_faq', language),
                callback_data='faq'
            )
        ],
        [
            InlineKeyboardButton(
                text=i18n.get('btn_change_language', language),
                callback_data='change_language'
            )
        ]
    ])


def create_language_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора языка"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data='lang_ru'),
            InlineKeyboardButton(text="🇬🇧 English", callback_data='lang_en')
        ]
    ])


def create_rating_keyboard(ticket_id: int) -> InlineKeyboardMarkup:
    """Клавиатура для оценки поддержки"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⭐", callback_data=f'rate_{ticket_id}_1'),
            InlineKeyboardButton(text="⭐⭐", callback_data=f'rate_{ticket_id}_2'),
            InlineKeyboardButton(text="⭐⭐⭐", callback_data=f'rate_{ticket_id}_3'),
        ],
        [
            InlineKeyboardButton(text="⭐⭐⭐⭐", callback_data=f'rate_{ticket_id}_4'),
            InlineKeyboardButton(text="⭐⭐⭐⭐⭐", callback_data=f'rate_{ticket_id}_5'),
        ]
    ])


def create_admin_ticket_keyboard(ticket_id: int) -> InlineKeyboardMarkup:
    """Клавиатура админа для управления тикетом"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔴 Высокий", callback_data=f'priority_{ticket_id}_high'),
            InlineKeyboardButton(text="🟡 Средний", callback_data=f'priority_{ticket_id}_medium'),
            InlineKeyboardButton(text="🟢 Низкий", callback_data=f'priority_{ticket_id}_low')
        ],
        [
            InlineKeyboardButton(text="✅ Закрыть", callback_data=f'close_{ticket_id}')
        ]
    ])


def create_pagination_keyboard(page: int, total_pages: int, prefix: str) -> InlineKeyboardMarkup:
    """Клавиатура пагинации"""
    buttons = []
    
    if page > 0:
        buttons.append(InlineKeyboardButton(text="◀️ Назад", callback_data=f'{prefix}_page_{page-1}'))
    
    buttons.append(InlineKeyboardButton(text=f"{page+1}/{total_pages}", callback_data='noop'))
    
    if page < total_pages - 1:
        buttons.append(InlineKeyboardButton(text="Вперед ▶️", callback_data=f'{prefix}_page_{page+1}'))
    
    return InlineKeyboardMarkup(inline_keyboard=[buttons])


def create_faq_keyboard(faq_items: list, language: str = 'ru') -> InlineKeyboardMarkup:
    """Клавиатура FAQ"""
    buttons = []
    for faq_id, question, _ in faq_items:
        buttons.append([
            InlineKeyboardButton(
                text=question[:50] + ('...' if len(question) > 50 else ''),
                callback_data=f'faq_{faq_id}'
            )
        ])
    
    buttons.append([
        InlineKeyboardButton(
            text="◀️ " + i18n.get('btn_call_support', language),
            callback_data='back_to_main'
        )
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)
