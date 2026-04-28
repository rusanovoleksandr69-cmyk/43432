from repositories.user_repository import UserRepository
from repositories.note_repository import NoteRepository
from repositories.email_repository import EmailRepository
from business_logic.user_service import UserService
from business_logic.note_service import NoteService
from business_logic.email_service import EmailService
from business_logic.achievement_service import AchievementService
from business_logic.ai_service import AIService


class Container:
    def __init__(self):
        # Спочатку репозиторії (вони ні від чого не залежать)
        self.user_repository  = UserRepository()
        self.note_repository  = NoteRepository()
        self.email_repository = EmailRepository()

        # Потім сервіси — отримують репозиторії через конструктор
        self.email_service = EmailService(
            email_repository=self.email_repository
        )
        self.user_service = UserService(
            user_repository=self.user_repository,
            email_service=self.email_service,
        )
        self.note_service = NoteService(
            note_repository=self.note_repository
        )
        self.achievement_service = AchievementService(
            note_repository=self.note_repository
        )
        self.ai_service = AIService(
            note_repository=self.note_repository,
            user_repository=self.user_repository,
            achievement_service=self.achievement_service,
        )


# Один глобальний екземпляр на весь додаток
container = Container()