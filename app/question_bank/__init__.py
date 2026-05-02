from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Category, Question, Answer, StudyRecord, WrongQuestion, Exam, ExamQuestion
from datetime import datetime

question_bank = Blueprint('question_bank', __name__)

@question_bank.route('/')
@login_required
def index():
    categories = Category.query.filter_by(parent_id=None).all()
    return render_template('bank/index.html', categories=categories)

@question_bank.route('/category/<int:category_id>')
@login_required
def category_detail(category_id):
    category = Category.query.get_or_404(category_id)
    subcategories = category.children.all()
    questions = Question.query.filter_by(category_id=category_id).all()
    return render_template('bank/category_detail.html', 
                          category=category, 
                          subcategories=subcategories,
                          questions=questions)

@question_bank.route('/question/<int:question_id>')
@login_required
def question_detail(question_id):
    question = Question.query.get_or_404(question_id)
    return render_template('bank/question_detail.html', question=question)

@question_bank.route('/practice/<int:category_id>')
@login_required
def start_practice(category_id):
    category = Category.query.get_or_404(category_id)
    questions = Question.query.filter_by(category_id=category_id).all()
    
    if not questions:
        flash('该分类下暂无题目', 'warning')
        return redirect(url_for('question_bank.category_detail', category_id=category_id))
    
    exam = Exam(
        user_id=current_user.id,
        title=f'{category.name} 专项练习',
        exam_type='practice',
        total_questions=len(questions),
        status='active',
        started_at=datetime.utcnow()
    )
    db.session.add(exam)
    db.session.flush()
    
    for i, q in enumerate(questions):
        eq = ExamQuestion(
            exam_id=exam.id,
            question_id=q.id,
            order=i
        )
        db.session.add(eq)
    
    db.session.commit()
    
    return redirect(url_for('practice.exam', exam_id=exam.id))

@question_bank.route('/wrong')
@login_required
def wrong_questions():
    wrongs = WrongQuestion.query.filter_by(user_id=current_user.id).all()
    return render_template('bank/wrong_questions.html', wrongs=wrongs)

@question_bank.route('/wrong/practice')
@login_required
def practice_wrong():
    wrongs = WrongQuestion.query.filter_by(user_id=current_user.id).all()
    
    if not wrongs:
        flash('暂无错题需要练习', 'warning')
        return redirect(url_for('question_bank.wrong_questions'))
    
    questions = [w.question for w in wrongs]
    
    exam = Exam(
        user_id=current_user.id,
        title='错题专项练习',
        exam_type='wrong_practice',
        total_questions=len(questions),
        status='active',
        started_at=datetime.utcnow()
    )
    db.session.add(exam)
    db.session.flush()
    
    for i, q in enumerate(questions):
        eq = ExamQuestion(
            exam_id=exam.id,
            question_id=q.id,
            order=i
        )
        db.session.add(eq)
    
    db.session.commit()
    
    return redirect(url_for('practice.exam', exam_id=exam.id))
