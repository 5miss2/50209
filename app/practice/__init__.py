from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify, session
from flask_login import login_required, current_user
from app import db
from app.models import Exam, ExamQuestion, Question, Answer, WrongQuestion, StudyRecord, Category
from datetime import datetime
import random

practice = Blueprint('practice', __name__)

@practice.route('/<int:exam_id>')
@login_required
def exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.user_id != current_user.id:
        flash('您没有权限访问此考试', 'danger')
        return redirect(url_for('main.index'))
    
    if exam.status not in ['active', 'pending']:
        flash('此考试已完成', 'info')
        return redirect(url_for('practice.result', exam_id=exam_id))
    
    exam_questions = ExamQuestion.query.filter_by(exam_id=exam_id).order_by('order').all()
    
    if not exam_questions:
        flash('此考试没有题目', 'warning')
        return redirect(url_for('main.index'))
    
    current_eq = exam_questions[0]
    question = Question.query.get(current_eq.question_id)
    answers = Answer.query.filter_by(question_id=question.id).order_by('option_label').all()
    
    total = len(exam_questions)
    answered = ExamQuestion.query.filter_by(exam_id=exam_id).filter(ExamQuestion.user_answer != None).count()
    
    return render_template('practice/exam.html',
                          exam=exam,
                          question=question,
                          answers=answers,
                          current_index=0,
                          total=total,
                          answered=answered,
                          exam_question=current_eq)

@practice.route('/<int:exam_id>/question/<int:index>')
@login_required
def exam_question(exam_id, index):
    exam = Exam.query.get_or_404(exam_id)
    if exam.user_id != current_user.id:
        flash('您没有权限访问此考试', 'danger')
        return redirect(url_for('main.index'))
    
    exam_questions = ExamQuestion.query.filter_by(exam_id=exam_id).order_by('order').all()
    
    if index < 0 or index >= len(exam_questions):
        flash('题目索引无效', 'warning')
        return redirect(url_for('practice.exam', exam_id=exam_id))
    
    current_eq = exam_questions[index]
    question = Question.query.get(current_eq.question_id)
    answers = Answer.query.filter_by(question_id=question.id).order_by('option_label').all()
    
    total = len(exam_questions)
    answered = ExamQuestion.query.filter_by(exam_id=exam_id).filter(ExamQuestion.user_answer != None).count()
    
    return render_template('practice/exam.html',
                          exam=exam,
                          question=question,
                          answers=answers,
                          current_index=index,
                          total=total,
                          answered=answered,
                          exam_question=current_eq)

@practice.route('/<int:exam_id>/submit', methods=['POST'])
@login_required
def submit_answer(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.user_id != current_user.id:
        return jsonify({'success': False, 'message': '无权访问'})
    
    question_id = request.form.get('question_id')
    index = int(request.form.get('index', 0))
    action = request.form.get('action', 'next')
    
    exam_question = ExamQuestion.query.filter_by(exam_id=exam_id, question_id=question_id).first()
    if not exam_question:
        return jsonify({'success': False, 'message': '题目不存在'})
    
    question = Question.query.get(question_id)
    
    if question.question_type == 'multiple':
        user_answers = request.form.getlist('answer')
        user_answer_str = ','.join(user_answers)
    else:
        user_answers = [request.form.get('answer')] if request.form.get('answer') else []
        user_answer_str = user_answers[0] if user_answers else None
    
    if user_answer_str:
        is_correct = question.is_correct_answer(user_answers)
        exam_question.user_answer = user_answer_str
        exam_question.is_correct = is_correct
        exam_question.answered_at = datetime.utcnow()
        
        study_record = StudyRecord(
            user_id=current_user.id,
            category_id=question.category_id,
            question_id=question.id,
            action='answer',
            is_correct=is_correct
        )
        db.session.add(study_record)
        
        if not is_correct:
            wrong = WrongQuestion.query.filter_by(
                user_id=current_user.id,
                question_id=question.id
            ).first()
            
            if wrong:
                wrong.wrong_count += 1
                wrong.last_answer = user_answer_str
            else:
                wrong = WrongQuestion(
                    user_id=current_user.id,
                    question_id=question.id,
                    wrong_count=1,
                    last_answer=user_answer_str
                )
                db.session.add(wrong)
        
        db.session.commit()
    
    exam_questions = ExamQuestion.query.filter_by(exam_id=exam_id).order_by('order').all()
    total = len(exam_questions)
    
    if action == 'submit':
        return _finish_exam(exam)
    
    next_index = index + 1
    if next_index >= total:
        next_index = total - 1
    
    return redirect(url_for('practice.exam_question', exam_id=exam_id, index=next_index))

@practice.route('/<int:exam_id>/finish', methods=['POST'])
@login_required
def finish_exam(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.user_id != current_user.id:
        flash('您没有权限访问此考试', 'danger')
        return redirect(url_for('main.index'))
    
    return _finish_exam(exam)

def _finish_exam(exam):
    exam.status = 'completed'
    exam.completed_at = datetime.utcnow()
    exam.calculate_score()
    db.session.commit()
    return redirect(url_for('practice.result', exam_id=exam.id))

@practice.route('/<int:exam_id>/result')
@login_required
def result(exam_id):
    exam = Exam.query.get_or_404(exam_id)
    if exam.user_id != current_user.id:
        flash('您没有权限访问此结果', 'danger')
        return redirect(url_for('main.index'))
    
    exam_questions = ExamQuestion.query.filter_by(exam_id=exam_id).all()
    questions_with_details = []
    
    for eq in exam_questions:
        question = Question.query.get(eq.question_id)
        answers = Answer.query.filter_by(question_id=question.id).order_by('option_label').all()
        correct_answers = [a for a in answers if a.is_correct]
        
        user_answers = []
        if eq.user_answer:
            user_answer_ids = eq.user_answer.split(',')
            user_answers = [Answer.query.get(int(aid)) for aid in user_answer_ids if aid]
        
        questions_with_details.append({
            'exam_question': eq,
            'question': question,
            'answers': answers,
            'correct_answers': correct_answers,
            'user_answers': user_answers
        })
    
    return render_template('practice/result.html',
                          exam=exam,
                          questions_with_details=questions_with_details)

@practice.route('/random', methods=['GET', 'POST'])
@login_required
def random_practice():
    if request.method == 'POST':
        category_id = request.form.get('category_id')
        num_questions = int(request.form.get('num_questions', 10))
        
        if category_id:
            questions = Question.query.filter_by(category_id=category_id).all()
        else:
            questions = Question.query.all()
        
        if not questions:
            flash('没有可用的题目', 'warning')
            return redirect(url_for('practice.random_practice'))
        
        if len(questions) < num_questions:
            num_questions = len(questions)
        
        selected_questions = random.sample(questions, num_questions)
        
        category = None
        if category_id:
            category = Category.query.get(category_id)
            title = f'{category.name} 随机练习 ({num_questions}题)'
        else:
            title = f'全科随机练习 ({num_questions}题)'
        
        exam = Exam(
            user_id=current_user.id,
            title=title,
            exam_type='random',
            total_questions=num_questions,
            status='active',
            started_at=datetime.utcnow()
        )
        db.session.add(exam)
        db.session.flush()
        
        for i, q in enumerate(selected_questions):
            eq = ExamQuestion(
                exam_id=exam.id,
                question_id=q.id,
                order=i
            )
            db.session.add(eq)
        
        db.session.commit()
        
        return redirect(url_for('practice.exam', exam_id=exam.id))
    
    categories = Category.query.filter_by(parent_id=None).all()
    return render_template('practice/random_practice.html', categories=categories)
