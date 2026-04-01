# офіційний образ пітона
FROM python:3.13-slim

# задаємо робочу папку в контейнері
WORKDIR /app

# копіюємо залежності, щоб докер закешував
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# весь інший код
COPY . .

# порт для uvicorn
EXPOSE 8000