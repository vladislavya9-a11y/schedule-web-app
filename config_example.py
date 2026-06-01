import os

class Config:
    SECRET_KEY = 'your-secret-key-change-it'
    SQLALCHEMY_DATABASE_URI = 'postgresql://username:password@localhost/schedule_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Mail settings (для отправки логина/пароля)
    MAIL_SERVER = 'smtp.yandex.ru'  # или ваш SMTP
    MAIL_PORT = 465
    MAIL_USE_SSL = True
    MAIL_USERNAME = 'your-email@example.com'
    MAIL_PASSWORD = 'your-email-password'
    MAIL_DEFAULT_SENDER = MAIL_USERNAME
    SCHEDULE_SOURCE = 'ruz'   # или 'local_db'