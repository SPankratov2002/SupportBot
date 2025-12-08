"""
Модуль мультиязычности (i18n)
Поддерживает русский и английский языки
"""

class Translations:
    RU = {
        # Пользовательские сообщения
        "user_start": (
            "Вы обращаетесь в поддержку EZCryptTeam.\n\n"
            "Напишите ваш вопрос или выберите действие ниже."
        ),
        "user_call_support": (
            "Не нужно никого звать.\n"
            "Просто напишите ваш вопрос в этот чат, и поддержка рассмотрит его в ближайшее время.\n\n"
            "Пока вы не напишете цель обращения — человек не придёт!"
        ),
        "user_buy": (
            "Список доступных товаров и цены — в @ezcrypt_supportbot\n\n"
            "Доступные методы оплаты:\n"
            "• СБП (РФ банк)\n"
            "• USDT (TRC20 / TON)\n"
            "• TRX / TON / LTC / XMR\n"
            "• @send\n\n"
            "Напишите, какой метод пополнения вам нужен и на какую сумму.\n"
            "Затем ожидайте ответа саппорта."
        ),
        "user_message_sent": "Ваше сообщение отправлено в поддержку. Ожидайте ответ.",
        "user_ticket_closed": "Ваше обращение закрыто. Если у вас есть новые вопросы, просто напишите нам.",
        "user_error": "Произошла ошибка. Попробуйте позже.",
        "user_rate_prompt": "Оцените качество поддержки:",
        "user_rate_thanks": "Спасибо за вашу оценку! Она поможет нам стать лучше.",
        "user_too_many_requests": "Слишком много сообщений. Пожалуйста, подождите {seconds} секунд.",
        "user_faq": "❓ Часто задаваемые вопросы:",
        "user_select_language": "Выберите язык / Select language:",
        "user_language_changed": "Язык изменён на русский",
        
        # Админские сообщения
        "admin_start": (
            "Ты админ. Доступные команды:\n"
            "/status <ticket_id> - статус тикета\n"
            "/close <ticket_id> - закрыть тикет\n"
            "/history <user_id> - история обращений\n"
            "/search <текст> - поиск по тикетам\n"
            "/templates - управление шаблонами\n"
            "/priority <ticket_id> <high|medium|low> - установить приоритет\n"
            "/faq - управление FAQ\n\n"
            "Для ответа нажимай reply на сообщение тикета."
        ),
        "admin_reply_sent": "Ответ отправлен клиенту.",
        "admin_no_ticket": "Это сообщение не связано с тикетом. Ответь реплаем на сообщение тикета.",
        "admin_ticket_closed": "Тикет #{ticket_id} закрыт.",
        "admin_ticket_not_found": "Тикет не найден.",
        "admin_no_history": "История обращений пользователя {user_id} пуста.",
        "admin_plain_message": "Используй команды или ответь реплаем на тикет.",
        "admin_error": "Произошла ошибка.",
        "admin_search_results": "🔍 Результаты поиска:",
        "admin_search_empty": "Ничего не найдено по запросу: {query}",
        "admin_priority_updated": "Приоритет тикета #{ticket_id} изменён на {priority}",
        "admin_template_list": "📋 Шаблоны ответов:",
        "admin_template_saved": "Шаблон '{name}' сохранён",
        "admin_template_deleted": "Шаблон '{name}' удалён",
        "admin_faq_list": "❓ FAQ:",
        "admin_faq_saved": "FAQ '{question}' сохранён",
        "admin_faq_deleted": "FAQ удалён",
        
        # Шаблоны
        "new_ticket_template": (
            "🎫 НОВОЕ ОБРАЩЕНИЕ #{ticket_id}\n"
            "Приоритет: {priority}\n"
            "Статус: {status}\n\n"
            "User: @{username}\n"
            "ID: {user_id}\n"
            "Язык: {language}\n\n"
            "Сообщение:\n{text}"
        ),
        "admin_answer_prefix": "💬 Ответ поддержки:\n\n",
        "ticket_status_template": (
            "📊 Тикет #{ticket_id}\n"
            "Приоритет: {priority}\n"
            "Статус: {status}\n"
            "Пользователь: {user_id}\n"
            "Создан: {created_at}\n"
            "Сообщений: {message_count}"
        ),
        
        # Кнопки
        "btn_call_support": "📞 Позвать человека",
        "btn_buy": "💳 Купить / Пополнить баланс",
        "btn_faq": "❓ FAQ",
        "btn_change_language": "🌐 Изменить язык",
        "btn_rate_good": "👍 Хорошо",
        "btn_rate_bad": "👎 Плохо",
        "btn_close_ticket": "✅ Закрыть тикет",
        "btn_reopen_ticket": "🔄 Открыть снова",
        
        # Приоритеты
        "priority_high": "🔴 Высокий",
        "priority_medium": "🟡 Средний",
        "priority_low": "🟢 Низкий",
    }
    
    EN = {
        # User messages
        "user_start": (
            "You are contacting EZCryptTeam support.\n\n"
            "Write your question or select an action below."
        ),
        "user_call_support": (
            "No need to call anyone.\n"
            "Just write your question in this chat and support will review it soon.\n\n"
            "Until you write the purpose of your request - no one will come!"
        ),
        "user_buy": (
            "List of available products and prices — in @ezcrypt_supportbot\n\n"
            "Available payment methods:\n"
            "• SBP (RU bank)\n"
            "• USDT (TRC20 / TON)\n"
            "• TRX / TON / LTC / XMR\n"
            "• @send\n\n"
            "Write which payment method you need and for what amount.\n"
            "Then wait for support response."
        ),
        "user_message_sent": "Your message has been sent to support. Please wait for a response.",
        "user_ticket_closed": "Your ticket is closed. If you have new questions, just write to us.",
        "user_error": "An error occurred. Please try again later.",
        "user_rate_prompt": "Rate the support quality:",
        "user_rate_thanks": "Thank you for your rating! It will help us improve.",
        "user_too_many_requests": "Too many messages. Please wait {seconds} seconds.",
        "user_faq": "❓ Frequently Asked Questions:",
        "user_select_language": "Select language / Выберите язык:",
        "user_language_changed": "Language changed to English",
        
        # Admin messages
        "admin_start": (
            "You're an admin. Available commands:\n"
            "/status <ticket_id> - ticket status\n"
            "/close <ticket_id> - close ticket\n"
            "/history <user_id> - user's ticket history\n"
            "/search <text> - search tickets\n"
            "/templates - manage templates\n"
            "/priority <ticket_id> <high|medium|low> - set priority\n"
            "/faq - manage FAQ\n\n"
            "To reply, click reply on the ticket message."
        ),
        "admin_reply_sent": "Reply sent to client.",
        "admin_no_ticket": "This message is not related to a ticket. Reply to a ticket message.",
        "admin_ticket_closed": "Ticket #{ticket_id} closed.",
        "admin_ticket_not_found": "Ticket not found.",
        "admin_no_history": "User {user_id} has no ticket history.",
        "admin_plain_message": "Use commands or reply to a ticket.",
        "admin_error": "An error occurred.",
        "admin_search_results": "🔍 Search results:",
        "admin_search_empty": "Nothing found for: {query}",
        "admin_priority_updated": "Ticket #{ticket_id} priority changed to {priority}",
        "admin_template_list": "📋 Reply templates:",
        "admin_template_saved": "Template '{name}' saved",
        "admin_template_deleted": "Template '{name}' deleted",
        "admin_faq_list": "❓ FAQ:",
        "admin_faq_saved": "FAQ '{question}' saved",
        "admin_faq_deleted": "FAQ deleted",
        
        # Templates
        "new_ticket_template": (
            "🎫 NEW TICKET #{ticket_id}\n"
            "Priority: {priority}\n"
            "Status: {status}\n\n"
            "User: @{username}\n"
            "ID: {user_id}\n"
            "Language: {language}\n\n"
            "Message:\n{text}"
        ),
        "admin_answer_prefix": "💬 Support reply:\n\n",
        "ticket_status_template": (
            "📊 Ticket #{ticket_id}\n"
            "Priority: {priority}\n"
            "Status: {status}\n"
            "User: {user_id}\n"
            "Created: {created_at}\n"
            "Messages: {message_count}"
        ),
        
        # Buttons
        "btn_call_support": "📞 Call support",
        "btn_buy": "💳 Buy / Top up balance",
        "btn_faq": "❓ FAQ",
        "btn_change_language": "🌐 Change language",
        "btn_rate_good": "👍 Good",
        "btn_rate_bad": "👎 Bad",
        "btn_close_ticket": "✅ Close ticket",
        "btn_reopen_ticket": "🔄 Reopen",
        
        # Priorities
        "priority_high": "🔴 High",
        "priority_medium": "🟡 Medium",
        "priority_low": "🟢 Low",
    }


class I18n:
    """Класс для работы с переводами"""
    
    def __init__(self):
        self.translations = {
            'ru': Translations.RU,
            'en': Translations.EN
        }
        self.default_language = 'ru'
    
    def get(self, key: str, language: str = None, **kwargs) -> str:
        """
        Получить перевод по ключу
        
        Args:
            key: ключ перевода
            language: язык (ru/en)
            **kwargs: параметры для форматирования строки
        
        Returns:
            Переведённая строка
        """
        if language is None:
            language = self.default_language
        
        if language not in self.translations:
            language = self.default_language
        
        text = self.translations[language].get(key, key)
        
        if kwargs:
            try:
                return text.format(**kwargs)
            except KeyError:
                return text
        
        return text
    
    def get_languages(self):
        """Получить список доступных языков"""
        return list(self.translations.keys())


# Глобальный экземпляр
i18n = I18n()
