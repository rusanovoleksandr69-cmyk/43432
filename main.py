from flask import Flask, render_template, session, redirect, url_for
from config import Config
from database import init_db, db
from domain import user, daily_note, email_verification
from domain.user import User
from domain.daily_note import DailyNote
from domain.email_verification import EmailVerification
from domain.chat_session import ChatSession, ChatMessage  # ← нові моделі

app = Flask(__name__)
app.config.from_object(Config)
init_db(app)

from controllers import auth_bp, note_bp, user_bp, admin_bp, ai_bp
app.register_blueprint(auth_bp)
app.register_blueprint(note_bp)
app.register_blueprint(user_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(ai_bp)

# ---- Flask-Admin ----
if app.config.get('DEBUG'):
    try:
        from flask_admin import Admin
        from flask_admin.contrib.sqla import ModelView

        class SecureModelView(ModelView):
            can_delete = True
            can_edit   = True
            can_create = True
            page_size  = 50

            def is_accessible(self):
                from flask import session as flask_session
                user_id = flask_session.get('user_id')
                if not user_id:
                    return False
                from container import container
                u = container.user_service.get_user(int(user_id))
                return u is not None and u.is_admin

        admin_panel = Admin(
            app, name='📔 Diary DB Admin',
            template_mode='bootstrap4', url='/dbadmin', endpoint='dbadmin',
        )
        admin_panel.add_view(SecureModelView(User,        db.session, name='Користувачі', endpoint='admin_users'))
        admin_panel.add_view(SecureModelView(DailyNote,   db.session, name='Нотатки',     endpoint='admin_notes'))
        admin_panel.add_view(SecureModelView(EmailVerification, db.session, name='Верифікації', endpoint='admin_verif'))
        admin_panel.add_view(SecureModelView(ChatSession, db.session, name='Чат-сесії',   endpoint='admin_chats'))
        admin_panel.add_view(SecureModelView(ChatMessage, db.session, name='Повідомлення',endpoint='admin_msgs'))
        print("🛠  Flask-Admin: http://localhost:5000/dbadmin/")
    except ImportError:
        print("⚠️  flask_admin не встановлений.")


@app.context_processor
def inject_user():
    user_id       = session.get('user_id')
    profile_photo = None
    is_admin      = False
    if user_id:
        from container import container
        u = container.user_service.get_user(int(user_id))
        if u:
            profile_photo = u.profile_photo
            is_admin      = u.is_admin
    return {
        'logged_in':     user_id is not None,
        'user_id':       user_id,
        'username':      session.get('username'),
        'profile_photo': profile_photo,
        'is_admin':      is_admin,
    }


@app.route('/')
def index():
    if session.get('user_id'):
        return redirect(url_for('notes.calendar_page'))
    return redirect(url_for('auth.login'))


@app.route('/health')
def health():
    return {'status': 'ok'}, 200


@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_error(e):
    db.session.rollback()
    return render_template('500.html'), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)