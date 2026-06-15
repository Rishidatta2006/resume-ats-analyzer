import os
import secrets
import warnings
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))


def _get_secret_key():
    secret_key = os.environ.get('SECRET_KEY')
    if secret_key:
        return secret_key
    if os.environ.get('FLASK_ENV') == 'development' or os.environ.get('FLASK_DEBUG') == '1':
        warnings.warn(
            'SECRET_KEY is not set. Using a temporary development key. '
            'Set SECRET_KEY in .env before deploying to production.',
            stacklevel=2,
        )
        return secrets.token_hex(32)
    raise RuntimeError(
        'SECRET_KEY environment variable is required. '
        'Copy .env.example to .env and set a secure value.'
    )


class Config:
    SECRET_KEY = _get_secret_key()
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or os.path.join(basedir, 'uploads')
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}

    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 25)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', '').lower() in ('1', 'true', 'yes')
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    ADMINS = [a.strip() for a in os.environ.get('ADMINS', '').split(',') if a.strip()]

    AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
    AWS_BUCKET_NAME = os.environ.get('AWS_BUCKET_NAME')

    MAX_RESUMES_PER_USER = 10
    ANALYSIS_TIMEOUT = 300

    @staticmethod
    def init_app(app):
        pass
