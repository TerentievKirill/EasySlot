# Отправка грамоты example5

На VPS в /EasySlot/.env задайте TELEGRAM_BOT_TOKEN и TELEGRAM_CHAT_ID.
Используйте новый токен после отзыва старого в BotFather. Начните диалог с ботом.
Файл .env должен оставаться вне Git и публичного каталога, с правами 600.
Для Debian/Ubuntu с python3-venv от root выполните

```sh
cd /EasySlot
git pull --ff-only origin card-factory
python3 -m venv /opt/card-gift
/opt/card-gift/bin/pip install flask requests gunicorn
install -m 644 relay/gift.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now gift.service
```

Сервису нужен доступ на чтение /EasySlot/relay. В http Nginx добавьте

```nginx
limit_req_zone $binary_remote_addr zone=cardgift:1m rate=3r/m;
```

В HTTPS server для example5.heartlab.app добавьте

```nginx
location = /api/example5/gift {
    limit_req zone=cardgift burst=2 nodelay;
    client_max_body_size 2k;
    proxy_pass http://127.0.0.1:8765;
}
```

Выполните nginx -t && systemctl reload nginx и опубликуйте cards/example5
по основной инструкции. Проверьте получение тестового подарка в Telegram.
При сбое смотрите journalctl -u gift. Повторных попыток нет.
Форма публичная, отправитель не аутентифицирован. При изменении дизайна
замените emily.jpg копией скачанной грамоты и перезапустите gift.service.
