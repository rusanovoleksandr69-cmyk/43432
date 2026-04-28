from domain.email_verification import EmailVerification
from .base_repository import BaseRepository

class EmailRepository(BaseRepository):
    """Репозиторій для верифікації email"""
    
    def __init__(self):
        super().__init__(EmailVerification)
    
    def get_by_user_id(self, user_id):
        """Отримує останню верифікацію користувача"""
        return EmailVerification.query.filter_by(user_id=user_id).order_by(
            EmailVerification.created_at.desc()
        ).first()
    
    def get_by_code(self, code):
        """Отримує верифікацію за кодом"""
        return EmailVerification.query.filter_by(verification_code=code).first()
    
    def create_verification(self, user_id):
        """Створює нову верифікацію"""
        code = EmailVerification.generate_code()
        return self.create(user_id=user_id, verification_code=code)
    
    def verify_code(self, user_id, code):
        """Перевіряє код верифікації"""
        verification = EmailVerification.query.filter_by(
            user_id=user_id,
            verification_code=code
        ).first()

        if not verification:
            # Покажемо всі коди для цього юзера — для дебагу
            all_codes = EmailVerification.query.filter_by(user_id=user_id).all()
            print(f"[VERIFY] ❌ Код '{code}' не знайдено для user_id={user_id}. "
                  f"Існуючі коди: {[v.verification_code for v in all_codes]}")
            return False

        if verification.is_expired():
            print(f"[VERIFY] ❌ Код '{code}' для user_id={user_id} протермінований "
                  f"(expires_at={verification.expires_at})")
            return False

        print(f"[VERIFY] ✅ Код '{code}' для user_id={user_id} — OK!")
        verification.is_verified = True
        self.commit()
        return True