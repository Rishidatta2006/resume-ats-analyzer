from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from datetime import datetime, timedelta
from jose import jwt
from jose.exceptions import JWTError
from time import time
from flask import current_app
from app import db, login_manager
from config import Config

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    first_name = db.Column(db.String(64), nullable=True)
    last_name = db.Column(db.String(64), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    analyses = db.relationship('Analysis', backref='user', lazy='dynamic')

    def __repr__(self):
        return f'<User {self.email}>'

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def generate_token(self, expires_in=3600):
        return jwt.encode(
            {'id': self.id, 'exp': datetime.utcnow() + timedelta(seconds=expires_in)},
            Config.SECRET_KEY,
            algorithm='HS256'
        )
    
    @staticmethod
    def verify_token(token):
        try:
            data = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
            return User.query.get(data['id'])
        except JWTError:
            return None
        except Exception:
            return None

    def get_reset_password_token(self, expires_in=3600):
        return jwt.encode(
            {'reset_password': self.id, 'exp': datetime.utcnow() + timedelta(seconds=expires_in)},
            Config.SECRET_KEY,
            algorithm='HS256'
        )

    @staticmethod
    def verify_reset_password_token(token):
        try:
            data = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
            return User.query.get(data['reset_password'])
        except JWTError:
            return None
        except Exception:
            return None

@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id)) 