from database.db_context import db
from datetime import datetime

class DailyNote(db.Model):
    """Модель щоденної нотатки"""
    __tablename__ = 'daily_notes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    note_date = db.Column(db.Date, nullable=False)  # Дата нотатки
    content = db.Column(db.Text, nullable=True)  # Текст нотатки
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<DailyNote {self.note_date} by {self.user_id}>'
    
    def to_dict(self):
        """Перетворення на словник для JSON"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'note_date': self.note_date.isoformat(),
            'content': self.content,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }