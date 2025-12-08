import sqlite3
import logging
from contextlib import closing
from datetime import datetime
from typing import Optional, List
from .models import Ticket, Message

logger = logging.getLogger(__name__)


class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Инициализация базы данных с расширенной схемой"""
        with closing(sqlite3.connect(self.db_path)) as db:
            with closing(db.cursor()) as cursor:
                # Таблица тикетов
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS tickets (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        admin_msg_id INTEGER NOT NULL,
                        status TEXT DEFAULT 'открыт',
                        priority TEXT DEFAULT 'medium',
                        rating INTEGER,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        closed_at TIMESTAMP
                    )
                """)
                
                # Таблица сообщений (история переписки)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS messages (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        ticket_id INTEGER NOT NULL,
                        user_id INTEGER NOT NULL,
                        message_text TEXT,
                        media_type TEXT,
                        media_file_id TEXT,
                        is_from_admin BOOLEAN DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (ticket_id) REFERENCES tickets(id)
                    )
                """)
                
                # Таблица пользователей (для языка и настроек)
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        language TEXT DEFAULT 'ru',
                        last_message_time TIMESTAMP,
                        message_count INTEGER DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Таблица шаблонов ответов
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS templates (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT UNIQUE NOT NULL,
                        text TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Таблица FAQ
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS faq (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        question TEXT NOT NULL,
                        answer TEXT NOT NULL,
                        keywords TEXT,
                        language TEXT DEFAULT 'ru',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Индексы для быстрого поиска
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_tickets_user_id ON tickets(user_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_tickets_admin_msg_id ON tickets(admin_msg_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_tickets_priority ON tickets(priority)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_ticket_id ON messages(ticket_id)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_text ON messages(message_text)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_faq_keywords ON faq(keywords)")
                
                db.commit()
        logger.info("База данных инициализирована")
    
    def create_ticket(self, user_id: int, admin_msg_id: int, status: str = "открыт") -> int:
        """Создание нового тикета"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute(
                        "INSERT INTO tickets(user_id, admin_msg_id, status) VALUES (?, ?, ?)",
                        (user_id, admin_msg_id, status)
                    )
                    db.commit()
                    ticket_id = cursor.lastrowid
                    logger.info(f"Тикет создан: id={ticket_id}, user_id={user_id}")
                    return ticket_id
        except Exception as e:
            logger.error(f"Ошибка создания тикета: {e}")
            raise
    
    def add_message(self, ticket_id: int, user_id: int, message_text: Optional[str] = None,
                    media_type: Optional[str] = None, media_file_id: Optional[str] = None,
                    is_from_admin: bool = False):
        """Добавление сообщения в историю"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute("""
                        INSERT INTO messages(ticket_id, user_id, message_text, media_type, 
                                           media_file_id, is_from_admin)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (ticket_id, user_id, message_text, media_type, media_file_id, is_from_admin))
                    db.commit()
                    logger.info(f"Сообщение добавлено в тикет {ticket_id}")
        except Exception as e:
            logger.error(f"Ошибка добавления сообщения: {e}")
    
    def get_ticket_by_admin_msg(self, admin_msg_id: int) -> Optional[Ticket]:
        """Получение тикета по ID сообщения админа"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                db.row_factory = sqlite3.Row
                with closing(db.cursor()) as cursor:
                    cursor.execute(
                        "SELECT * FROM tickets WHERE admin_msg_id = ? ORDER BY id DESC LIMIT 1",
                        (admin_msg_id,)
                    )
                    row = cursor.fetchone()
                    if row:
                        return Ticket(
                            id=row['id'],
                            user_id=row['user_id'],
                            admin_msg_id=row['admin_msg_id'],
                            status=row['status'],
                            created_at=datetime.fromisoformat(row['created_at']),
                            closed_at=datetime.fromisoformat(row['closed_at']) if row['closed_at'] else None
                        )
                    return None
        except Exception as e:
            logger.error(f"Ошибка получения тикета: {e}")
            return None
    
    def get_ticket_by_id(self, ticket_id: int) -> Optional[Ticket]:
        """Получение тикета по ID"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                db.row_factory = sqlite3.Row
                with closing(db.cursor()) as cursor:
                    cursor.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,))
                    row = cursor.fetchone()
                    if row:
                        return Ticket(
                            id=row['id'],
                            user_id=row['user_id'],
                            admin_msg_id=row['admin_msg_id'],
                            status=row['status'],
                            created_at=datetime.fromisoformat(row['created_at']),
                            closed_at=datetime.fromisoformat(row['closed_at']) if row['closed_at'] else None
                        )
                    return None
        except Exception as e:
            logger.error(f"Ошибка получения тикета по ID: {e}")
            return None
    
    def update_ticket_status(self, ticket_id: int, status: str):
        """Обновление статуса тикета"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    closed_at = datetime.now().isoformat() if status == "закрыт" else None
                    cursor.execute(
                        "UPDATE tickets SET status = ?, closed_at = ? WHERE id = ?",
                        (status, closed_at, ticket_id)
                    )
                    db.commit()
                    logger.info(f"Статус тикета {ticket_id} обновлен на {status}")
        except Exception as e:
            logger.error(f"Ошибка обновления статуса: {e}")
    
    def get_user_tickets(self, user_id: int, limit: int = 10) -> List[Ticket]:
        """Получение последних тикетов пользователя"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                db.row_factory = sqlite3.Row
                with closing(db.cursor()) as cursor:
                    cursor.execute(
                        "SELECT * FROM tickets WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
                        (user_id, limit)
                    )
                    rows = cursor.fetchall()
                    return [
                        Ticket(
                            id=row['id'],
                            user_id=row['user_id'],
                            admin_msg_id=row['admin_msg_id'],
                            status=row['status'],
                            created_at=datetime.fromisoformat(row['created_at']),
                            closed_at=datetime.fromisoformat(row['closed_at']) if row['closed_at'] else None
                        )
                        for row in rows
                    ]
        except Exception as e:
            logger.error(f"Ошибка получения тикетов пользователя: {e}")
            return []
    
    def get_ticket_messages(self, ticket_id: int) -> List[Message]:
        """Получение всех сообщений тикета"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                db.row_factory = sqlite3.Row
                with closing(db.cursor()) as cursor:
                    cursor.execute(
                        "SELECT * FROM messages WHERE ticket_id = ? ORDER BY created_at ASC",
                        (ticket_id,)
                    )
                    rows = cursor.fetchall()
                    return [
                        Message(
                            id=row['id'],
                            ticket_id=row['ticket_id'],
                            user_id=row['user_id'],
                            message_text=row['message_text'],
                            media_type=row['media_type'],
                            media_file_id=row['media_file_id'],
                            is_from_admin=bool(row['is_from_admin']),
                            created_at=datetime.fromisoformat(row['created_at'])
                        )
                        for row in rows
                    ]
        except Exception as e:
            logger.error(f"Ошибка получения сообщений тикета: {e}")
            return []
    
    def get_message_count(self, ticket_id: int) -> int:
        """Получение количества сообщений в тикете"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute("SELECT COUNT(*) FROM messages WHERE ticket_id = ?", (ticket_id,))
                    return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Ошибка подсчета сообщений: {e}")
            return 0
    
    # === Методы для работы с пользователями ===
    
    def get_user_language(self, user_id: int) -> str:
        """Получение языка пользователя"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute("SELECT language FROM users WHERE user_id = ?", (user_id,))
                    row = cursor.fetchone()
                    return row[0] if row else 'ru'
        except Exception as e:
            logger.error(f"Ошибка получения языка: {e}")
            return 'ru'
    
    def set_user_language(self, user_id: int, language: str):
        """Установка языка пользователя"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute("""
                        INSERT INTO users(user_id, language) VALUES (?, ?)
                        ON CONFLICT(user_id) DO UPDATE SET language = ?
                    """, (user_id, language, language))
                    db.commit()
                    logger.info(f"Язык пользователя {user_id} установлен: {language}")
        except Exception as e:
            logger.error(f"Ошибка установки языка: {e}")
    
    def check_rate_limit(self, user_id: int, max_messages: int = 5, time_window: int = 60) -> tuple[bool, int]:
        """
        Проверка rate limit
        Returns: (allowed: bool, seconds_to_wait: int)
        """
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    now = datetime.now()
                    cursor.execute("""
                        SELECT last_message_time, message_count FROM users WHERE user_id = ?
                    """, (user_id,))
                    row = cursor.fetchone()
                    
                    if not row:
                        # Новый пользователь
                        cursor.execute("""
                            INSERT INTO users(user_id, last_message_time, message_count)
                            VALUES (?, ?, 1)
                        """, (user_id, now.isoformat()))
                        db.commit()
                        return True, 0
                    
                    last_time = datetime.fromisoformat(row[0]) if row[0] else None
                    count = row[1] or 0
                    
                    if not last_time:
                        # Первое сообщение
                        cursor.execute("""
                            UPDATE users SET last_message_time = ?, message_count = 1
                            WHERE user_id = ?
                        """, (now.isoformat(), user_id))
                        db.commit()
                        return True, 0
                    
                    time_diff = (now - last_time).total_seconds()
                    
                    if time_diff > time_window:
                        # Окно прошло, сбрасываем счетчик
                        cursor.execute("""
                            UPDATE users SET last_message_time = ?, message_count = 1
                            WHERE user_id = ?
                        """, (now.isoformat(), user_id))
                        db.commit()
                        return True, 0
                    
                    if count >= max_messages:
                        # Превышен лимит
                        seconds_to_wait = int(time_window - time_diff)
                        return False, seconds_to_wait
                    
                    # Увеличиваем счетчик
                    cursor.execute("""
                        UPDATE users SET message_count = message_count + 1
                        WHERE user_id = ?
                    """, (user_id,))
                    db.commit()
                    return True, 0
                    
        except Exception as e:
            logger.error(f"Ошибка проверки rate limit: {e}")
            return True, 0  # В случае ошибки разрешаем
    
    # === Методы для работы с приоритетами ===
    
    def set_ticket_priority(self, ticket_id: int, priority: str):
        """Установка приоритета тикета"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute(
                        "UPDATE tickets SET priority = ? WHERE id = ?",
                        (priority, ticket_id)
                    )
                    db.commit()
                    logger.info(f"Приоритет тикета {ticket_id} установлен: {priority}")
        except Exception as e:
            logger.error(f"Ошибка установки приоритета: {e}")
    
    def set_ticket_rating(self, ticket_id: int, rating: int):
        """Установка рейтинга тикета (1-5)"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute(
                        "UPDATE tickets SET rating = ? WHERE id = ?",
                        (rating, ticket_id)
                    )
                    db.commit()
                    logger.info(f"Рейтинг тикета {ticket_id}: {rating}")
        except Exception as e:
            logger.error(f"Ошибка установки рейтинга: {e}")
    
    # === Методы для работы с шаблонами ===
    
    def get_templates(self) -> List[tuple]:
        """Получение всех шаблонов"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute("SELECT name, text FROM templates ORDER BY name")
                    return cursor.fetchall()
        except Exception as e:
            logger.error(f"Ошибка получения шаблонов: {e}")
            return []
    
    def save_template(self, name: str, text: str):
        """Сохранение шаблона"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute("""
                        INSERT INTO templates(name, text) VALUES (?, ?)
                        ON CONFLICT(name) DO UPDATE SET text = ?
                    """, (name, text, text))
                    db.commit()
                    logger.info(f"Шаблон '{name}' сохранён")
        except Exception as e:
            logger.error(f"Ошибка сохранения шаблона: {e}")
    
    def delete_template(self, name: str):
        """Удаление шаблона"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute("DELETE FROM templates WHERE name = ?", (name,))
                    db.commit()
                    logger.info(f"Шаблон '{name}' удалён")
        except Exception as e:
            logger.error(f"Ошибка удаления шаблона: {e}")
    
    def get_template(self, name: str) -> Optional[str]:
        """Получение текста шаблона"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute("SELECT text FROM templates WHERE name = ?", (name,))
                    row = cursor.fetchone()
                    return row[0] if row else None
        except Exception as e:
            logger.error(f"Ошибка получения шаблона: {e}")
            return None
    
    # === Методы для работы с FAQ ===
    
    def get_faq(self, language: str = 'ru') -> List[tuple]:
        """Получение всех FAQ для языка"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute(
                        "SELECT id, question, answer FROM faq WHERE language = ? ORDER BY id",
                        (language,)
                    )
                    return cursor.fetchall()
        except Exception as e:
            logger.error(f"Ошибка получения FAQ: {e}")
            return []
    
    def save_faq(self, question: str, answer: str, keywords: str = "", language: str = 'ru'):
        """Сохранение FAQ"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute("""
                        INSERT INTO faq(question, answer, keywords, language)
                        VALUES (?, ?, ?, ?)
                    """, (question, answer, keywords, language))
                    db.commit()
                    logger.info(f"FAQ сохранён: {question[:30]}...")
        except Exception as e:
            logger.error(f"Ошибка сохранения FAQ: {e}")
    
    def delete_faq(self, faq_id: int):
        """Удаление FAQ"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    cursor.execute("DELETE FROM faq WHERE id = ?", (faq_id,))
                    db.commit()
                    logger.info(f"FAQ {faq_id} удалён")
        except Exception as e:
            logger.error(f"Ошибка удаления FAQ: {e}")
    
    def search_faq(self, query: str, language: str = 'ru') -> List[tuple]:
        """Поиск по FAQ"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                with closing(db.cursor()) as cursor:
                    search_term = f"%{query}%"
                    cursor.execute("""
                        SELECT id, question, answer FROM faq
                        WHERE language = ? AND (
                            question LIKE ? OR answer LIKE ? OR keywords LIKE ?
                        )
                        ORDER BY id LIMIT 5
                    """, (language, search_term, search_term, search_term))
                    return cursor.fetchall()
        except Exception as e:
            logger.error(f"Ошибка поиска FAQ: {e}")
            return []
    
    # === Методы для поиска ===
    
    def search_tickets(self, query: str, limit: int = 20) -> List[Ticket]:
        """Поиск по тикетам"""
        try:
            with closing(sqlite3.connect(self.db_path)) as db:
                db.row_factory = sqlite3.Row
                with closing(db.cursor()) as cursor:
                    search_term = f"%{query}%"
                    cursor.execute("""
                        SELECT DISTINCT t.* FROM tickets t
                        LEFT JOIN messages m ON t.id = m.ticket_id
                        WHERE m.message_text LIKE ? OR t.user_id LIKE ?
                        ORDER BY t.created_at DESC LIMIT ?
                    """, (search_term, search_term, limit))
                    rows = cursor.fetchall()
                    return [
                        Ticket(
                            id=row['id'],
                            user_id=row['user_id'],
                            admin_msg_id=row['admin_msg_id'],
                            status=row['status'],
                            created_at=datetime.fromisoformat(row['created_at']),
                            closed_at=datetime.fromisoformat(row['closed_at']) if row['closed_at'] else None
                        )
                        for row in rows
                    ]
        except Exception as e:
            logger.error(f"Ошибка поиска тикетов: {e}")
            return []
