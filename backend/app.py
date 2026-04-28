from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from config import Config
import os

db = SQLAlchemy()
jwt = JWTManager()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    jwt.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    
    from routes.auth import auth_bp
    from routes.vocabulary import vocabulary_bp
    from routes.game import game_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(vocabulary_bp, url_prefix='/api/vocabulary')
    app.register_blueprint(game_bp, url_prefix='/api/game')
    
    with app.app_context():
        db.create_all()
        init_default_vocabulary()
    
    return app

def init_default_vocabulary():
    from models import Vocabulary, WordPair
    
    default_vocab = Vocabulary.query.filter_by(name='Default Vocabulary', is_public=True).first()
    if not default_vocab:
        default_vocab = Vocabulary(
            name='Default Vocabulary',
            user_id=0,
            is_public=True
        )
        db.session.add(default_vocab)
        db.session.flush()
        
        default_words = [
            {'english': 'apple', 'chinese': '苹果'},
            {'english': 'banana', 'chinese': '香蕉'},
            {'english': 'cat', 'chinese': '猫'},
            {'english': 'dog', 'chinese': '狗'},
            {'english': 'elephant', 'chinese': '大象'},
            {'english': 'fish', 'chinese': '鱼'},
            {'english': 'grape', 'chinese': '葡萄'},
            {'english': 'house', 'chinese': '房子'},
            {'english': 'ice', 'chinese': '冰'},
            {'english': 'juice', 'chinese': '果汁'},
            {'english': 'kite', 'chinese': '风筝'},
            {'english': 'lion', 'chinese': '狮子'},
            {'english': 'moon', 'chinese': '月亮'},
            {'english': 'nest', 'chinese': '鸟巢'},
            {'english': 'orange', 'chinese': '橙子'},
            {'english': 'panda', 'chinese': '熊猫'},
            {'english': 'queen', 'chinese': '女王'},
            {'english': 'rain', 'chinese': '雨'}
        ]
        
        for word in default_words:
            wp = WordPair(
                vocabulary_id=default_vocab.id,
                english=word['english'],
                chinese=word['chinese']
            )
            db.session.add(wp)
        
        db.session.commit()

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
