"""
AchievementService — аналізує нотатки і повертає розблоковані ачівки.

Підтримувані формати запису у щоденнику:
  - "пожав 100 кг"
  - "жим 100кг"
  - "1х100"  / "3x100"  / "1х100кг"
  - "присів 80 кг"
  - "тяга 120кг"
  - і будь-яка комбінація ключового слова + числа
"""

import re
from repositories.note_repository import NoteRepository


# ── Категорії вправ ──────────────────────────────────────────────────────────

EXERCISES = {
    'bench': {
        'label': 'Жим лежачи',
        'icon':  '🏋️',
        'keywords': [
            'жим', 'пожав', 'жали', 'bench', 'жимаю', 'пожимав',
            'жим лежачи', 'жим лежа',
        ],
    },
    'squat': {
        'label': 'Присідання',
        'icon':  '🦵',
        'keywords': [
            'присід', 'присіли', 'приседання', 'squat', 'присідання',
            'присідаю', 'присів',
        ],
    },
    'deadlift': {
        'label': 'Тяга',
        'icon':  '💪',
        'keywords': [
            'тяга', 'тягнув', 'deadlift', 'мертва тяга', 'румунська',
            'классична тяга', 'тяг', 'тянув',
        ],
    },
}

# Вагові пороги (кг): з 80 до 200 з кроком 10
WEIGHT_THRESHOLDS = list(range(80, 210, 10))


# ── Регулярні вирази ──────────────────────────────────────────────────────────

# Формат "Xх Y" або "XxY" або "X х Y кг" — беремо другу цифру як вагу
_SETS_REPS_RE = re.compile(
    r'\d+\s*[хxХX]\s*(\d+)\s*(?:кг|kg)?',
    re.IGNORECASE,
)

# Формат "число кг" або "числокг"
_WEIGHT_UNIT_RE = re.compile(
    r'(\d+)\s*(?:кг|kg)',
    re.IGNORECASE,
)

# Просто стоїть число ≥ 50 (запасний варіант якщо поруч є ключове слово)
_PLAIN_NUMBER_RE = re.compile(r'\b(\d{2,3})\b')


def _extract_weights(text: str) -> list[int]:
    """Повертає список всіх знайдених вагових значень у рядку тексту."""
    weights = set()

    for m in _SETS_REPS_RE.finditer(text):
        w = int(m.group(1))
        if 40 <= w <= 500:
            weights.add(w)

    for m in _WEIGHT_UNIT_RE.finditer(text):
        w = int(m.group(1))
        if 40 <= w <= 500:
            weights.add(w)

    return sorted(weights)


def _sentence_has_keyword(sentence: str, keywords: list[str]) -> bool:
    """Перевіряє чи є хоча б одне ключове слово у реченні (регістр не важливий)."""
    lower = sentence.lower()
    return any(kw in lower for kw in keywords)


def _analyze_note(text: str) -> dict[str, set[int]]:
    """
    Аналізує один нотатковий текст.
    Повертає dict {exercise_key: {max_weight, ...}} по розпізнаних вправах.
    """
    result: dict[str, set[int]] = {key: set() for key in EXERCISES}

    if not text:
        return result

    # Ділимо текст на речення/рядки для точнішого розпізнавання
    lines = re.split(r'[.\n!;]+', text)

    for line in lines:
        line_lower = line.lower().strip()
        if not line_lower:
            continue

        weights = _extract_weights(line)
        if not weights:
            # Якщо нема "число кг" — спробуємо знайти XхY
            # (вже включено у _extract_weights)
            continue

        for ex_key, ex_info in EXERCISES.items():
            if _sentence_has_keyword(line_lower, ex_info['keywords']):
                for w in weights:
                    result[ex_key].add(w)

    return result


class AchievementService:

    def __init__(self, note_repository: NoteRepository):
        self.note_repo = note_repository

    def get_achievements(self, user_id: int) -> dict:
        """
        Сканує всі нотатки користувача та повертає структуру ачівок.

        Повертає:
        {
          'bench':    {'max': 110, 'unlocked': [80, 90, 100, 110], 'label': '...', 'icon': '...'},
          'squat':    {...},
          'deadlift': {...},
          'total':    5,   # кількість розблокованих ачівок
        }
        """
        notes = self.note_repo.get_notes_by_user(user_id)

        # Акумулюємо максимальні ваги по кожній вправі
        max_weights: dict[str, int] = {key: 0 for key in EXERCISES}

        for note in notes:
            if not note.content:
                continue
            analysis = _analyze_note(note.content)
            for ex_key, weights in analysis.items():
                if weights:
                    max_weights[ex_key] = max(max_weights[ex_key], max(weights))

        # Формуємо ачівки
        achievements = {}
        total = 0

        for ex_key, ex_info in EXERCISES.items():
            max_w = max_weights[ex_key]
            unlocked = [t for t in WEIGHT_THRESHOLDS if t <= max_w]
            total += len(unlocked)
            achievements[ex_key] = {
                'label':    ex_info['label'],
                'icon':     ex_info['icon'],
                'max':      max_w,
                'unlocked': unlocked,
                'all':      WEIGHT_THRESHOLDS,
            }

        achievements['total'] = total
        return achievements
