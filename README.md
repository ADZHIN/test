# Telegram read report bot

Бот для Telegram, который отправляет отчет владельцу, когда получатель нажимает кнопку **«✅ Прочитал»**.

> Важно: Telegram Bot API не дает ботам прямого события «пользователь просто прочитал сообщение».
> Поэтому реализован надежный workaround через кнопку подтверждения прочтения.

## Установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Настройка

1. Создайте бота через [@BotFather](https://t.me/BotFather), получите `BOT_TOKEN`.
2. Узнайте свой `chat_id` (владелец/отправитель отчетов).
3. Создайте `.env` по примеру `.env.example`:

```bash
cp .env.example .env
```

Заполните:

- `BOT_TOKEN`
- `OWNER_CHAT_ID`

## Запуск

```bash
export $(grep -v '^#' .env | xargs)
python telegram_read_report_bot.py
```

## Использование

В чате с ботом (только от `OWNER_CHAT_ID`) используйте команду:

```text
/send_readable <chat_id> <текст>
```

Пример:

```text
/send_readable 987654321 Привет! Подтверди, когда прочитаешь.
```

Получатель увидит кнопку **«✅ Прочитал»**. После нажатия бот отправит владельцу отчет с:

- кто подтвердил
- chat id
- message id
- время подтверждения (UTC)
