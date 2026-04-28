from repositories.note_repository import NoteRepository
from datetime import datetime, date


class NoteService:

    def __init__(self, note_repository: NoteRepository):
        # Раніше: self.note_repo = NoteRepository() — сам створював
        self.note_repo = note_repository

    def create_or_update_note(self, user_id, note_date, content) -> dict:
        if isinstance(note_date, str):
            note_date = datetime.fromisoformat(note_date).date()

        if note_date > date.today():
            return {'success': False, 'message': '❌ Не можна писати в майбутньому'}

        note = self.note_repo.create_or_update_note(user_id, note_date, content)
        # Раніше тут був: mediator.emit('note_saved', ...) — більше не потрібен
        return {'success': True, 'message': '✅ Збережено', 'note': note.to_dict()}

    def get_note(self, user_id, note_date) -> dict:
        if isinstance(note_date, str):
            note_date = datetime.fromisoformat(note_date).date()
        note = self.note_repo.get_note_by_date(user_id, note_date)
        return {'success': True, 'note': note.to_dict() if note else None}

    def get_month_notes(self, user_id, year, month) -> dict:
        notes = self.note_repo.get_notes_by_month(user_id, year, month)
        return {
            'success': True,
            'notes': [n.to_dict() for n in notes],
            'count': len(notes)
        }

    def delete_note(self, user_id, note_date) -> dict:
        if isinstance(note_date, str):
            note_date = datetime.fromisoformat(note_date).date()
        success = self.note_repo.delete_note_by_date(user_id, note_date)
        # Раніше тут був: mediator.emit('note_deleted', ...) — більше не потрібен
        if success:
            return {'success': True, 'message': '✅ Видалено'}
        return {'success': False, 'message': '❌ Нотатку не знайдено'}

    def get_user_all_notes(self, user_id) -> dict:
        notes = self.note_repo.get_notes_by_user(user_id)
        return {
            'success': True,
            'notes': [n.to_dict() for n in notes],
            'count': len(notes)
        }