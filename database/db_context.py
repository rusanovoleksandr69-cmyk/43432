import os
from pathlib import Path
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    """Ініціалізація бази даних"""

    # Хочемо використовувати строго контролюємий файл у папці database
    db_dir = Path(app.root_path) / 'database'
    db_path = db_dir / 'diary.db'

    if not db_dir.exists():
        os.makedirs(db_dir, exist_ok=True)
        print(f"📁 Створено директорію для БД: {db_dir}")

    # Якщо є старий файл instance/diary.db, але нового ще немає - копіюємо
    old_db = Path(app.root_path) / 'instance' / 'diary.db'
    if old_db.exists() and not db_path.exists():
        import shutil
        shutil.copy(old_db, db_path)
        print(f"📦 Старий файл {old_db} скопійовано у новий {db_path}")

    # Створюємо порожній файл .db, якщо його немає
    if not db_path.exists():
        db_path.touch()
        print(f"🆕 Файл бази даних створено: {db_path}")

    # Приводимо URI до абсолютного шляху, щоб SQLAlchemy нікуди не «йшов не туди»
    absolute_uri = f"sqlite:///{db_path.as_posix()}"
    app.config['SQLALCHEMY_DATABASE_URI'] = absolute_uri

    db.init_app(app)

    with app.app_context():
        db.create_all()
        print("✅ База даних ініціалізована!")
        print(f"📌 Використовується файл БД: {db_path}")