from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = '请先登录后再访问此页面。'

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    login_manager.init_app(app)
    
    from app.main import main as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from app.auth import auth as auth_blueprint
    app.register_blueprint(auth_blueprint, url_prefix='/auth')
    
    from app.question_bank import question_bank as question_bank_blueprint
    app.register_blueprint(question_bank_blueprint, url_prefix='/bank')
    
    from app.practice import practice as practice_blueprint
    app.register_blueprint(practice_blueprint, url_prefix='/practice')
    
    from app.exam import exam as exam_blueprint
    app.register_blueprint(exam_blueprint, url_prefix='/exam')
    
    from app.stats import stats as stats_blueprint
    app.register_blueprint(stats_blueprint, url_prefix='/stats')
    
    with app.app_context():
        db.create_all()
        
    return app

from app import models
