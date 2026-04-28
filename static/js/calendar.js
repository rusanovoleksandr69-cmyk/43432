// 📅 КАЛЕНДАР ДЛЯ ЩОДЕННИКА

class DiaryCalendar {
    constructor() {
        this.currentDate = new Date();
        this.selectedDate = new Date();
        this.notes = {}; // Зберігає нотатки {YYYY-MM-DD: content}
        
        this.init();
    }

    init() {
        // Ініціалізація календаря
        this.setupEventListeners();
        this.loadNotes();
        this.renderCalendar();
        this.updateNoteEditor();
    }

    setupEventListeners() {
        // Навігація місяців
        document.getElementById('prevMonth').addEventListener('click', () => this.previousMonth());
        document.getElementById('nextMonth').addEventListener('click', () => this.nextMonth());
        
        // Редактор нотатки
        document.getElementById('saveBtn').addEventListener('click', () => this.saveNote());
        document.getElementById('deleteBtn').addEventListener('click', () => this.deleteNote());
        
        // Текстова область
        document.getElementById('noteContent').addEventListener('input', () => {
            this.updateNotePreview();
        });
    }

    loadNotes() {
        // Завантажує нотатки з сервера
        
        fetch('/api/notes/all', {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Заповнюємо словник нотаток
                data.notes.forEach(note => {
                    this.notes[note.note_date] = note.content;
                });
                console.log(`✅ Завантажено ${data.count} нотаток`);
                this.renderCalendar();
            }
        })
        .catch(error => {
            console.error('❌ Помилка при завантаженні нотаток:', error);
            showNotification('❌ Помилка при завантаженні нотаток', 'error');
        });
    }

    renderCalendar() {
        // Малює календар на основі поточного місяця
        
        const year = this.currentDate.getFullYear();
        const month = this.currentDate.getMonth();
        
        // Оновлюємо заголовок
        const monthNames = [
            'Січень', 'Лютий', 'Березень', 'Квітень', 'Травень', 'Червень',
            'Липень', 'Серпень', 'Вересень', 'Жовтень', 'Листопад', 'Грудень'
        ];
        
        document.getElementById('monthYear').textContent = `${monthNames[month]} ${year}`;
        
        // Отримуємо першу дату місяця
        const firstDay = new Date(year, month, 1).getDay();
        const daysInMonth = new Date(year, month + 1, 0).getDate();
        
        // Очищуємо календарь
        const grid = document.getElementById('calendarGrid');
        grid.innerHTML = '';
        
        // Додаємо назви днів тижня
        const dayNames = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Нд'];
        dayNames.forEach(day => {
            const dayHeader = document.createElement('div');
            dayHeader.className = 'calendar-day-header';
            dayHeader.textContent = day;
            grid.appendChild(dayHeader);
        });
        
        // Додаємо пусті клітинки перед першим днем
        for (let i = 0; i < (firstDay === 0 ? 6 : firstDay - 1); i++) {
            const emptyCell = document.createElement('div');
            emptyCell.className = 'calendar-empty';
            grid.appendChild(emptyCell);
        }
        
        // Додаємо дні місяця
        const today = new Date();
        const todayString = this.dateToString(today);
        
        for (let day = 1; day <= daysInMonth; day++) {
            const dateObj = new Date(year, month, day);
            const dateString = this.dateToString(dateObj);
            
            const dayCell = document.createElement('div');
            dayCell.className = 'calendar-day';
            
            // Якщо це сьогодні
            if (dateString === todayString) {
                dayCell.classList.add('today');
            }
            
            // Якщо є нотатка
            if (this.notes[dateString]) {
                dayCell.classList.add('has-note');
            }
            
            // Якщо це вибрана дата
            if (dateString === this.dateToString(this.selectedDate)) {
                dayCell.classList.add('selected');
            }
            
            dayCell.textContent = day;
            
            // Клік на день
            dayCell.addEventListener('click', () => this.selectDate(dateObj));
            
            grid.appendChild(dayCell);
        }
    }

    selectDate(dateObj) {
        // Вибирає дату і оновлює редактор
        
        // Не можна писати в майбутньому
        if (dateObj > new Date()) {
            showNotification('❌ Не можна писати нотатки в майбутньому', 'error');
            return;
        }
        
        this.selectedDate = dateObj;
        this.renderCalendar();
        this.updateNoteEditor();
    }

    updateNoteEditor() {
        // Оновлює редактор на основі вибраної дати
        
        const dateString = this.dateToString(this.selectedDate);
        const content = this.notes[dateString] || '';
        
        // Оновлюємо заголовок
        const dayNames = ['Неділя', 'Понеділок', 'Вівторок', 'Середа', 'Четвер', 'П\'ятниця', 'Субота'];
        const dayOfWeek = dayNames[this.selectedDate.getDay()];
        const dateDisplay = `${dayOfWeek}, ${this.selectedDate.toLocaleDateString('uk-UA')}`;
        
        document.getElementById('selectedDate').textContent = dateDisplay;
        
        // Оновлюємо текст
        document.getElementById('noteContent').value = content;
        
        // Показуємо/приховуємо кнопку видалення
        const deleteBtn = document.getElementById('deleteBtn');
        if (content) {
            deleteBtn.style.display = 'inline-block';
        } else {
            deleteBtn.style.display = 'none';
        }
    }

    updateNotePreview() {
        // Оновлює попередній перегляд нотатки
        console.log('Нотатка змінена');
    }

    saveNote() {
        // Зберігає нотатку на сервері
        
        const dateString = this.dateToString(this.selectedDate);
        const content = document.getElementById('noteContent').value.trim();
        
        // Якщо нотатка порожня, видаляємо її
        if (!content) {
            this.deleteNote();
            return;
        }
        
        // Показуємо процес завантаження
        const saveBtn = document.getElementById('saveBtn');
        const originalText = saveBtn.textContent;
        saveBtn.disabled = true;
        saveBtn.textContent = '⏳ Збереження...';
        
        fetch('/api/notes/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                note_date: dateString,
                content: content
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Оновлюємо локальний словник
                this.notes[dateString] = content;
                this.renderCalendar();
                showNotification('✅ ' + data.message, 'success');
                console.log('📝 Нотатка збережена:', data.note);
            } else {
                showNotification('❌ ' + data.message, 'error');
            }
        })
        .catch(error => {
            console.error('❌ Помилка при збереженні:', error);
            showNotification('❌ Помилка при збереженні нотатки', 'error');
        })
        .finally(() => {
            saveBtn.disabled = false;
            saveBtn.textContent = originalText;
        });
    }

    deleteNote() {
        // Видаляє нотатку
        
        const dateString = this.dateToString(this.selectedDate);
        
        // Підтвердження
        if (!confirm('Ви впевнені, що хочете видалити цю нотатку?')) {
            return;
        }
        
        // Показуємо процес завантаження
        const deleteBtn = document.getElementById('deleteBtn');
        const originalText = deleteBtn.textContent;
        deleteBtn.disabled = true;
        deleteBtn.textContent = '⏳ Видалення...';
        
        fetch(`/api/notes/${dateString}`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json'
            }
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Оновлюємо локальний словник
                delete this.notes[dateString];
                document.getElementById('noteContent').value = '';
                this.renderCalendar();
                this.updateNoteEditor();
                showNotification('✅ ' + data.message, 'success');
            } else {
                showNotification('❌ ' + data.message, 'error');
            }
        })
        .catch(error => {
            console.error('❌ Помилка при видаленні:', error);
            showNotification('❌ Помилка при видаленні нотатки', 'error');
        })
        .finally(() => {
            deleteBtn.disabled = false;
            deleteBtn.textContent = originalText;
        });
    }

    previousMonth() {
        // Переходить на попередній місяць
        this.currentDate.setMonth(this.currentDate.getMonth() - 1);
        this.renderCalendar();
    }

    nextMonth() {
        // Переходить на наступний місяць
        this.currentDate.setMonth(this.currentDate.getMonth() + 1);
        this.renderCalendar();
    }

    dateToString(date) {
        // Перетворює дату в рядок YYYY-MM-DD
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        return `${year}-${month}-${day}`;
    }
}

// 🚀 Ініціалізуємо календар коли сторінка завантажена
document.addEventListener('DOMContentLoaded', () => {
    const calendar = new DiaryCalendar();
    console.log('✅ Календар ініціалізований');
});