import unittest
import os
import tempfile
from datetime import datetime

from database import Database
from config.constants import TicketStatus


class TestDatabase(unittest.TestCase):
    def setUp(self):
        """Создание временной БД для тестов"""
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db = Database(self.temp_db.name)
    
    def tearDown(self):
        """Удаление временной БД после тестов"""
        if os.path.exists(self.temp_db.name):
            os.unlink(self.temp_db.name)
    
    def test_create_ticket(self):
        """Тест создания тикета"""
        ticket_id = self.db.create_ticket(user_id=123456, admin_msg_id=789, status=TicketStatus.OPEN)
        self.assertIsNotNone(ticket_id)
        self.assertGreater(ticket_id, 0)
    
    def test_get_ticket_by_admin_msg(self):
        """Тест получения тикета по admin_msg_id"""
        admin_msg_id = 999
        user_id = 123456
        
        ticket_id = self.db.create_ticket(user_id=user_id, admin_msg_id=admin_msg_id)
        ticket = self.db.get_ticket_by_admin_msg(admin_msg_id)
        
        self.assertIsNotNone(ticket)
        self.assertEqual(ticket.user_id, user_id)
        self.assertEqual(ticket.admin_msg_id, admin_msg_id)
        self.assertEqual(ticket.status, TicketStatus.OPEN)
    
    def test_get_ticket_by_id(self):
        """Тест получения тикета по ID"""
        ticket_id = self.db.create_ticket(user_id=123456, admin_msg_id=789)
        ticket = self.db.get_ticket_by_id(ticket_id)
        
        self.assertIsNotNone(ticket)
        self.assertEqual(ticket.id, ticket_id)
        self.assertEqual(ticket.user_id, 123456)
    
    def test_update_ticket_status(self):
        """Тест обновления статуса тикета"""
        ticket_id = self.db.create_ticket(user_id=123456, admin_msg_id=789)
        
        self.db.update_ticket_status(ticket_id, TicketStatus.IN_PROGRESS)
        ticket = self.db.get_ticket_by_id(ticket_id)
        self.assertEqual(ticket.status, TicketStatus.IN_PROGRESS)
        
        self.db.update_ticket_status(ticket_id, TicketStatus.CLOSED)
        ticket = self.db.get_ticket_by_id(ticket_id)
        self.assertEqual(ticket.status, TicketStatus.CLOSED)
        self.assertIsNotNone(ticket.closed_at)
    
    def test_add_message(self):
        """Тест добавления сообщения"""
        ticket_id = self.db.create_ticket(user_id=123456, admin_msg_id=789)
        
        self.db.add_message(
            ticket_id=ticket_id,
            user_id=123456,
            message_text="Тестовое сообщение",
            is_from_admin=False
        )
        
        messages = self.db.get_ticket_messages(ticket_id)
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0].message_text, "Тестовое сообщение")
        self.assertFalse(messages[0].is_from_admin)
    
    def test_add_message_with_media(self):
        """Тест добавления сообщения с медиа"""
        ticket_id = self.db.create_ticket(user_id=123456, admin_msg_id=789)
        
        self.db.add_message(
            ticket_id=ticket_id,
            user_id=123456,
            message_text="Фото",
            media_type="photo",
            media_file_id="ABC123",
            is_from_admin=False
        )
        
        messages = self.db.get_ticket_messages(ticket_id)
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0].media_type, "photo")
        self.assertEqual(messages[0].media_file_id, "ABC123")
    
    def test_get_user_tickets(self):
        """Тест получения тикетов пользователя"""
        user_id = 123456
        
        # Создаем несколько тикетов
        self.db.create_ticket(user_id=user_id, admin_msg_id=100)
        self.db.create_ticket(user_id=user_id, admin_msg_id=200)
        self.db.create_ticket(user_id=999999, admin_msg_id=300)
        
        tickets = self.db.get_user_tickets(user_id)
        self.assertEqual(len(tickets), 2)
        
        # Проверяем, что тикеты отсортированы по дате создания (новые первые)
        self.assertGreaterEqual(tickets[0].created_at, tickets[1].created_at)
    
    def test_get_message_count(self):
        """Тест подсчета сообщений в тикете"""
        ticket_id = self.db.create_ticket(user_id=123456, admin_msg_id=789)
        
        self.assertEqual(self.db.get_message_count(ticket_id), 0)
        
        self.db.add_message(ticket_id=ticket_id, user_id=123456, message_text="Сообщение 1")
        self.db.add_message(ticket_id=ticket_id, user_id=123456, message_text="Сообщение 2")
        self.db.add_message(ticket_id=ticket_id, user_id=999999, message_text="Ответ", is_from_admin=True)
        
        self.assertEqual(self.db.get_message_count(ticket_id), 3)


if __name__ == '__main__':
    unittest.main()
