from repositories.user_repository import UserRepository
from business_logic.email_service import EmailService
from werkzeug.security import generate_password_hash, check_password_hash


class UserService:

    def __init__(self, user_repository: UserRepository, email_service: EmailService):
        self.user_repo     = user_repository
        self.email_service = email_service

    def register_user(self, username: str, email: str, password: str) -> dict:
        if len(username) < 3:
            return {'success': False, 'message': '❌ Імʼя мінімум 3 символи'}
        if len(password) < 6:
            return {'success': False, 'message': '❌ Пароль мінімум 6 символів'}
        if '@' not in email:
            return {'success': False, 'message': '❌ Невірний email'}

        # 1. Перевіряємо чи існує користувач з таким username
        existing_by_username = self.user_repo.get_by_username(username)
        if existing_by_username:
            if existing_by_username.is_verified:
                return {'success': False, 'message': '❌ Це імʼя користувача вже зайняте'}
            else:
                # Якщо є непідтверджений акаунт з таким іменем, видаляємо його
                self.user_repo.delete(existing_by_username.id)

        # 2. Перевіряємо чи існує користувач з таким email
        existing_by_email = self.user_repo.get_by_email(email)
        if existing_by_email:
            if existing_by_email.is_verified:
                return {'success': False, 'message': '❌ Цей email вже використовується'}
            else:
                # Якщо є непідтверджений акаунт з таким email, видаляємо його
                self.user_repo.delete(existing_by_email.id)

        # Створюємо нового користувача
        user = self.user_repo.create(
            username=username, email=email,
            password=generate_password_hash(password), is_verified=False,
        )
        
        # Відправляємо код
        verification = self.email_service.create_and_send_verification(user.id, email)
        
        return {
            'success': True,
            'message': '✅ Реєстрація успішна!',
            'user_id': user.id,
            'verification_code': verification.verification_code if verification else None,
        }

    def login_user(self, username: str, password: str) -> dict:
        # Підтримка входу за username або email
        if '@' in username:
            user = self.user_repo.get_by_email(username)
        else:
            user = self.user_repo.get_by_username(username)
            
        if not user:
            return {'success': False, 'message': '❌ Користувач не знайдений'}

        # Підтримка хешованих і старих plain-text паролів
        if user.password.startswith(('pbkdf2:', 'scrypt:')):
            # Новий хешований пароль
            if not check_password_hash(user.password, password):
                return {'success': False, 'message': '❌ Невірний пароль'}
        else:
            # Legacy plain text — перевіряємо і auto-upgrade до хешу
            if user.password != password:
                return {'success': False, 'message': '❌ Невірний пароль'}
            self.user_repo.update(user.id, password=generate_password_hash(password))

        if not user.is_verified:
            # Якщо користувач ввів правильний пароль, але не верифікований, 
            # відправляємо новий код верифікації
            self.email_service.create_and_send_verification(user.id, user.email)
            return {'success': False, 'message': '❌ Верифікуйте email (новий код відправлено)', 'user_id': user.id}
            
        return {
            'success': True, 'message': '✅ Вхід успішний',
            'user_id': user.id, 'user': user.to_dict()
        }

    def verify_email(self, user_id: int, code: str) -> dict:
        if not self.email_service.verify_code(user_id, code):
            return {'success': False, 'message': '❌ Невірний або застарілий код'}
        self.user_repo.mark_as_verified(user_id)
        return {'success': True, 'message': '✅ Email верифікований!'}

    def get_user(self, user_id: int):
        return self.user_repo.get_by_id(user_id)

    def update_profile_photo(self, user_id: int, photo_data: str) -> dict:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            return {'success': False, 'message': '❌ Користувача не знайдено'}
        self.user_repo.update(user_id, profile_photo=photo_data)
        return {'success': True, 'message': '✅ Фото оновлено'}

    def update_profile(self, user_id: int, username=None, email=None,
                       bio=None, location=None, birthday=None) -> dict:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            return {'success': False, 'message': '❌ Користувача не знайдено'}

        updates = {}

        if username and username != user.username:
            if len(username) < 3:
                return {'success': False, 'message': '❌ Мінімум 3 символи'}
            if self.user_repo.get_by_username(username):
                return {'success': False, 'message': '❌ Імʼя вже зайняте'}
            updates['username'] = username

        if email and email != user.email:
            if '@' not in email:
                return {'success': False, 'message': '❌ Невірний email'}
            if self.user_repo.get_by_email(email):
                return {'success': False, 'message': '❌ Email вже використовується'}
            updates['email'] = email

        if bio is not None:
            updates['bio'] = bio
        if location is not None:
            updates['location'] = location
        if birthday is not None:
            updates['birthday'] = birthday

        if updates:
            self.user_repo.update(user_id, **updates)

        return {
            'success': True,
            'message': '✅ Профіль оновлено',
            'user': self.user_repo.get_by_id(user_id).to_dict()
        }

    def save_gemini_key(self, user_id: int, api_key: str) -> dict:
        """Зберігає або видаляє Gemini API ключ у профілі юзера."""
        user = self.user_repo.get_by_id(user_id)
        if not user:
            return {'success': False, 'message': '❌ Користувача не знайдено'}

        key = api_key.strip() if api_key else ''
        self.user_repo.update(user_id, gemini_api_key=key or None)
        if key:
            return {'success': True, 'message': '✅ Ключ збережено'}
        else:
            return {'success': True, 'message': '✅ Ключ видалено'}

    # ---- АДМІН МЕТОДИ ----

    def get_all_users(self, requester_id: int) -> dict:
        """Повертає список всіх користувачів. Тільки для адміна."""
        requester = self.user_repo.get_by_id(requester_id)
        if not requester or not requester.is_admin:
            return {'success': False, 'message': '❌ Доступ заборонено'}

        users = self.user_repo.get_all()
        return {
            'success': True,
            'users': [u.to_dict() for u in users],
            'count': len(users)
        }

    def delete_user(self, requester_id: int, target_user_id: int) -> dict:
        """
        Видаляє користувача. Тільки адмін може це робити.
        Адмін не може видалити сам себе.
        """
        requester = self.user_repo.get_by_id(requester_id)
        if not requester or not requester.is_admin:
            return {'success': False, 'message': '❌ Доступ заборонено'}

        if requester_id == target_user_id:
            return {'success': False, 'message': '❌ Не можна видалити самого себе'}

        target = self.user_repo.get_by_id(target_user_id)
        if not target:
            return {'success': False, 'message': '❌ Користувача не знайдено'}

        if target.is_admin:
            return {'success': False, 'message': '❌ Не можна видалити іншого адміна'}

        self.user_repo.delete(target_user_id)
        return {'success': True, 'message': f'✅ Користувача {target.username} видалено'}