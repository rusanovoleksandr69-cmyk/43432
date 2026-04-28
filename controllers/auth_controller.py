from flask import Blueprint, render_template, request, jsonify, session, redirect
from business_logic.user_service import UserService

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


def _svc() -> UserService:
    from container import container
    return container.user_service


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        session.clear()
        return render_template('register.html')

    data     = request.get_json() if request.is_json else request.form
    username = data.get('username', '').strip()
    email    = data.get('email',    '').strip()
    password = data.get('password', '').strip()

    result = _svc().register_user(username, email, password)

    if result['success']:
        return jsonify({
            'success': True,
            'message': result['message'],
            'user_id': result['user_id'],
            'redirect': '/auth/verify-email',
        }), 200
    return jsonify({'success': False, 'message': result['message']}), 400


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        session.clear()
        return render_template('login.html')

    data     = request.get_json() if request.is_json else request.form
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    result = _svc().login_user(username, password)

    if result['success']:
        session['user_id']  = result['user_id']
        session['username'] = username
        # Раніше тут був: mediator.emit('user_logged_in', ...)
        return jsonify({
            'success': True,
            'message': result['message'],
            'redirect': '/api/notes/calendar',
        }), 200

    if result.get('user_id'):
        return jsonify({
            'success': False,
            'message': result['message'],
            'needs_verification': True,
            'redirect': f'/auth/verify-email?user_id={result["user_id"]}',
        }), 400

    return jsonify({'success': False, 'message': result['message']}), 400


@auth_bp.route('/verify-email', methods=['GET', 'POST'])
def verify_email():
    if request.method == 'GET':
        user_id = request.args.get('user_id', session.get('user_id'))
        if not user_id:
            return redirect('/auth/register')
        return render_template('verify_email.html', user_id=user_id)

    data    = request.get_json(silent=True) or request.form or {}
    user_id = data.get('user_id') or session.get('user_id')
    code    = data.get('code', '').strip()

    print(f"[VERIFY] user_id={user_id}, code={code}, content_type={request.content_type}")

    if not user_id or not code:
        missing = []
        if not user_id: missing.append('user_id')
        if not code:    missing.append('code')
        return jsonify({'success': False, 'message': f'❌ Відсутні дані: {", ".join(missing)}'}), 400

    result = _svc().verify_email(int(user_id), code)

    if result['success']:
        session['user_id'] = int(user_id)
        return jsonify({
            'success': True,
            'message': result['message'],
            'redirect': '/api/notes/calendar',
        }), 200
    return jsonify({'success': False, 'message': result['message']}), 400


@auth_bp.route('/logout', methods=['POST'])
def logout():
    # Раніше тут був: mediator.emit('user_logged_out', ...)
    session.clear()
    return jsonify({
        'success': True,
        'message': '✅ Ви вийшли',
        'redirect': '/auth/login',
    }), 200


@auth_bp.route('/me', methods=['GET'])
def get_current_user():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'message': '❌ Не залогені'}), 401
    user = _svc().get_user(int(user_id))
    if user:
        return jsonify({'success': True, 'user': user.to_dict()}), 200
    return jsonify({'success': False, 'message': '❌ Не знайдено'}), 404