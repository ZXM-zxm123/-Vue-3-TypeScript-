from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    vocabularies = db.relationship('Vocabulary', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    scores = db.relationship('GameScore', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }

class Vocabulary(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_public = db.Column(db.Boolean, default=False)
    
    words = db.relationship('WordPair', backref='vocabulary', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self, include_words=False):
        result = {
            'id': self.id,
            'name': self.name,
            'user_id': self.user_id,
            'created_at': self.created_at.isoformat(),
            'is_public': self.is_public,
            'word_count': self.words.count()
        }
        if include_words:
            result['words'] = [word.to_dict() for word in self.words.all()]
        return result

class WordPair(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vocabulary_id = db.Column(db.Integer, db.ForeignKey('vocabulary.id'), nullable=False, index=True)
    english = db.Column(db.String(100), nullable=False)
    chinese = db.Column(db.String(100), nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'english': self.english,
            'chinese': self.chinese
        }

class GameScore(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    score = db.Column(db.Integer, nullable=False)
    max_combo = db.Column(db.Integer, default=0)
    steps_used = db.Column(db.Integer, nullable=False)
    vocabulary_name = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username,
            'score': self.score,
            'max_combo': self.max_combo,
            'steps_used': self.steps_used,
            'vocabulary_name': self.vocabulary_name,
            'created_at': self.created_at.isoformat()
        }
