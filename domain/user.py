from database.db_context import db
from datetime import datetime


class User(db.Model):
    __tablename__ = 'users'

    id          = db.Column(db.Integer, primary_key=True)
    username    = db.Column(db.String(80), unique=True, nullable=False)
    email       = db.Column(db.String(120), unique=True, nullable=False)
    password    = db.Column(db.String(255), nullable=False)
    is_verified = db.Column(db.Boolean, default=False)
    is_admin    = db.Column(db.Boolean, default=False)

    profile_photo  = db.Column(db.Text, nullable=True)
    bio            = db.Column(db.Text, nullable=True)
    location       = db.Column(db.String(100), nullable=True)
    birthday       = db.Column(db.String(20), nullable=True)
    gemini_api_key = db.Column(db.String(200), nullable=True)  # ← НОВЕ

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    notes = db.relationship(
        'DailyNote', backref='author', lazy=True, cascade='all, delete-orphan'
    )
    verifications = db.relationship(
        'EmailVerification', backref='user', lazy=True, cascade='all, delete-orphan'
    )

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        return {
            'id':             self.id,
            'username':       self.username,
            'email':          self.email,
            'is_verified':    self.is_verified,
            'is_admin':       self.is_admin,
            'profile_photo':  self.profile_photo,
            'bio':            self.bio,
            'location':       self.location,
            'birthday':       self.birthday,
            'has_gemini_key': bool(self.gemini_api_key),  # ← не віддаємо сам ключ у JSON
            'created_at':     self.created_at.isoformat(),
        }