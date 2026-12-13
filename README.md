# Інформаційна система громадської організації

Практична реалізація курсової роботи «Проєктування та реалізація бази даних для громадської організації».

Стек: Python 3.12+, FastAPI, PostgreSQL 16, SQLAlchemy 2, Jinja2, Bootstrap 5 (CDN).

## Запуск через Docker (рекомендовано)

1. Встановіть Docker Desktop і запустіть його.
2. У терміналі відкрийте каталог `ngo_management_system`.
3. Створіть `.env` на основі `.env.example`:
   - PowerShell: `Copy-Item .env.example .env`
   - CMD: `copy .env.example .env`
4. Запустіть:
   ```bash
   docker compose up --build
   ```
5. Відкрийте:
   - Сайт: http://localhost:8000
   - Swagger API: http://localhost:8000/docs
   - Health: http://localhost:8000/health
6. Початковий адміністратор:
   - логін: `admin`
   - пароль: `Admin123!`
   Змініть пароль після першого входу. Початкові дані завантажуються лише при порожній таблиці Members.

## Запуск без Docker

Потрібен PostgreSQL. Створіть БД `ngo_db`, встановіть залежності `pip install -r requirements.txt`, задайте `DATABASE_URL` у `.env`, потім:
```bash
uvicorn app.main:app --reload
```

## Структура

- `app/database.py` — підключення до PostgreSQL та сесії.
- `app/models.py` — 8 ORM-моделей.
- `app/schemas.py` — Pydantic-схеми та валідація API.
- `app/crud.py` — операції з БД.
- `app/auth.py` — хешування паролів, сесії та перевірка ролей.
- `app/main.py` — маршрути сайту та REST API.
- `app/templates/` — HTML-сторінки.
- `app/static/` — стилі.
- `sql/schema.sql` — фізична схема PostgreSQL, обмеження, індекси, тригери.
- `sql/seed.sql` — тестові дані.
- `sql/backup.sh` — приклад резервного копіювання.

## Основні можливості

- CRUD для проєктів, членів організації, ветеранів, прав доступу та записів про допомогу.
- Проміжні таблиці `project_members`, `member_permissions`, `project_veterans`.
- Авторизація, хешування паролів, ролі `admin`, `editor`, `viewer`.
- Перевірка дат, сум, унікальності логіна та назви права.
- Транзакції SQLAlchemy; зовнішні ключі та каскадні правила.
- Індекси для пошуку та зв'язків; тригер перевірки дат проєкту.
- Swagger UI для демонстрації API.

## Важливо щодо моделі з курсової

Збережено 8 сутностей і назви таблиць із розділів 2–3: `projects`, `members`, `project_members`, `permissions`, `member_permissions`, `veterans`, `project_veterans`, `assistance`. Для цілісності додано технічні первинні ключі до таблиць-зв'язків, унікальні складені обмеження та зовнішній ключ `assistance(project_id, veteran_id)` на `project_veterans`. `provider_id` посилається на `members.member_id`, оскільки в курсовій це ідентифікатор спеціаліста/особи, яка надала допомогу.
