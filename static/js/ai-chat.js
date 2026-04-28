// 🤖 AI CHAT — Gemini + збереження сесій + анімація читання

class AIChat {
    constructor() {
        this.isOpen      = false;
        this.isSending   = false;
        this.currentSessionId = null;
        this.sessions    = [];
        this.init();
    }

    init() {
        this.trigger      = document.getElementById('aiChatTrigger');
        this.panel        = document.getElementById('aiChatPanel');
        this.closeBtn     = document.getElementById('aiChatClose');
        this.messages     = document.getElementById('aiChatMessages');
        this.input        = document.getElementById('aiChatInput');
        this.sendBtn      = document.getElementById('aiChatSend');
        this.sessionsBtn  = document.getElementById('aiSessionsBtn');
        this.newChatBtn   = document.getElementById('aiNewChatBtn');
        this.sessionsPanel= document.getElementById('aiSessionsPanel');
        this.readingBar   = document.getElementById('aiReadingBar');
        this.readingText  = document.getElementById('aiReadingText');
        this.currentChat  = document.getElementById('aiCurrentChat');
        this.currentTitle = document.getElementById('aiCurrentChatTitle');

        if (!this.trigger) return;

        this.trigger.addEventListener('click',     () => this.toggle());
        this.closeBtn.addEventListener('click',    () => this.close());
        this.sendBtn.addEventListener('click',     () => this.send());
        this.sessionsBtn.addEventListener('click', () => this.toggleSessions());
        this.newChatBtn.addEventListener('click',  () => this.newChat());

        this.input.addEventListener('keydown', e => {
            if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); this.send(); }
        });
        this.input.addEventListener('input', () => {
            this.input.style.height = 'auto';
            this.input.style.height = Math.min(this.input.scrollHeight, 100) + 'px';
        });
        document.addEventListener('keydown', e => {
            if (e.key === 'Escape' && this.isOpen) this.close();
        });
    }

    // ── Відкриття / закриття ───────────────────────────────────────────

    toggle() { this.isOpen ? this.close() : this.open(); }

    async open() {
        this.isOpen = true;
        this.panel.classList.add('open');
        this.trigger.classList.add('active');

        // Завантажуємо сесії
        await this.loadSessions();

        // Якщо нема активної сесії — показуємо привітання
        if (!this.currentSessionId) {
            this._showWelcome();
        }

        setTimeout(() => this.input.focus(), 350);
    }

    close() {
        this.isOpen = false;
        this.panel.classList.remove('open');
        this.trigger.classList.remove('active');
        this.hideSessions();
    }

    // ── Сесії ─────────────────────────────────────────────────────────

    async loadSessions() {
        try {
            const res  = await fetch('/ai/sessions');
            const data = await res.json();
            if (data.success) {
                this.sessions = data.sessions;
                this._renderSessionsList();
            }
        } catch { }
    }

    toggleSessions() {
        const visible = this.sessionsPanel.style.display !== 'none';
        if (visible) {
            this.hideSessions();
        } else {
            this.sessionsPanel.style.display = 'flex';
            this._renderSessionsList();
        }
    }

    hideSessions() {
        this.sessionsPanel.style.display = 'none';
    }

    _renderSessionsList() {
        const list = document.getElementById('aiSessionsList');
        if (!this.sessions.length) {
            list.innerHTML = '<div class="ai-sessions-empty">Немає збережених чатів</div>';
            return;
        }
        list.innerHTML = this.sessions.map(s => `
            <div class="ai-session-item ${s.id === this.currentSessionId ? 'active' : ''}"
                 onclick="window.aiChat.loadSession(${s.id})">
                <div class="ai-session-title">${this._escape(s.title)}</div>
                <div class="ai-session-meta">${s.msg_count} повід. · ${s.updated_at.slice(0,10)}</div>
                <button class="ai-session-del" onclick="event.stopPropagation(); window.aiChat.deleteSession(${s.id})" title="Видалити">🗑</button>
            </div>
        `).join('');
    }

    async loadSession(sessionId) {
        this.hideSessions();
        this.currentSessionId = sessionId;

        // Знаходимо сесію
        const s = this.sessions.find(x => x.id === sessionId);
        if (s) this._setTitle(s.title);

        // Завантажуємо повідомлення
        try {
            const res  = await fetch(`/ai/sessions/${sessionId}/messages`);
            const data = await res.json();
            if (data.success) {
                this.messages.innerHTML = '';
                for (const msg of data.messages) {
                    if (msg.role === 'user') this._addUserMessage(msg.content);
                    else                     this._addBotMessage(msg.content);
                }
                this._scrollBottom();
            }
        } catch { }
    }

    async deleteSession(sessionId) {
        if (!confirm('Видалити цей чат?')) return;
        try {
            await fetch(`/ai/sessions/${sessionId}`, { method: 'DELETE' });
            this.sessions = this.sessions.filter(s => s.id !== sessionId);
            if (this.currentSessionId === sessionId) {
                this.currentSessionId = null;
                this.messages.innerHTML = '';
                this._setTitle('');
                this._showWelcome();
            }
            this._renderSessionsList();
        } catch { }
    }

    newChat() {
        this.currentSessionId = null;
        this.messages.innerHTML = '';
        this._setTitle('');
        this.hideSessions();
        this._showWelcome();
        setTimeout(() => this.input.focus(), 100);
    }

    _setTitle(title) {
        if (title) {
            this.currentChat.style.display = 'block';
            this.currentTitle.textContent  = title;
        } else {
            this.currentChat.style.display = 'none';
        }
    }

    _showWelcome() {
        this._addBotMessage(
            'Привіт! 👋 Я твій персональний AI-тренер на базі Gemini. ' +
            'Запитуй що хочеш — техніка вправ, аналіз тренувань, ' +
            'харчування, мотивація! 💪\n\n' +
            'Можеш сказати наприклад: _"глянь на 1 квітня"_ і я проаналізую той день.'
        );
    }

    // ── Анімація читання ──────────────────────────────────────────────

    _showReading(message) {
        // Визначаємо що саме "читає" AI
        const dateMatch = message.match(/(\d{1,2})\s+(січня|лютого|березня|квітня|травня|червня|липня|серпня|вересня|жовтня|листопада|грудня)/i);
        const texts = dateMatch
            ? [
                `📖 Читаю запис за ${dateMatch[1]} ${dateMatch[2]}...`,
                `🔍 Аналізую тренування...`,
                `💭 Формую відповідь...`,
              ]
            : [
                '💭 Думаю...',
                '✍️ Формую відповідь...',
              ];

        let i = 0;
        this.readingBar.style.display  = 'flex';
        this.readingText.textContent   = texts[0];

        this._readingInterval = setInterval(() => {
            i = (i + 1) % texts.length;
            this.readingText.textContent = texts[i];
        }, 1400);
    }

    _hideReading() {
        clearInterval(this._readingInterval);
        this.readingBar.style.display = 'none';
    }

    // ── Надсилання ────────────────────────────────────────────────────

    async send() {
        const text = this.input.value.trim();
        if (!text || this.isSending) return;

        this._addUserMessage(text);
        this.input.value = '';
        this.input.style.height = 'auto';

        this.isSending        = true;
        this.sendBtn.disabled = true;

        // Показуємо анімацію читання
        this._showReading(text);

        try {
            const res = await fetch('/ai/chat', {
                method:  'POST',
                headers: { 'Content-Type': 'application/json' },
                body:    JSON.stringify({
                    message:    text,
                    session_id: this.currentSessionId,
                }),
            });

            const data = await res.json();
            this._hideReading();

            if (data.success) {
                this._addBotMessage(data.reply);

                // Оновлюємо поточну сесію
                if (data.session_id) {
                    this.currentSessionId = data.session_id;
                    if (data.session) {
                        this._setTitle(data.session.title);
                        // Оновлюємо список сесій
                        const idx = this.sessions.findIndex(s => s.id === data.session_id);
                        if (idx >= 0) this.sessions[idx] = data.session;
                        else          this.sessions.unshift(data.session);
                    }
                }
            } else {
                this._addBotMessage(data.reply || '❌ Помилка. Спробуй ще раз.');
            }
        } catch {
            this._hideReading();
            this._addBotMessage('❌ Не вдалось зʼєднатись з сервером.');
        } finally {
            this.isSending        = false;
            this.sendBtn.disabled = false;
            this._scrollBottom();
        }
    }

    // ── Рендер повідомлень ─────────────────────────────────────────────

    _addUserMessage(text) {
        const el = document.createElement('div');
        el.className = 'ai-msg ai-msg-user';
        el.innerHTML = `<div class="ai-msg-bubble ai-bubble-user">${this._escape(text)}</div>`;
        this.messages.appendChild(el);
        this._scrollBottom();
    }

    _addBotMessage(text) {
        const el = document.createElement('div');
        el.className = 'ai-msg ai-msg-bot';
        el.innerHTML = `
            <div class="ai-msg-avatar">🤖</div>
            <div class="ai-msg-bubble ai-bubble-bot">${this._formatMarkdown(text)}</div>
        `;
        this.messages.appendChild(el);
        this._scrollBottom();
    }

    _scrollBottom() {
        requestAnimationFrame(() => {
            this.messages.scrollTop = this.messages.scrollHeight;
        });
    }

    // ── Форматування ───────────────────────────────────────────────────

    _escape(text) {
        const d = document.createElement('div');
        d.textContent = text;
        return d.innerHTML.replace(/\n/g, '<br>');
    }

    _formatMarkdown(text) {
        let html = this._escape(text);
        html = html.replace(/\*\*(.+?)\*\*/g,  '<strong>$1</strong>');
        html = html.replace(/\*(.+?)\*/g,       '<em>$1</em>');
        html = html.replace(/_(.+?)_/g,         '<em>$1</em>');
        html = html.replace(/`(.+?)`/g,         '<code class="ai-code">$1</code>');
        html = html.replace(/^(\d+[\)\.]) /gm,  '<span class="ai-list-num">$1</span> ');
        return html;
    }
}

document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('aiChatTrigger')) {
        window.aiChat = new AIChat();
    }
});