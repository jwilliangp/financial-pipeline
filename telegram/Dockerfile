FROM python:3.12-slim

WORKDIR /app

COPY telegram/requirements-telegram.txt .

RUN pip install --no-cache-dir -r requirements-telegram.txt

COPY ./src ./src

CMD ["python", "-m", "src.bot.telegram_bot"]