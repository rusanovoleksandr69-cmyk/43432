from flask import Blueprint, request, jsonify, session
from functools import wraps
from database.db_context import db
from domain.chat_session import ChatSession, ChatMessage
from datetime import datetime

ai_bp = Blueprint('ai', __name__, url_prefix='/ai')


def _svc():
    from container import container
    return container.ai_service


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('user_id'):
            return jsonify({'success': False, 'message': '❌ Не залогінені'}), 401
        return f(*args, **kwargs)
    return decorated


# ── Статус ────────────────────────────────────────────────────────────────

@ai_bp.route('/status', methods=['GET'])
@login_required
def status():
    result = _svc().check_status()
    return jsonify(result), 200


# ── Сесії чату ────────────────────────────────────────────────────────────

@ai_bp.route('/sessions', methods=['GET'])
@login_required
def get_sessions():
    """Список всіх чат-сесій юзера."""
    user_id  = int(session['user_id'])
    sessions = (ChatSession.query
                .filter_by(user_id=user_id)
                .order_by(ChatSession.updated_at.desc())
                .all())
    return jsonify({'success': True, 'sessions': [s.to_dict() for s in sessions]}), 200


@ai_bp.route('/sessions', methods=['POST'])
@login_required
def create_session():
    """Створити новий чат."""
    user_id = int(session['user_id'])
    data    = request.get_json() or {}
    title   = data.get('title', 'Новий чат').strip() or 'Новий чат'

    chat = ChatSession(user_id=user_id, title=title)
    db.session.add(chat)
    db.session.commit()
    return jsonify({'success': True, 'session': chat.to_dict()}), 200


@ai_bp.route('/sessions/<int:session_id>', methods=['DELETE'])
@login_required
def delete_session(session_id):
    """Видалити сесію."""
    user_id = int(session['user_id'])
    chat    = ChatSession.query.filter_by(id=session_id, user_id=user_id).first()
    if not chat:
        return jsonify({'success': False, 'message': '❌ Не знайдено'}), 404
    db.session.delete(chat)
    db.session.commit()
    return jsonify({'success': True}), 200


@ai_bp.route('/sessions/<int:session_id>/rename', methods=['POST'])
@login_required
def rename_session(session_id):
    """Перейменувати сесію."""
    user_id = int(session['user_id'])
    chat    = ChatSession.query.filter_by(id=session_id, user_id=user_id).first()
    if not chat:
        return jsonify({'success': False, 'message': '❌ Не знайдено'}), 404
    data       = request.get_json() or {}
    chat.title = data.get('title', chat.title).strip() or chat.title
    db.session.commit()
    return jsonify({'success': True, 'session': chat.to_dict()}), 200


@ai_bp.route('/sessions/<int:session_id>/messages', methods=['GET'])
@login_required
def get_messages(session_id):
    """Повідомлення сесії."""
    user_id = int(session['user_id'])
    chat    = ChatSession.query.filter_by(id=session_id, user_id=user_id).first()
    if not chat:
        return jsonify({'success': False, 'message': '❌ Не знайдено'}), 404
    return jsonify({'success': True, 'messages': [m.to_dict() for m in chat.messages]}), 200


# ── Чат ───────────────────────────────────────────────────────────────────

@ai_bp.route('/chat', methods=['POST'])
@login_required
def chat():
    """
    POST /ai/chat
    Body: { "message": "...", "session_id": 1 }
    Зберігає повідомлення в БД і повертає відповідь.
    """
    data       = request.get_json() or {}
    message    = data.get('message', '').strip()
    session_id = data.get('session_id')

    if not message:
        return jsonify({'success': False, 'reply': '❌ Порожнє повідомлення'}), 400

    user_id = int(session['user_id'])

    # Знаходимо або створюємо сесію
    if session_id:
        chat_session = ChatSession.query.filter_by(id=session_id, user_id=user_id).first()
    else:
        chat_session = None

    if not chat_session:
        # Автоматично створюємо нову сесію
        chat_session = ChatSession(user_id=user_id, title='Новий чат')
        db.session.add(chat_session)
        db.session.commit()

    # Збираємо історію з БД
    history = [
        {'role': m.role, 'content': m.content}
        for m in chat_session.messages
    ]

    # Отримуємо відповідь від Gemini
    result = _svc().chat(
        user_id=user_id,
        message=message,
        history=history,
    )

    if result['success']:
        # Зберігаємо обидва повідомлення в БД
        db.session.add(ChatMessage(
            session_id=chat_session.id, role='user', content=message
        ))
        db.session.add(ChatMessage(
            session_id=chat_session.id, role='assistant', content=result['reply']
        ))

        # Оновлюємо час і заголовок (перше повідомлення = заголовок)
        chat_session.updated_at = datetime.utcnow()
        if chat_session.title == 'Новий чат' and len(chat_session.messages) == 0:
            # Перші ~40 символів повідомлення як назва чату
            chat_session.title = message[:40] + ('...' if len(message) > 40 else '')

        db.session.commit()

    return jsonify({
        **result,
        'session_id': chat_session.id,
        'session':    chat_session.to_dict(),
    }), 200 if result['success'] else 500