from domain.daily_note import DailyNote
from .base_repository import BaseRepository
from database.db_context import db
from datetime import datetime, date

class NoteRepository(BaseRepository):
    """Репозиторій для роботи з нотатками"""
    
    def __init__(self):
        super().__init__(DailyNote)
    
    def get_note_by_date(self, user_id, note_date):
        """Отримує нотатку на конкретну дату"""
        if isinstance(note_date, str):
            note_date = datetime.fromisoformat(note_date).date()
        return DailyNote.query.filter_by(user_id=user_id, note_date=note_date).first()
    
    def get_notes_by_month(self, user_id, year, month):
        """Отримує всі нотатки за місяць"""
        return DailyNote.query.filter(
            DailyNote.user_id == user_id,
            db.func.strftime('%Y-%m', DailyNote.note_date) == f'{year:04d}-{month:02d}'
        ).all()
    
    def get_notes_by_user(self, user_id):
        """Отримує всі нотатки користувача"""
        return DailyNote.query.filter_by(user_id=user_id).order_by(DailyNote.note_date.desc()).all()
    
    def create_or_update_note(self, user_id, note_date, content):
        """Створює нову нотатку або оновлює існуючу"""
        if isinstance(note_date, str):
            note_date = datetime.fromisoformat(note_date).date()
        
        note = self.get_note_by_date(user_id, note_date)
        
        if note:
            note.content = content
            note.updated_at = datetime.utcnow()
            self.commit()
            return note
        else:
            return self.create(user_id=user_id, note_date=note_date, content=content)
    
    def delete_note_by_date(self, user_id, note_date):
        """Видаляє нотатку на конкретну дату"""
        if isinstance(note_date, str):
            note_date = datetime.fromisoformat(note_date).date()
        
        note = self.get_note_by_date(user_id, note_date)
        if note:
            self.delete(note.id)
            return True
        return False