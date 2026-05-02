from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    study_records = db.relationship('StudyRecord', backref='user', lazy='dynamic')
    exams = db.relationship('Exam', backref='user', lazy='dynamic')
    wrong_questions = db.relationship('WrongQuestion', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(64), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=True)
    parent_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=True)
    
    children = db.relationship('Category', backref=db.backref('parent', remote_side=[id]), lazy='dynamic')
    questions = db.relationship('Question', backref='category', lazy='dynamic')
    
    def get_question_count(self):
        return self.questions.count()
    
    def __repr__(self):
        return f'<Category {self.name}>'

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    question_type = db.Column(db.String(20), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    difficulty = db.Column(db.Integer, default=1)
    explanation = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    answers = db.relationship('Answer', backref='question', lazy='dynamic', cascade='all, delete-orphan')
    exam_questions = db.relationship('ExamQuestion', backref='question', lazy='dynamic')
    wrong_questions = db.relationship('WrongQuestion', backref='question', lazy='dynamic')
    
    def get_correct_answer(self):
        return self.answers.filter_by(is_correct=True).first()
    
    def get_correct_answers(self):
        return self.answers.filter_by(is_correct=True).all()
    
    def is_correct_answer(self, answer_ids):
        if isinstance(answer_ids, (int, str)):
            answer_ids = [answer_ids]
        answer_ids = [int(aid) for aid in answer_ids]
        correct_ids = [a.id for a in self.get_correct_answers()]
        return set(answer_ids) == set(correct_ids)
    
    def __repr__(self):
        return f'<Question {self.id}>'

class Answer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    option_label = db.Column(db.String(5), nullable=False)
    is_correct = db.Column(db.Boolean, default=False)
    
    def __repr__(self):
        return f'<Answer {self.option_label}>'

class Exam(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(128), nullable=False)
    exam_type = db.Column(db.String(20), nullable=False)
    total_questions = db.Column(db.Integer, default=0)
    time_limit = db.Column(db.Integer, nullable=True)
    score = db.Column(db.Float, nullable=True)
    correct_count = db.Column(db.Integer, default=0)
    wrong_count = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default='pending')
    started_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    exam_questions = db.relationship('ExamQuestion', backref='exam', lazy='dynamic', cascade='all, delete-orphan')
    
    def get_elapsed_time(self):
        if self.started_at:
            end_time = self.completed_at or datetime.utcnow()
            return (end_time - self.started_at).total_seconds()
        return 0
    
    def calculate_score(self):
        correct = ExamQuestion.query.filter_by(exam_id=self.id, is_correct=True).count()
        total = self.total_questions
        if total > 0:
            self.correct_count = correct
            self.wrong_count = total - correct
            self.score = (correct / total) * 100
        return self.score
    
    def __repr__(self):
        return f'<Exam {self.title}>'

class ExamQuestion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exam.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)
    order = db.Column(db.Integer, nullable=False)
    user_answer = db.Column(db.String(256), nullable=True)
    is_correct = db.Column(db.Boolean, nullable=True)
    answered_at = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<ExamQuestion {self.id}>'

class WrongQuestion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=False)
    wrong_count = db.Column(db.Integer, default=1)
    last_answer = db.Column(db.String(256), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<WrongQuestion User:{self.user_id} Question:{self.question_id}>'

class StudyRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=True)
    question_id = db.Column(db.Integer, db.ForeignKey('question.id'), nullable=True)
    action = db.Column(db.String(50), nullable=False)
    is_correct = db.Column(db.Boolean, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.Index('idx_user_category', 'user_id', 'category_id'),)
    
    def __repr__(self):
        return f'<StudyRecord {self.action}>'
