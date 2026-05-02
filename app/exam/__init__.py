from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Exam, ExamQuestion, Question, Answer, Category, WrongQuestion, StudyRecord
from datetime import datetime
import random

exam = Blueprint('exam', __name__)

MOCK_EXAM_CONFIG = {
    'objective': {
        'title': '客观题模拟考试',
        'total_questions': 100,
        'time_limit': 180,
        'description': '法考客观题模拟，共100题，限时180分钟'
    },
    'subjective': {
        'title': '主观题模拟考试',
        'total_questions': 5,
        'time_limit': 240,
        'description': '法考主观题模拟，限时240分钟'
    },
    'quick': {
        'title': '快速测评',
        'total_questions': 20,
        'time_limit': 30,
        'description': '快速测评，20题限时30分钟'
    }
}

@exam.route('/')
@login_required
def index():
    completed_exams = Exam.query.filter_by(
        user_id=current_user.id,
        exam_type='mock',
        status='completed'
    ).order_by(Exam.completed_at.desc()).limit(10).all()
    
    return render_template('exam/index.html',
                          exam_configs=MOCK_EXAM_CONFIG,
                          completed_exams=completed_exams)

@exam.route('/start/<exam_type>')
@login_required
def start_exam(exam_type):
    if exam_type not in MOCK_EXAM_CONFIG:
        flash('无效的考试类型', 'danger')
        return redirect(url_for('exam.index'))
    
    config = MOCK_EXAM_CONFIG[exam_type]
    
    all_questions = Question.query.all()
    
    if len(all_questions) < config['total_questions']:
        flash(f'题库题目不足，当前只有 {len(all_questions)} 题', 'warning')
        num_questions = len(all_questions)
    else:
        num_questions = config['total_questions']
    
    if num_questions == 0:
        flash('题库中没有题目，请先添加题目', 'warning')
        return redirect(url_for('exam.index'))
    
    selected_questions = random.sample(all_questions, num_questions)
    
    new_exam = Exam(
        user_id=current_user.id,
        title=config['title'],
        exam_type='mock',
        total_questions=num_questions,
        time_limit=config['time_limit'],
        status='active',
        started_at=datetime.utcnow()
    )
    db.session.add(new_exam)
    db.session.flush()
    
    for i, q in enumerate(selected_questions):
        eq = ExamQuestion(
            exam_id=new_exam.id,
            question_id=q.id,
            order=i
        )
        db.session.add(eq)
    
    db.session.commit()
    
    return redirect(url_for('exam.do_exam', exam_id=new_exam.id))

@exam.route('/do/<int:exam_id>')
@login_required
def do_exam(exam_id):
    exam_obj = Exam.query.get_or_404(exam_id)
    if exam_obj.user_id != current_user.id:
        flash('您没有权限访问此考试', 'danger')
        return redirect(url_for('exam.index'))
    
    if exam_obj.status == 'completed':
        return redirect(url_for('exam.result', exam_id=exam_id))
    
    if exam_obj.status == 'pending':
        exam_obj.status = 'active'
        exam_obj.started_at = datetime.utcnow()
        db.session.commit()
    
    exam_questions = ExamQuestion.query.filter_by(exam_id=exam_id).order_by('order').all()
    
    if not exam_questions:
        flash('此考试没有题目', 'warning')
        return redirect(url_for('exam.index'))
    
    remaining_time = None
    if exam_obj.time_limit:
        elapsed = exam_obj.get_elapsed_time()
        remaining_time = max(0, exam_obj.time_limit * 60 - int(elapsed))
    
    current_eq = exam_questions[0]
    question = Question.query.get(current_eq.question_id)
    answers = Answer.query.filter_by(question_id=question.id).order_by('option_label').all()
    
    total = len(exam_questions)
    answered = ExamQuestion.query.filter_by(exam_id=exam_id).filter(ExamQuestion.user_answer != None).count()
    
    return render_template('exam/do_exam.html',
                          exam=exam_obj,
                          question=question,
                          answers=answers,
                          current_index=0,
                          total=total,
                          answered=answered,
                          remaining_time=remaining_time,
                          exam_question=current_eq,
                          exam_questions=exam_questions)

