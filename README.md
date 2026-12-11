# Card Factory

Фабрика самостоятельных статических поздравительных страниц для `*.heartlab.app`.

## Принцип

- Каждая открытка — отдельный сайт в `cards/<slug>/`.
- Главный файл — `index.html`; CSS, JavaScript и изображения принадлежат самой открытке.
- Публичную раздачу выполняет уже установленный на VPS Nginx.
- Для публичной раздачи не нужны backend, БД, Docker или отдельный Nginx.

## Структура

```text
cards/story/index.html
cards/story/assets/...
cards/<next-slug>/index.html
archive/
tools/validate.py
tools/publish.py
deploy/nginx-card-factory.conf.example
```

## Проверка

Нужен Python 3.12+; сторонние пакеты не требуются.

```powershell
python tools/validate.py story
python tools/validate.py
```

Slug — одна DNS-метка: строчные латинские буквы, цифры и дефисы; дефис не может быть первым или последним символом.

## Публикация

```powershell
python tools/publish.py story --host user@your-vps --dry-run
python tools/publish.py story --host user@your-vps
```

По умолчанию содержимое карточки копируется в `/opt/card-factory/cards/<slug>/`. Путь меняется через `--remote-root`. Нужны SSH-доступ и rsync локально и на VPS. Скрипт не меняет Nginx и не перезапускает сервисы.

## Nginx и DNS

Пример wildcard-vhost находится в `deploy/nginx-card-factory.conf.example`. Это фрагмент для существующего Nginx, не отдельный сервис. Перед включением необходимо проверить текущие server-блоки и не затронуть уже работающие точные имена. Для HTTPS нужен сертификат с именами `heartlab.app` и `*.heartlab.app`. В Cloudflare wildcard DNS должен указывать на VPS.

## Архив

Архивные страницы хранятся вне публичного каталога `cards/`. Перемещать открытку в архив следует только после проверки, что её URL больше не должен обслуживаться.

## Новая открытка

1. Создать `cards/<slug>/`.
2. Добавить `index.html` и собственные ресурсы.
3. Выполнить `python tools/validate.py <slug>`.
4. Опубликовать через `tools/publish.py`.
5. Проверить `https://<slug>.heartlab.app/`.

Не размещайте секреты и приватные токены в публичных файлах.
