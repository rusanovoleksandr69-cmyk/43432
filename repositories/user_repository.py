from domain.user import User
from .base_repository import BaseRepository

class UserRepository(BaseRepository):
    """Репозиторій для роботи з користувачами"""
    
    def __init__(self):
        super().__init__(User)
    
    def get_by_username(self, username):
        """Отримує користувача за ім'ям"""
        return User.query.filter_by(username=username).first()
    
    def get_by_email(self, email):
        """Отримує користувача за email"""
        return User.query.filter_by(email=email).first()
    
    def get_by_username_or_email(self, username, email):
        """Отримує користувача за ім'ям або email"""
        return User.query.filter((User.username == username) | (User.email == email)).first()
    
    def user_exists(self, username, email):
        """Перевіряє чи користувач вже існує"""
        return self.get_by_username_or_email(username, email) is not None
    
    def get_verified_users(self):
        """Отримує всіх верифікованих користувачів"""
        return User.query.filter_by(is_verified=True).all()
    
    def mark_as_verified(self, user_id):
        """Позначає користувача як верифікованого"""
        return self.update(user_id, is_verified=True)