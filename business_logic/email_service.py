import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from flask import current_app
from repositories.email_repository import EmailRepository


class EmailService:

    # Раніше: self.email_repo = EmailRepository() — сам створював
    # Тепер: отримує ззовні через конструктор
    def __init__(self, email_repository: EmailRepository):
        self.email_repo = email_repository

    def send_verification_email(self, email: str, verification_code: str) -> bool:
        try:
            msg = MIMEMultipart()
            msg['From']    = current_app.config['MAIL_USERNAME']
            msg['To']      = email
            msg['Subject'] = '🔐 Код верифікації для Diary App'

            body = f"""
            <html><body style="font-family: Arial, sans-serif;">
                <h2>Ласкаво просимо на Diary App! 📔</h2>
                <p>Ваш код верифікації:</p>
                <h1 style="color:#7c5cbf; letter-spacing:8px;">{verification_code}</h1>
                <p><strong>⏰ Код дійсний 15 хвилин</strong></p>
            </body></html>
            """
            msg.attach(MIMEText(body, 'html'))

            with smtplib.SMTP(
                current_app.config['MAIL_SERVER'],
                current_app.config['MAIL_PORT']
            ) as server:
                server.starttls()
                server.login(
                    current_app.config['MAIL_USERNAME'],
                    current_app.config['MAIL_PASSWORD']
                )
                server.send_message(msg)

            print(f"✅ Email відправлений на {email}")
            return True

        except Exception as e:
            print(f"❌ Помилка email: {e}")
            return False

    def create_and_send_verification(self, user_id: int, user_email: str):
        verification = self.email_repo.create_verification(user_id)
        print(f"[EMAIL] код: {verification.verification_code} для user_id={user_id}")
        self.send_verification_email(user_email, verification.verification_code)
        return verification

    def verify_code(self, user_id: int, code: str) -> bool:
        return self.email_repo.verify_code(user_id, code)