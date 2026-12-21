# Блогикум. Часть 3

Учебный блог на Django. Пользователи могут создавать записи с изображениями,
откладывать публикацию, редактировать профили и оставлять комментарии.
Администратор управляет категориями, местоположениями и видимостью записей.

## Запуск

Для запуска нужен Python 3.12. Выполните команды из корня репозитория.

```sh
python3.12 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python blogicum/manage.py migrate
python blogicum/manage.py runserver
```

Откройте http://127.0.0.1:8000/. Чтобы посмотреть блог с примерами записей,
после миграций на пустой базе выполните `python blogicum/manage.py loaddata db.json`.
Для работы с категориями и местоположениями создайте администратора командой
`python blogicum/manage.py createsuperuser` и войдите в `/admin/`.

Шаблоны Практикума лежат в `blogicum/templates/`. Если администратор удалит
категорию, запись останется у автора. В `blogicum/overrides/` для этого случая
предусмотрена подпись «Без категории» вместо ссылки на удалённую страницу.

Письма при восстановлении пароля записываются в `blogicum/sent_emails/`.
Встроенные настройки рассчитаны на локальный запуск.

## Проверки

```sh
python -m pytest
python -m flake8 blogicum
python blogicum/manage.py check
python blogicum/manage.py makemigrations --check --dry-run
```
