FROM python:3.11-slim

# Встановлюємо робочу директорію
WORKDIR /app

# Копіюємо файл зі списком залежностей
COPY requirements.txt .

# Встановлюємо залежності
RUN pip install --no-cache-dir -r requirements.txt

# Копіюємо весь інший код проєкту
COPY . .

# Відкриваємо порт 5000, на якому працюватиме Flask
EXPOSE 5000

# Запускаємо сервер
CMD ["python", "main.py"]
