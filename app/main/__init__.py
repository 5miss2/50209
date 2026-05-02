from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.models import Exam, StudyRecord, WrongQuestion

main = Blueprint('main', __name__)

@main.route('/')
@login_required
def index():
    total_practice = Exam.query.filter_by(
        user_id=current_user.id
    ).count()
    
    total_questions = StudyRecord.query.filter_by(
        user_id=current_user.id,
        action='answer'
    ).count()
    
    correct_count = StudyRecord.query.filter_by(
        user_id=current_user.id,
        action='answer',
        is_correct=True
    ).count()
    
    overall_accuracy = 0
    if total_questions > 0:
        overall_accuracy = round((correct_count / total_questions) * 100, 1)
    
    wrong_count = WrongQuestion.query.filter_by(
        user_id=current_user.id
    ).count()
    
    recent_exams = Exam.query.filter_by(
        user_id=current_user.id,
        status='completed'
    ).order_by(Exam.completed_at.desc()).limit(5).all()
    
    return render_template('main/index.html',
                          total_practice=total_practice,
                          total_questions=total_questions,
                          correct_count=correct_count,
                          overall_accuracy=overall_accuracy,
                          wrong_count=wrong_count,
                          recent_exams=recent_exams)
