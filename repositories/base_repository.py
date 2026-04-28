from database.db_context import db

class BaseRepository:
    """Базовий клас для всіх репозиторіїв"""
    
    def __init__(self, model):
        self.model = model
    
    def create(self, **kwargs):
        """Створює новий запис"""
        obj = self.model(**kwargs)
        db.session.add(obj)
        db.session.commit()
        return obj
    
    def get_by_id(self, id):
        """Отримує запис за ID"""
        return db.session.get(self.model, id)
    
    def get_all(self):
        """Отримує всі записи"""
        return self.model.query.all()
    
    def update(self, id, **kwargs):
        """Оновлює запис"""
        obj = self.get_by_id(id)
        if obj:
            for key, value in kwargs.items():
                setattr(obj, key, value)
            db.session.commit()
            return obj
        return None
    
    def delete(self, id):
        """Видаляє запис"""
        obj = self.get_by_id(id)
        if obj:
            db.session.delete(obj)
            db.session.commit()
            return True
        return False
    
    def commit(self):
        """Зберігає зміни"""
        db.session.commit()