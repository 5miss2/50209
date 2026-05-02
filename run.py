import os
from app import create_app, db
from app.models import User, Category, Question, Answer, Exam, ExamQuestion, WrongQuestion, StudyRecord

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Category': Category,
        'Question': Question,
        'Answer': Answer,
        'Exam': Exam,
        'ExamQuestion': ExamQuestion,
        'WrongQuestion': WrongQuestion,
        'StudyRecord': StudyRecord
    }

@app.cli.command()
def init_db():
    """Initialize the database."""
    db.create_all()
    print('Database initialized.')

@app.cli.command()
def seed_data():
    """Seed the database with initial data."""
    from werkzeug.security import generate_password_hash
    
    admin = User(
        username='admin',
        email='admin@fakao.com',
        password_hash=generate_password_hash('admin123'),
        is_admin=True
    )
    db.session.add(admin)
    
    categories = [
        Category(name='法理学', description='法理学基础理论知识'),
        Category(name='宪法学', description='宪法学相关知识'),
        Category(name='民法', description='民事法律相关知识'),
        Category(name='刑法', description='刑事法律相关知识'),
        Category(name='行政法', description='行政法律相关知识'),
        Category(name='民事诉讼法', description='民事诉讼程序相关知识'),
        Category(name='刑事诉讼法', description='刑事诉讼程序相关知识'),
        Category(name='商经法', description='商法和经济法相关知识'),
    ]
    
    for cat in categories:
        db.session.add(cat)
    
    db.session.commit()
    print('Database seeded with initial data.')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
