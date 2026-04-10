"""
Nayan Saathi Database Models
Exam State Persistence with SQLAlchemy
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Student(db.Model):
    """Student information"""
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    roll_number = db.Column(db.String(50), unique=True)
    language = db.Column(db.String(20), default='english')  # english, marathi, hindi
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    exam_sessions = db.relationship('ExamSession', backref='student', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'roll_number': self.roll_number,
            'language': self.language
        }


class ExamSession(db.Model):
    """Individual exam session for a student"""
    __tablename__ = 'exam_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    exam_type = db.Column(db.String(20), nullable=False)  # 'theory', 'practical', 'mixed'
    status = db.Column(db.String(20), default='in_progress')  # in_progress, completed, paused
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime)
    last_activity = db.Column(db.DateTime, default=datetime.utcnow)
    duration_seconds = db.Column(db.Integer, default=3600)  # 60 minutes
    
    # Progress tracking
    current_question_index = db.Column(db.Integer, default=0)
    total_questions = db.Column(db.Integer)
    questions_attempted = db.Column(db.Integer, default=0)
    
    exam_answers = db.relationship('ExamAnswer', backref='exam_session', lazy=True, cascade='all, delete-orphan')
    practical_progress = db.relationship('PracticalProgress', backref='exam_session', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'student_id': self.student_id,
            'exam_type': self.exam_type,
            'status': self.status,
            'start_time': self.start_time.isoformat(),
            'current_question_index': self.current_question_index,
            'questions_attempted': self.questions_attempted,
            'total_questions': self.total_questions,
            'duration_seconds': self.duration_seconds,
            'last_activity': self.last_activity.isoformat()
        }


class ExamAnswer(db.Model):
    """Individual student answer/response"""
    __tablename__ = 'exam_answers'
    
    id = db.Column(db.Integer, primary_key=True)
    exam_session_id = db.Column(db.Integer, db.ForeignKey('exam_sessions.id'), nullable=False)
    question_index = db.Column(db.Integer, nullable=False)
    question_text = db.Column(db.Text)
    selected_answer = db.Column(db.String(20))  # 'A', 'B', 'C', 'D' for MCQ, or custom for others
    correct_answer = db.Column(db.String(20))
    is_correct = db.Column(db.Boolean)
    answer_time = db.Column(db.DateTime, default=datetime.utcnow)
    time_taken_seconds = db.Column(db.Integer)  # Time spent on this question
    
    def to_dict(self):
        return {
            'id': self.id,
            'question_index': self.question_index,
            'selected_answer': self.selected_answer,
            'correct_answer': self.correct_answer,
            'is_correct': self.is_correct,
            'answer_time': self.answer_time.isoformat(),
            'time_taken_seconds': self.time_taken_seconds
        }


class PracticalProgress(db.Model):
    """Track practical exam task progress"""
    __tablename__ = 'practical_progress'
    
    id = db.Column(db.Integer, primary_key=True)
    exam_session_id = db.Column(db.Integer, db.ForeignKey('exam_sessions.id'), nullable=False)
    task_index = db.Column(db.Integer, nullable=False)
    task_name = db.Column(db.String(200))
    task_description = db.Column(db.Text)
    current_step = db.Column(db.Integer, default=0)  # 0, 1, 2 for 3-step tasks
    total_steps = db.Column(db.Integer, default=3)
    status = db.Column(db.String(20), default='not_started')  # not_started, in_progress, completed, failed
    start_time = db.Column(db.DateTime)
    completion_time = db.Column(db.DateTime)
    attempts = db.Column(db.Integer, default=0)
    errors = db.Column(db.Text)  # JSON string of errors encountered
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_index': self.task_index,
            'task_name': self.task_name,
            'current_step': self.current_step,
            'total_steps': self.total_steps,
            'status': self.status,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'completion_time': self.completion_time.isoformat() if self.completion_time else None,
            'attempts': self.attempts,
            'errors': self.errors
        }


class ExamResult(db.Model):
    """Final exam results"""
    __tablename__ = 'exam_results'
    
    id = db.Column(db.Integer, primary_key=True)
    exam_session_id = db.Column(db.Integer, db.ForeignKey('exam_sessions.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    total_questions = db.Column(db.Integer)
    correct_answers = db.Column(db.Integer)
    incorrect_answers = db.Column(db.Integer)
    skipped_questions = db.Column(db.Integer)
    practical_tasks_completed = db.Column(db.Integer)
    total_score = db.Column(db.Float)
    percentage = db.Column(db.Float)
    result_generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    result_data = db.Column(db.Text)  # JSON dump of detailed results
    
    def to_dict(self):
        return {
            'id': self.id,
            'exam_session_id': self.exam_session_id,
            'total_questions': self.total_questions,
            'correct_answers': self.correct_answers,
            'incorrect_answers': self.incorrect_answers,
            'practical_tasks_completed': self.practical_tasks_completed,
            'total_score': self.total_score,
            'percentage': self.percentage,
            'result_generated_at': self.result_generated_at.isoformat()
        }
