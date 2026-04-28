from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from business_logic.note_service import NoteService
from business_logic.user_service import UserService
from functools import wraps

note_bp = Blueprint('notes', __name__, url_prefix='/api/notes')


def _note_svc() -> NoteService:
    from container import container
    return container.note_service

def _user_svc() -> UserService:
    from container import container
    return container.user_service


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('user_id'):
            return jsonify({'success': False, 'message': '❌ Не залогені'}), 401
        return f(*args, **kwargs)
    return decorated


@note_bp.route('/calendar', methods=['GET'])
def calendar_page():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('auth.login'))
    user = _user_svc().get_user(int(user_id))
    if not user:
        return redirect(url_for('auth.login'))
    if not user.is_verified:
        return redirect(f'/auth/verify-email?user_id={user.id}')
    return render_template('calendar.html', user=user.to_dict())


@note_bp.route('/', methods=['POST'])
@login_required
def create_or_update_note():
    data     = request.get_json()
    note_date = data.get('note_date')
    content  = data.get('content', '').strip()
    if not note_date:
        return jsonify({'success': False, 'message': '❌ Дата не вказана'}), 400
    result = _note_svc().create_or_update_note(int(session['user_id']), note_date, content)
    return jsonify(result), 200 if result['success'] else 400


@note_bp.route('/<note_date>', methods=['GET'])
@login_required
def get_note(note_date):
    result = _note_svc().get_note(int(session['user_id']), note_date)
    return jsonify(result), 200


@note_bp.route('/month/<int:year>/<int:month>', methods=['GET'])
@login_required
def get_month_notes(year, month):
    result = _note_svc().get_month_notes(int(session['user_id']), year, month)
    return jsonify(result), 200


@note_bp.route('/<note_date>', methods=['DELETE'])
@login_required
def delete_note(note_date):
    result = _note_svc().delete_note(int(session['user_id']), note_date)
    return jsonify(result), 200 if result['success'] else 404


@note_bp.route('/all', methods=['GET'])
@login_required
def get_all_notes():
    result = _note_svc().get_user_all_notes(int(session['user_id']))
    return jsonify(result), 200

# Раніше тут була функція setup_note_listeners() — видалили разом з mediator