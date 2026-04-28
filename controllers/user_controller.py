from flask import Blueprint, render_template, request, jsonify, session
from business_logic.user_service import UserService
from functools import wraps

user_bp = Blueprint('user', __name__, url_prefix='/user')


def _svc() -> UserService:
    from container import container
    return container.user_service


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('user_id'):
            return jsonify({'success': False, 'message': '❌ Не залогені'}), 401
        return f(*args, **kwargs)
    return decorated


@user_bp.route('/profile', methods=['GET'])
@login_required
def profile_page():
    user = _svc().get_user(int(session['user_id']))
    if not user:
        return jsonify({'success': False, 'message': '❌ Не знайдено'}), 404
    return render_template('profile.html', user=user.to_dict())


@user_bp.route('/profile/photo', methods=['POST'])
@login_required
def upload_photo():
    data  = request.get_json()
    photo = data.get('photo')

    if not photo or not photo.startswith('data:image/'):
        return jsonify({'success': False, 'message': '❌ Невірний формат'}), 400

    result = _svc().update_profile_photo(int(session['user_id']), photo)

    if result['success']:
        user = _svc().get_user(int(session['user_id']))
        return jsonify({**result, 'user': user.to_dict()}), 200
    return jsonify(result), 400


@user_bp.route('/profile/update', methods=['POST'])
@login_required
def update_profile():
    data   = request.get_json()
    result = _svc().update_profile(
        int(session['user_id']),
        username=data.get('username'),
        email=data.get('email'),
        bio=data.get('bio'),
        location=data.get('location'),
        birthday=data.get('birthday'),
    )

    if result['success']:
        if data.get('username'):
            session['username'] = data['username']
        return jsonify(result), 200

    return jsonify(result), 400


@user_bp.route('/achievements', methods=['GET'])
@login_required
def get_achievements():
    from container import container
    achievements = container.achievement_service.get_achievements(int(session['user_id']))
    return jsonify({'success': True, 'achievements': achievements}), 200


# ── Gemini API Key ─────────────────────────────────────────────────────────

@user_bp.route('/gemini-key', methods=['POST'])
@login_required
def save_gemini_key():
    """
    POST /user/gemini-key
    Body: { "api_key": "AIza..." }
    Зберігає ключ після валідації.
    """
    data    = request.get_json() or {}
    api_key = data.get('api_key', '').strip()

    # Якщо ключ порожній — просто видаляємо
    if not api_key:
        result = _svc().save_gemini_key(int(session['user_id']), '')
        return jsonify(result), 200

    # Валідуємо ключ перед збереженням
    from container import container
    validation = container.ai_service.validate_key(api_key)

    if not validation['success']:
        return jsonify({'success': False, 'message': validation['message']}), 400

    result = _svc().save_gemini_key(int(session['user_id']), api_key)
    return jsonify({**result, 'valid': True}), 200


@user_bp.route('/gemini-key/status', methods=['GET'])
@login_required
def gemini_key_status():
    """GET /user/gemini-key/status — чи є у юзера ключ."""
    user = _svc().get_user(int(session['user_id']))
    return jsonify({
        'success':     True,
        'has_key':     bool(user and user.gemini_api_key),
    }), 200