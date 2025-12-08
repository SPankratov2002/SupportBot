"""
Скрипт миграции базы данных из старой версии в новую
"""
import sqlite3
import os
import shutil
from datetime import datetime
from contextlib import closing


def backup_database(db_path: str) -> str:
    """Создание резервной копии БД"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{db_path}.backup_{timestamp}"
    
    if os.path.exists(db_path):
        shutil.copy2(db_path, backup_path)
        print(f"✅ Резервная копия создана: {backup_path}")
        return backup_path
    else:
        print(f"⚠️  База данных {db_path} не найдена")
        return None


def migrate_database(db_path: str = "support.db"):
    """Миграция базы данных"""
    print("🔄 Начало миграции базы данных...")
    
    # Создаем backup
    backup_path = backup_database(db_path)
    
    try:
        with closing(sqlite3.connect(db_path)) as db:
            with closing(db.cursor()) as cursor:
                # Проверяем существующие колонки в tickets
                cursor.execute("PRAGMA table_info(tickets)")
                existing_columns = {row[1] for row in cursor.fetchall()}
                
                print(f"📋 Существующие колонки в tickets: {existing_columns}")
                
                # Добавляем новые колонки, если их нет
                if 'priority' not in existing_columns:
                    print("➕ Добавление колонки 'priority'...")
                    cursor.execute("ALTER TABLE tickets ADD COLUMN priority TEXT DEFAULT 'medium'")
                    print("✅ Колонка 'priority' добавлена")
                
                if 'rating' not in existing_columns:
                    print("➕ Добавление колонки 'rating'...")
                    cursor.execute("ALTER TABLE tickets ADD COLUMN rating INTEGER")
                    print("✅ Колонка 'rating' добавлена")
                
                # Создаем новые таблицы, если их нет
                print("➕ Создание таблицы 'users'...")
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        language TEXT DEFAULT 'ru',
                        last_message_time TIMESTAMP,
                        message_count INTEGER DEFAULT 0,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                print("✅ Таблица 'users' создана")
                
                print("➕ Создание таблицы 'templates'...")
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS templates (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT UNIQUE NOT NULL,
                        text TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                print("✅ Таблица 'templates' создана")
                
                print("➕ Создание таблицы 'faq'...")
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
                print("✅ Таблица 'faq' создана")
                
                # Создаем индексы
                print("➕ Создание индексов...")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_tickets_priority ON tickets(priority)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_messages_text ON messages(message_text)")
                cursor.execute("CREATE INDEX IF NOT EXISTS idx_faq_keywords ON faq(keywords)")
                print("✅ Индексы созданы")
                
                # Миграция данных пользователей из старой структуры
                print("📊 Миграция данных пользователей...")
                cursor.execute("""
                    INSERT OR IGNORE INTO users (user_id, created_at)
                    SELECT DISTINCT user_id, MIN(created_at)
                    FROM tickets
                    GROUP BY user_id
                """)
                migrated_users = cursor.rowcount
                print(f"✅ Мигрировано пользователей: {migrated_users}")
                
                # Добавляем базовые FAQ
                print("➕ Добавление базовых FAQ...")
                faqs = [
                    (
                        "Как связаться с поддержкой?",
                        "Просто напишите ваш вопрос в этот чат, и мы ответим вам в ближайшее время.",
                        "поддержка, связь, контакты",
                        "ru"
                    ),
                    (
                        "Какие способы оплаты доступны?",
                        "Мы принимаем: СБП, USDT (TRC20/TON), TRX, TON, LTC, XMR, @send",
                        "оплата, способы, методы, платеж",
                        "ru"
                    ),
                    (
                        "How to contact support?",
                        "Just write your question in this chat and we will respond to you shortly.",
                        "support, contact, help",
                        "en"
                    ),
                    (
                        "What payment methods are available?",
                        "We accept: SBP, USDT (TRC20/TON), TRX, TON, LTC, XMR, @send",
                        "payment, methods, ways",
                        "en"
                    )
                ]
                
                for question, answer, keywords, lang in faqs:
                    cursor.execute("""
                        INSERT OR IGNORE INTO faq(question, answer, keywords, language)
                        VALUES (?, ?, ?, ?)
                    """, (question, answer, keywords, lang))
                
                print(f"✅ Добавлено FAQ: {len(faqs)}")
                
                # Сохраняем изменения
                db.commit()
                
                print("\n✅ Миграция успешно завершена!")
                print(f"💾 Резервная копия сохранена: {backup_path}")
                
    except Exception as e:
        print(f"\n❌ Ошибка миграции: {e}")
        if backup_path and os.path.exists(backup_path):
            print(f"⚠️  Вы можете восстановить базу данных из резервной копии: {backup_path}")
        raise


if __name__ == "__main__":
    import sys
    
    db_path = sys.argv[1] if len(sys.argv) > 1 else "support.db"
    
    print("="*60)
    print("  МИГРАЦИЯ БАЗЫ ДАННЫХ SUPPORTBOT")
    print("="*60)
    print(f"\nБаза данных: {db_path}\n")
    
    if not os.path.exists(db_path):
        print(f"⚠️  База данных {db_path} не существует.")
        print("При первом запуске бота она будет создана автоматически.")
        sys.exit(0)
    
    response = input("Продолжить миграцию? (yes/no): ")
    if response.lower() in ['yes', 'y', 'да', 'д']:
        migrate_database(db_path)
    else:
        print("Миграция отменена.")
