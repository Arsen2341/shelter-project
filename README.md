# Веб-орієнтована система притулку для тварин

Курсова робота з дисципліни «Веб-технології та веб-дизайн». Python 3.10+, Django 5.2+, SQLite, Bootstrap 5.

## Запуск

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
python manage.py makemigrations shelter
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo      # (необов'язково) демонстраційні дані
python manage.py add_photos     # демонстраційні фото (потрібен Інтернет)
python manage.py runserver
```

* Сайт: http://127.0.0.1:8000/
* Адмінпанель: http://127.0.0.1:8000/admin/
* Тести: `python manage.py test`

Bootstrap підключається з CDN, тому потрібен доступ до Інтернету.
Фотографії тварин додаються в адмінпанелі (зберігаються в `media/animals/`).

## Маршрути

| URL | Доступ | Призначення |
|---|---|---|
| `/` | усі | головна |
| `/animals/`, `/animals/<id>/` | усі | каталог і картка тварини |
| `/animals/<id>/adopt/` | користувач | заявка на усиновлення |
| `/my-requests/` | користувач | власні заявки та їхні статуси |
| `/volunteer/` | користувач | заявка волонтера |
| `/news/`, `/news/<id>/` | усі | новини |
| `/register/`, `/login/`, `/logout/` | усі | автентифікація |
| `/reports/animals/`, `/reports/requests/` | адміністратор | звітні форми |
| `/admin/` | адміністратор | адмінпанель |

## Розгортання

`DEBUG=0`, `SECRET_KEY=...`, `ALLOWED_HOSTS=example.com` у змінних середовища;
`python manage.py collectstatic`; Gunicorn + Nginx, `media/` віддає Nginx.
