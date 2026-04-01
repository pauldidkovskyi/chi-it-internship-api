# CHI IT Internship - REST API

Мій розв'язок тестового завдання для CHI IT. Зробив бекенд на FastAPI з авторизацією, ролями та контейнеризацією.

## Що всередині:
* FastAPI + PostgreSQL (через SQLAlchemy async)
* Міграції Alembic
* Авторизація через JWT токени
* Ролі: Admin, Editor, User
* Пагінація та пошук у статтях
* Юніт-тести (pytest)

## Як запустити:
1. Створіть файл `.env` (можна просто скопіювати з `.env.example`).
2. Підніміть контейнери командою:
   docker compose up --build
3. Документація (Swagger) буде тут: http://127.0.0.1:8000/docs

## Тестові акаунти:
При першому запуску в базу автоматично додаються юзери (пароль такий самий, як назва ролі):
* admin@chi.com (пароль: admin)
* editor@chi.com (пароль: editor)
* user@chi.com (пароль: user)

## Тести:
Для тестів використовується окрема база sqlite в файлі. Запуск:
pip install -r requirements.txt
python -m pytest --cov=app tests/