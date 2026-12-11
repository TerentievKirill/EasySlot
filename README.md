# Card Factory

Фабрика самостоятельных статических поздравительных страниц на `*.heartlab.app`.

## Как добавить открытку

Работаем в ветке `card-factory`. Каждая открытка — отдельная папка `cards/<slug>/` со своим `index.html`, стилями, скриптами и изображениями.

### 1. Создать страницу

В PowerShell из корня репозитория:

```powershell
git switch card-factory
git pull
$slug = "birthday-anna"
New-Item -ItemType Directory -Force "cards/$slug"
```

Положить в `cards/$slug/` файл `index.html` и все ресурсы открытки (например, `assets/photo.webp`, CSS и JS). Страница должна быть полностью самостоятельной: не рассчитывать на общую тему или файлы другой открытки.

Slug станет поддоменом: `birthday-anna.heartlab.app`. Используйте только строчные латинские буквы, цифры и дефисы; дефис не должен стоять в начале или конце. Не используйте зарезервированные имена вроде `www`, `api`, `admin`, `mail`.

### 2. Проверить

```powershell
python tools/validate.py $slug
```

Исправить ошибки, если проверка их найдёт.

### 3. Сохранить в Git

```powershell
git add "cards/$slug"
git commit -m "Add card: $slug"
git push origin card-factory
```

### 4. Опубликовать на VPS

Публикация выполняется отдельно от Git push. Нужны SSH-доступ и установленный `rsync`.

Сначала проверить, что именно будет скопировано:

```powershell
python tools/publish.py $slug --host root@<VPS_IP> --dry-run
```

Затем опубликовать:

```powershell
python tools/publish.py $slug --host root@<VPS_IP>
```

По умолчанию файлы копируются в `/opt/card-factory/cards/<slug>/`. Скрипт сам запускает валидатор. Он не меняет Nginx и не перезапускает сервисы.

Открыть страницу: `https://<slug>.heartlab.app/`.

## Важно

- DNS, wildcard-сертификат и Nginx уже настроены для поддоменов; отдельные записи и конфиги для каждой открытки не нужны.
- Публичная страница статическая. Не добавлять в неё пароли, API-ключи и другие секреты.
- Архив хранить вне публичного каталога `cards/`.
- Python 3.12+; сторонние пакеты для проверки не нужны.
