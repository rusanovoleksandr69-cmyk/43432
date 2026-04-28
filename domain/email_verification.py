from database.db_context import db
from datetime import datetime, timedelta
import random
import string

class EmailVerification(db.Model):
    """Модель для верифікації email"""
    __tablename__ = 'email_verifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    verification_code = db.Column(db.String(6), nullable=False)  # 6-значний код
    is_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, default=lambda: datetime.utcnow() + timedelta(minutes=15))
    
    def __repr__(self):
        return f'<EmailVerification user_id={self.user_id}>'
    
    @staticmethod
    def generate_code():
        """Генерує 6-значний код"""
        return ''.join(random.choices(string.digits, k=6))
    
    def is_expired(self):
        """Перевіряє чи з'ліг код"""
        return datetime.utcnow() > self.expires_at
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat(),
            'expires_at': self.expires_at.isoformat()
        }