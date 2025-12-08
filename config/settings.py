import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # Токен и админ
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    ADMIN_ID: int = int(os.getenv("ADMIN_ID", "0"))
    
    # База данных
    DB_PATH: str = os.getenv("DB_PATH", "support.db")
    
    # Логирование
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_DIR: str = os.getenv("LOG_DIR", "logs")
    
    # Rate limiting
    RATE_LIMIT_MESSAGES: int = int(os.getenv("RATE_LIMIT_MESSAGES", "5"))
    RATE_LIMIT_WINDOW: int = int(os.getenv("RATE_LIMIT_WINDOW", "60"))  # секунды
    
    # Webhook (для production)
    USE_WEBHOOK: bool = os.getenv("USE_WEBHOOK", "false").lower() == "true"
    WEBHOOK_HOST: str = os.getenv("WEBHOOK_HOST", "")
    WEBHOOK_PATH: str = os.getenv("WEBHOOK_PATH", "/webhook")
    WEBHOOK_PORT: int = int(os.getenv("WEBHOOK_PORT", "8443"))
    
    # SSL сертификаты (опционально, для webhook)
    SSL_CERT: str = os.getenv("SSL_CERT", "")
    SSL_PRIV: str = os.getenv("SSL_PRIV", "")
    
    def __post_init__(self):
        if not self.BOT_TOKEN or not self.ADMIN_ID:
            raise ValueError("Необходимо указать BOT_TOKEN и ADMIN_ID в файле .env")


settings = Settings()

if not settings.BOT_TOKEN or not settings.ADMIN_ID:
    raise ValueError("Необходимо указать BOT_TOKEN и ADMIN_ID в файле .env")
