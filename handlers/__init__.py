from .user import user_router, setup_user_handlers
from .admin import admin_router, setup_admin_handlers
from .callbacks import callback_router, setup_callback_handlers

__all__ = [
    'user_router',
    'admin_router',
    'callback_router',
    'setup_user_handlers',
    'setup_admin_handlers',
    'setup_callback_handlers'
]