@exam.route('/<int:exam_id>/question/<int:index>')
@login_required
def exam_question(exam_id, index):
    exam_obj = Exam.query.get_or_404(exam_id)
    if exam_obj.user_id != current_user.id:
        flash('您没有权限访问此考试', 'danger')
        return redirect(url_for('exam.index'))
    
    if exam_obj.status == 'completed':
        return redirect(url_for('exam.result', exam_id=exam_id))
    
    exam_questions = ExamQuestion.query.filter_by(exam_id=exam_id).order_by('order').all()
    
    if index < 0 or index >= len(exam_questions):
        flash('题目索引无效', 'warning')
        return redirect(url_for('exam.do_exam', exam_id=exam_id))
    
    remaining_time = None
    if exam_obj.time_limit:
        elapsed = exam_obj.get_elapsed_time()
        remaining_time = max(0, exam_obj.time_limit * 60 - int(elapsed))
    
    current_eq = exam_questions[index]
    question = Question.query.get(current_eq.question_id)
    answers = Answer.query.filter_by(question_id=question.id).order_by('option_label').all()
    
    total = len(exam_questions)
    answered = ExamQuestion.query.filter_by(exam_id=exam_id).filter(ExamQuestion.user_answer != None).count()
    
    return render_template('exam/do_exam.html',
                          exam=exam_obj,
                          question=question,
                          answers=answers,
                          current_index=index,
                          total=total,
                          answered=answered,
                          remaining_time=remaining_time,
                          exam_question=current_eq,
                          exam_questions=exam_questions)

@exam.route('/<int:exam_id>/submit', methods=['POST'])
@login_required
def submit_answer(exam_id):
    exam_obj = Exam.query.get_or_404(exam_id)
    if exam_obj.user_id != current_user.id:
        flash('您没有权限访问此考试', 'danger')
        return redirect(url_for('exam.index'))
    
    question_id = request.form.get('question_id')
    index = int(request.form.get('index', 0))
    action = request.form.get('action', 'next')
    
    exam_question = ExamQuestion.query.filter_by(exam_id=exam_id, question_id=question_id).first()
    if not exam_question:
        flash('题目不存在', 'warning')
        return redirect(url_for('exam.do_exam', exam_id=exam_id))
    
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
        return _finish_exam(exam_obj)
    
    if action == 'prev':
        next_index = max(0, index - 1)
    else:
        next_index = min(total - 1, index + 1)
    
    return redirect(url_for('exam.exam_question', exam_id=exam_id, index=next_index))

@exam.route('/<int:exam_id>/finish', methods=['POST'])
@login_required
def finish_exam(exam_id):
    exam_obj = Exam.query.get_or_404(exam_id)
    if exam_obj.user_id != current_user.id:
        flash('您没有权限访问此考试', 'danger')
        return redirect(url_for('exam.index'))
    
    return _finish_exam(exam_obj)

def _finish_exam(exam_obj):
    exam_obj.status = 'completed'
    exam_obj.completed_at = datetime.utcnow()
    exam_obj.calculate_score()
    db.session.commit()
    return redirect(url_for('exam.result', exam_id=exam_obj.id))

@exam.route('/<int:exam_id>/result')
@login_required
def result(exam_id):
    exam_obj = Exam.query.get_or_404(exam_id)
    if exam_obj.user_id != current_user.id:
        flash('您没有权限访问此结果', 'danger')
        return redirect(url_for('exam.index'))
    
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
    
    return render_template('exam/result.html',
                          exam=exam_obj,
                          questions_with_details=questions_with_details)

@exam.route('/history')
@login_required
def history():
    exams = Exam.query.filter_by(
        user_id=current_user.id,
        exam_type='mock',
        status='completed'
    ).order_by(Exam.completed_at.desc()).all()
    
    return render_template('exam/history.html', exams=exams)
