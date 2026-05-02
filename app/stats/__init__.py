from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app import db
from app.models import Exam, ExamQuestion, Question, Answer, Category, WrongQuestion, StudyRecord
from datetime import datetime, timedelta
from sqlalchemy import func

stats = Blueprint('stats', __name__)

@stats.route('/')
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
    
    return render_template('stats/index.html',
                          total_practice=total_practice,
                          total_questions=total_questions,
                          correct_count=correct_count,
                          overall_accuracy=overall_accuracy,
                          wrong_count=wrong_count,
                          recent_exams=recent_exams)

@stats.route('/category')
@login_required
def category_stats():
    categories = Category.query.filter_by(parent_id=None).all()
    
    category_stats_list = []
    for cat in categories:
        total_questions = StudyRecord.query.filter_by(
            user_id=current_user.id,
            category_id=cat.id,
            action='answer'
        ).count()
        
        correct_count = StudyRecord.query.filter_by(
            user_id=current_user.id,
            category_id=cat.id,
            action='answer',
            is_correct=True
        ).count()
        
        accuracy = 0
        if total_questions > 0:
            accuracy = round((correct_count / total_questions) * 100, 1)
        
        wrong_count = WrongQuestion.query.join(Question).filter(
            WrongQuestion.user_id == current_user.id,
            Question.category_id == cat.id
        ).count()
        
        category_stats_list.append({
            'category': cat,
            'total_questions': total_questions,
            'correct_count': correct_count,
            'accuracy': accuracy,
            'wrong_count': wrong_count
        })
    
    return render_template('stats/category.html', category_stats=category_stats_list)

@stats.route('/weakness')
@login_required
def weakness_analysis():
    categories = Category.query.filter_by(parent_id=None).all()
    
    weaknesses = []
    for cat in categories:
        total_questions = StudyRecord.query.filter_by(
            user_id=current_user.id,
            category_id=cat.id,
            action='answer'
        ).count()
        
        if total_questions == 0:
            continue
        
        correct_count = StudyRecord.query.filter_by(
            user_id=current_user.id,
            category_id=cat.id,
            action='answer',
            is_correct=True
        ).count()
        
        accuracy = round((correct_count / total_questions) * 100, 1)
        
        wrong_count = WrongQuestion.query.join(Question).filter(
            WrongQuestion.user_id == current_user.id,
            Question.category_id == cat.id
        ).count()
        
        weaknesses.append({
            'category': cat,
            'total_questions': total_questions,
            'correct_count': correct_count,
            'accuracy': accuracy,
            'wrong_count': wrong_count,
            'priority': 'high' if accuracy < 60 else ('medium' if accuracy < 80 else 'low')
        })
    
    weaknesses.sort(key=lambda x: x['accuracy'])
    
    high_priority = [w for w in weaknesses if w['priority'] == 'high']
    medium_priority = [w for w in weaknesses if w['priority'] == 'medium']
    low_priority = [w for w in weaknesses if w['priority'] == 'low']
    
    return render_template('stats/weakness.html',
                          weaknesses=weaknesses,
                          high_priority=high_priority,
                          medium_priority=medium_priority,
                          low_priority=low_priority)

@stats.route('/trend')
@login_required
def trend_analysis():
    days = 30
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    daily_stats = db.session.query(
        func.date(StudyRecord.created_at).label('date'),
        func.count().label('total'),
        func.sum(func.case((StudyRecord.is_correct == True, 1), else_=0)).label('correct')
    ).filter(
        StudyRecord.user_id == current_user.id,
        StudyRecord.action == 'answer',
        StudyRecord.created_at >= start_date
    ).group_by(
        func.date(StudyRecord.created_at)
    ).order_by(
        func.date(StudyRecord.created_at)
    ).all()
    
    chart_labels = []
    chart_total = []
    chart_correct = []
    chart_accuracy = []
    
    for stat in daily_stats:
        chart_labels.append(str(stat.date))
        chart_total.append(stat.total)
        chart_correct.append(stat.correct or 0)
        accuracy = round((stat.correct / stat.total * 100) if stat.total > 0 else 0, 1)
        chart_accuracy.append(accuracy)
    
    recent_exams = Exam.query.filter_by(
        user_id=current_user.id,
        status='completed'
    ).order_by(Exam.completed_at.desc()).limit(10).all()
    
    exam_scores = []
    exam_labels = []
    for exam in recent_exams:
        exam_scores.append(exam.score or 0)
        exam_labels.append(exam.title[:10] + '...' if len(exam.title) > 10 else exam.title)
    
    exam_scores.reverse()
    exam_labels.reverse()
    
    return render_template('stats/trend.html',
                          chart_labels=chart_labels,
                          chart_total=chart_total,
                          chart_correct=chart_correct,
                          chart_accuracy=chart_accuracy,
                          exam_scores=exam_scores,
                          exam_labels=exam_labels)

@stats.route('/wrong/detail')
@login_required
def wrong_questions_detail():
    wrongs = WrongQuestion.query.filter_by(
        user_id=current_user.id
    ).order_by(WrongQuestion.wrong_count.desc()).all()
    
    category_wrong_count = {}
    for wrong in wrongs:
        cat_id = wrong.question.category_id
        if cat_id not in category_wrong_count:
            category_wrong_count[cat_id] = {
                'category': wrong.question.category,
                'count': 0,
                'questions': []
            }
        category_wrong_count[cat_id]['count'] += 1
        category_wrong_count[cat_id]['questions'].append(wrong)
    
    category_wrong_list = list(category_wrong_count.values())
    category_wrong_list.sort(key=lambda x: x['count'], reverse=True)
    
    return render_template('stats/wrong_detail.html',
                          category_wrong_list=category_wrong_list,
                          total_wrong=len(wrongs))
