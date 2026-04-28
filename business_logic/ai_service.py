"""
AIService — персональний AI-тренер.
Використовує Google Gemini 1.5 Flash (новий SDK: google-genai).
Ключ береться з .env → GEMINI_API_KEY
"""

import re
from datetime import date
from flask import current_app
from google import genai
from google.genai import types

from repositories.note_repository import NoteRepository
from repositories.user_repository import UserRepository
from business_logic.achievement_service import AchievementService


GEMINI_MODEL = "gemini-2.5-flash"

UA_MONTHS = {
    "січня": 1, "лютого": 2, "березня": 3, "квітня": 4,
    "травня": 5, "червня": 6, "липня": 7, "серпня": 8,
    "вересня": 9, "жовтня": 10, "листопада": 11, "грудня": 12,
    "січень": 1, "лютий": 2, "березень": 3, "квітень": 4,
    "травень": 5, "червень": 6, "липень": 7, "серпень": 8,
    "вересень": 9, "жовтень": 10, "листопад": 11, "грудень": 12,
}


class AIService:

    def __init__(self, note_repository, user_repository, achievement_service):
        self.note_repo       = note_repository
        self.user_repo       = user_repository
        self.achievement_svc = achievement_service

    # ── Розпізнавання дати ────────────────────────────────────────────────

    def _extract_date(self, message: str):
        msg_lower = message.lower()
        pattern_ua = r'(\d{1,2})\s+(' + '|'.join(UA_MONTHS.keys()) + r')(?:\s+(\d{4}))?'
        m = re.search(pattern_ua, msg_lower)
        if m:
            try:
                return date(
                    int(m.group(3)) if m.group(3) else date.today().year,
                    UA_MONTHS[m.group(2)],
                    int(m.group(1))
                )
            except ValueError:
                pass
        m = re.search(r'(\d{1,2})\.(\d{1,2})(?:\.(\d{4}))?', message)
        if m:
            try:
                return date(
                    int(m.group(3)) if m.group(3) else date.today().year,
                    int(m.group(2)), int(m.group(1))
                )
            except ValueError:
                pass
        return None

    # ── Блок нотаток ──────────────────────────────────────────────────────

    def _notes_block(self, user_id: int, focus_date) -> str:
        notes = self.note_repo.get_notes_by_user(user_id)
        if not notes:
            return "  (записів поки немає)"
        lines = []
        if focus_date:
            focused = next((n for n in notes if n.note_date == focus_date), None)
            if focused:
                lines.append(f">>> ЗАПИС НА {focused.note_date} — ПРОАНАЛІЗУЙ ЙОГО ДЕТАЛЬНО:")
                lines.append(f"  {focused.note_date}: {(focused.content or '').strip()}")
                lines.append(">>> РЕШТА ЗАПИСІВ ДЛЯ КОНТЕКСТУ:")
            else:
                lines.append(f">>> На {focus_date} запису немає.")
        for n in notes[:15]:
            if focus_date and n.note_date == focus_date:
                continue
            lines.append(f"  {n.note_date}: {(n.content or '').strip()[:250]}")
        return "\n".join(lines)

    # ── Системний промпт ──────────────────────────────────────────────────

    def _system_prompt(self, user, focus_date) -> str:
        if not user:
            return "Ти персональний тренер. Відповідай тільки українською."

        username = user.username
        info = [f"Нікнейм: {username}"]
        if user.bio:      info.append(f"Про себе: {user.bio}")
        if user.location: info.append(f"Місто: {user.location}")
        if user.birthday: info.append(f"День народження: {user.birthday}")

        ach = self.achievement_svc.get_achievements(user.id)
        ach_lines = []
        for key, label in [("bench", "Жим лежачи"), ("squat", "Присідання"), ("deadlift", "Тяга")]:
            ex = ach.get(key, {})
            mw = ex.get("max", 0)
            if mw > 0:
                unlocked = ", ".join(str(w) for w in ex.get("unlocked", []))
                ach_lines.append(f"  - {label}: макс. {mw} кг (ачівки: {unlocked} кг)")
            else:
                ach_lines.append(f"  - {label}: ще немає записів")

        today = date.today().strftime("%d.%m.%Y")

        return f"""Ти — персональний тренер і найкращий друг {username}.
Сьогодні: {today}

ІНФОРМАЦІЯ:
{chr(10).join(info)}

ДОСЯГНЕННЯ:
{chr(10).join(ach_lines)}

ЩОДЕННИК ТРЕНУВАНЬ:
{self._notes_block(user.id, focus_date)}

ТВОЯ РОЛЬ:
- Ти БАЧИШ весь щоденник {username}. Коли він згадує дату — читаєш той запис і аналізуєш детально
- Звертайся на "ти" по нікнейму: {username}
- Спілкуйся живо, з гумором, як справжній друг-тренер
- При аналізі тренування: відзнач що добре, що покращити, порівняй з попередніми записами
- Можеш давати поради з харчування, відновлення, техніки
- ЗАВЖДИ відповідай ТІЛЬКИ українською мовою
- 3–6 речень якщо не просять більше

ТЕХНІКА:
ЖИМ ЛЕЖАЧИ: лежиш на лаві → хват ширше плечей → лопатки зведені → штанга до нижніх грудей → вибухово вгору
ПРИСІДАННЯ: ноги ширше плечей → носки назовні → спина рівна → до паралелі або нижче → коліна по носкам
ТЯГА: штанга над серединою стопи → нахил → пряма спина → відривати ногами → замок угорі"""

    # ── Основний метод чату ───────────────────────────────────────────────

    def chat(self, user_id: int, message: str, history: list) -> dict:
        api_key = current_app.config.get('GEMINI_API_KEY', '').strip()
        if not api_key:
            return {
                "success": False,
                "reply": (
                    "⚠️ API ключ не налаштований!\n"
                    "Будь ласка, встав свій Gemini API ключ у файл .env.\n\n"
                    "Безкоштовно: https://aistudio.google.com/apikey"
                ),
            }

        user       = self.user_repo.get_by_id(user_id)
        focus_date = self._extract_date(message)

        try:
            client = genai.Client(api_key=api_key)

            # Конвертуємо історію у формат нового SDK
            gemini_history = []
            for msg in history:
                role = "user" if msg["role"] == "user" else "model"
                gemini_history.append(
                    types.Content(role=role, parts=[types.Part(text=msg["content"])])
                )

            # Додаємо поточне повідомлення
            gemini_history.append(
                types.Content(role="user", parts=[types.Part(text=message)])
            )

            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=gemini_history,
                config=types.GenerateContentConfig(
                    system_instruction=self._system_prompt(user, focus_date),
                    temperature=0.75,
                    max_output_tokens=800,
                ),
            )

            return {"success": True, "reply": response.text}

        except Exception as e:
            err = str(e)
            if "api_key" in err.lower() or "invalid" in err.lower():
                msg = "❌ Невірний API ключ. Перевір GEMINI_API_KEY у .env (без лапок!)"
            elif "quota" in err.lower():
                msg = "❌ Перевищено ліміт запитів. Спробуй за хвилину."
            else:
                msg = f"❌ Помилка Gemini: {err}"
            return {"success": False, "reply": msg}

    # ── Статус ────────────────────────────────────────────────────────────

    def check_status(self) -> dict:
        api_key = current_app.config.get('GEMINI_API_KEY', '').strip()
        return {"online": bool(api_key), "provider": "gemini"}

    # залишаємо для сумісності
    def check_ollama_status(self) -> dict:
        return self.check_status()

    def validate_key(self, api_key: str) -> dict:
        """Перевіряє API ключ тестовим запитом до Gemini."""
        if not api_key or not api_key.strip():
            return {"success": False, "message": "❌ Ключ порожній"}
        try:
            client = genai.Client(api_key=api_key.strip())
            client.models.generate_content(
                model=GEMINI_MODEL,
                contents="test",
                config=types.GenerateContentConfig(max_output_tokens=1),
            )
            return {"success": True, "message": "✅ Ключ валідний"}
        except Exception as e:
            err = str(e)
            if "api_key" in err.lower() or "invalid" in err.lower():
                return {"success": False, "message": "❌ Невірний API ключ"}
            if "quota" in err.lower():
                # Ключ валідний, просто ліміт — вважаємо OK
                return {"success": True, "message": "✅ Ключ валідний (ліміт вичерпано, спробуй пізніше)"}
            return {"success": False, "message": f"❌ Помилка перевірки: {err}"}