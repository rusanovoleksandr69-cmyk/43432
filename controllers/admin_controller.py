from flask import Blueprint, render_template, jsonify, session
from business_logic.user_service import UserService
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def _svc() -> UserService:
    from container import container
    return container.user_service


def admin_required(f):
    """
    Декоратор — перевіряє що користувач залогінений І є адміном.
    Якщо ні — повертає 403.
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        user_id = session.get('user_id')
        if not user_id:
            return jsonify({'success': False, 'message': '❌ Не залогінені'}), 401

        user = _svc().get_user(int(user_id))
        if not user or not user.is_admin:
            return jsonify({'success': False, 'message': '❌ Доступ заборонено'}), 403

        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/', methods=['GET'])
@admin_required
def admin_panel():
    """Головна сторінка адмін панелі."""
    return render_template('admin.html')


@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    """API: список всіх користувачів."""
    result = _svc().get_all_users(int(session['user_id']))
    return jsonify(result), 200 if result['success'] else 403


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id: int):
    """API: видалення користувача за ID."""
    result = _svc().delete_user(int(session['user_id']), user_id)
    return jsonify(result), 200 if result['success'] else 400