"""
宝贝家庭 - SQLAlchemy 数据模型
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

db = SQLAlchemy()


class Child(db.Model):
    __tablename__ = 'children'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    avatar = db.Column(db.String(255))
    gender = db.Column(db.String(10), default='other')
    birthday = db.Column(db.Date)
    points = db.Column(db.Integer, default=0)
    badge = db.Column(db.String(100))
    is_active = db.Column(db.Integer, default=1)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    good_habits = db.relationship('GoodHabit', backref='child', lazy='dynamic',
                                   order_by='GoodHabit.sort_order')
    bad_habits = db.relationship('BadHabit', backref='child', lazy='dynamic',
                                   order_by='BadHabit.sort_order')
    todos = db.relationship('Todo', backref='child', lazy='dynamic',
                             order_by='Todo.sort_order')
    wishes = db.relationship('Wish', backref='child', lazy='dynamic',
                              order_by='Wish.sort_order')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'avatar': self.avatar,
            'gender': self.gender,
            'birthday': str(self.birthday) if self.birthday else None,
            'points': self.points,
            'badge': self.badge,
            'sort_order': self.sort_order,
        }


class GoodHabit(db.Model):
    __tablename__ = 'good_habits'
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('children.id'), nullable=False)
    title = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200))
    icon_url = db.Column(db.String(255))
    emoji = db.Column(db.String(10), default='⭐')
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Integer, default=1)
    total_days = db.Column(db.Integer, default=0)
    streak_days = db.Column(db.Integer, default=0)
    max_streak = db.Column(db.Integer, default=0)
    completed_today = db.Column(db.Integer, default=0)
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'child_id': self.child_id,
            'title': self.title,
            'description': self.description,
            'icon_url': self.icon_url,
            'emoji': self.emoji,
            'sort_order': self.sort_order,
            'total_days': self.total_days,
            'streak_days': self.streak_days,
            'max_streak': self.max_streak,
            'completed_today': bool(self.completed_today),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
        }


class BadHabit(db.Model):
    __tablename__ = 'bad_habits'
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('children.id'), nullable=False)
    title = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200))
    icon_url = db.Column(db.String(255))
    emoji = db.Column(db.String(10), default='😢')
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Integer, default=1)
    clean_days = db.Column(db.Integer, default=0)
    max_clean_days = db.Column(db.Integer, default=0)
    is_conquered = db.Column(db.Integer, default=0)
    conquered_at = db.Column(db.DateTime)
    occurred_today = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'child_id': self.child_id,
            'title': self.title,
            'description': self.description,
            'icon_url': self.icon_url,
            'emoji': self.emoji,
            'sort_order': self.sort_order,
            'clean_days': self.clean_days,
            'max_clean_days': self.max_clean_days,
            'is_conquered': bool(self.is_conquered),
            'conquered_at': self.conquered_at.isoformat() if self.conquered_at else None,
            'occurred_today': bool(self.occurred_today),
        }


class Todo(db.Model):
    __tablename__ = 'todos'
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('children.id'), nullable=False)
    title = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200))
    icon_url = db.Column(db.String(255))
    emoji = db.Column(db.String(10), default='📋')
    deadline_label = db.Column(db.String(50))
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Integer, default=1)
    status = db.Column(db.String(20), default='pending')
    completed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'child_id': self.child_id,
            'title': self.title,
            'description': self.description,
            'icon_url': self.icon_url,
            'emoji': self.emoji,
            'deadline_label': self.deadline_label,
            'sort_order': self.sort_order,
            'status': self.status,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
        }


class Wish(db.Model):
    __tablename__ = 'wishes'
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('children.id'), nullable=False)
    title = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(200))
    icon_url = db.Column(db.String(255))
    emoji = db.Column(db.String(10), default='🎁')
    sort_order = db.Column(db.Integer, default=0)
    is_active = db.Column(db.Integer, default=1)
    status = db.Column(db.String(20), default='pending')
    fulfilled_at = db.Column(db.DateTime)
    requirement_desc = db.Column(db.String(200))
    requirement_total = db.Column(db.Integer, default=0)
    requirement_done = db.Column(db.Integer, default=0)
    valid_until = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    requirements = db.relationship('WishRequirement', backref='wish', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'child_id': self.child_id,
            'title': self.title,
            'description': self.description,
            'icon_url': self.icon_url,
            'emoji': self.emoji,
            'sort_order': self.sort_order,
            'status': self.status,
            'fulfilled_at': self.fulfilled_at.isoformat() if self.fulfilled_at else None,
            'requirement_desc': self.requirement_desc,
            'requirement_total': self.requirement_total,
            'requirement_done': self.requirement_done,
            'valid_until': str(self.valid_until) if self.valid_until else None,
            'requirements': [r.to_dict() for r in self.requirements],
            'progress': f"{self.requirement_done}/{self.requirement_total}",
        }


class WishRequirement(db.Model):
    __tablename__ = 'wish_requirements'
    id = db.Column(db.Integer, primary_key=True)
    wish_id = db.Column(db.Integer, db.ForeignKey('wishes.id'), nullable=False)
    type = db.Column(db.String(20), nullable=False)
    ref_id = db.Column(db.Integer)
    target_count = db.Column(db.Integer, default=1)
    current_count = db.Column(db.Integer, default=0)
    description = db.Column(db.String(100), nullable=False)
    is_done = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            'id': self.id,
            'wish_id': self.wish_id,
            'type': self.type,
            'ref_id': self.ref_id,
            'target_count': self.target_count,
            'current_count': self.current_count,
            'description': self.description,
            'is_done': bool(self.is_done),
        }


class DailyLog(db.Model):
    __tablename__ = 'daily_logs'
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('children.id'), nullable=False)
    log_date = db.Column(db.Date, nullable=False)
    habit_type = db.Column(db.String(20), nullable=False)
    ref_id = db.Column(db.Integer, nullable=False)
    action = db.Column(db.String(50), nullable=False)
    points = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)


class RewardRule(db.Model):
    __tablename__ = 'reward_rules'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    points_cost = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(200))
    icon_url = db.Column(db.String(255))
    emoji = db.Column(db.String(10), default='🎁')
    is_active = db.Column(db.Integer, default=1)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'points_cost': self.points_cost,
            'description': self.description,
            'icon_url': self.icon_url,
            'emoji': self.emoji,
            'sort_order': self.sort_order,
        }


class Achievement(db.Model):
    __tablename__ = 'achievements'
    id = db.Column(db.Integer, primary_key=True)
    child_id = db.Column(db.Integer, db.ForeignKey('children.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200))
    achieved_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'child_id': self.child_id,
            'title': self.title,
            'description': self.description,
            'achieved_at': self.achieved_at.isoformat() if self.achieved_at else None,
        }


class Illustration(db.Model):
    __tablename__ = 'illustrations'
    id = db.Column(db.Integer, primary_key=True)
    keyword = db.Column(db.String(100), nullable=False)
    prompt = db.Column(db.Text)
    image_url = db.Column(db.String(500), nullable=False)
    source = db.Column(db.String(20), default='ai')
    width = db.Column(db.Integer)
    height = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.now)
