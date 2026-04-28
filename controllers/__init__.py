from .auth_controller  import auth_bp
from .note_controller  import note_bp
from .user_controller  import user_bp
from .admin_controller import admin_bp
from .ai_controller    import ai_bp

__all__ = ['auth_bp', 'note_bp', 'user_bp', 'admin_bp', 'ai_bp']