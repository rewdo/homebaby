"""
好习惯/坏习惯 - API 蓝图
"""
from flask import Blueprint, jsonify, request
from datetime import datetime, date
from models import db, Child, GoodHabit, BadHabit, DailyLog
from config import Config

habits_bp = Blueprint('habits', __name__)


# ===================== 好习惯 =====================

@habits_bp.route('/good', methods=['GET'])
def list_good_habits():
    child_id = request.args.get('child_id', type=int, default=1)
    habits = GoodHabit.query.filter_by(child_id=child_id, is_active=1)\
        .order_by(GoodHabit.sort_order).all()
    return jsonify([h.to_dict() for h in habits])


@habits_bp.route('/good', methods=['POST'])
def create_good_habit():
    data = request.get_json()
    habit = GoodHabit(
        child_id=data.get('child_id', 1),
        title=data['title'],
        description=data.get('description', ''),
        icon_url=data.get('icon_url'),
        emoji=data.get('emoji', '⭐'),
        sort_order=data.get('sort_order', 0),
    )
    db.session.add(habit)
    db.session.commit()
    return jsonify(habit.to_dict()), 201


@habits_bp.route('/good/<int:habit_id>', methods=['PUT'])
def update_good_habit(habit_id):
    habit = db.session.get(GoodHabit, habit_id)
    if not habit:
        return jsonify({'error': '未找到'}), 404
    data = request.get_json()
    for field in ('title', 'description', 'icon_url', 'emoji', 'sort_order'):
        if field in data:
            setattr(habit, field, data[field])
    db.session.commit()
    return jsonify(habit.to_dict())


@habits_bp.route('/good/<int:habit_id>', methods=['DELETE'])
def delete_good_habit(habit_id):
    habit = db.session.get(GoodHabit, habit_id)
    if not habit:
        return jsonify({'error': '未找到'}), 404
    habit.is_active = 0
    db.session.commit()
    return jsonify({'ok': True})


@habits_bp.route('/good/<int:habit_id>/toggle', methods=['POST'])
def toggle_good_habit(habit_id):
    """切换好习惯完成状态"""
    habit = db.session.get(GoodHabit, habit_id)
    if not habit:
        return jsonify({'error': '未找到'}), 404
    
    today = date.today()
    
    if habit.completed_today:
        # 取消完成
        habit.completed_today = 0
        habit.total_days = max(0, habit.total_days - 1)
        habit.streak_days = max(0, habit.streak_days - 1)
        # 减积分
        child = db.session.get(Child, habit.child_id)
        if child:
            child.points = max(0, child.points - Config.POINTS_GOOD_HABIT)
        # 删除日志
        DailyLog.query.filter_by(
            child_id=habit.child_id, log_date=today,
            habit_type='good', ref_id=habit.id
        ).delete()
    else:
        # 标记完成
        habit.completed_today = 1
        habit.completed_at = datetime.now()
        habit.total_days += 1
        habit.streak_days += 1
        if habit.streak_days > habit.max_streak:
            habit.max_streak = habit.streak_days
        # 加积分
        child = db.session.get(Child, habit.child_id)
        if child:
            child.points += Config.POINTS_GOOD_HABIT
        # 日志
        log = DailyLog(
            child_id=habit.child_id, log_date=today,
            habit_type='good', ref_id=habit.id,
            action='good_habit_done',
            points=Config.POINTS_GOOD_HABIT
        )
        db.session.add(log)
    
    db.session.commit()
    return jsonify(habit.to_dict())


@habits_bp.route('/good/batch', methods=['POST'])
def batch_good_habits():
    """批量操作：toggle / delete"""
    data = request.get_json()
    action = data.get('action')
    ids = data.get('ids', [])
    
    if action == 'toggle':
        for hid in ids:
            habit = db.session.get(GoodHabit, hid)
            if habit and not habit.completed_today:
                toggle_good_habit(hid)
        return jsonify({'ok': True})
    elif action == 'delete':
        GoodHabit.query.filter(GoodHabit.id.in_(ids)).update(
            {GoodHabit.is_active: 0}, synchronize_session=False)
        db.session.commit()
        return jsonify({'ok': True})
    
    return jsonify({'error': '未知操作'}), 400


# ===================== 坏习惯 =====================

@habits_bp.route('/bad', methods=['GET'])
def list_bad_habits():
    child_id = request.args.get('child_id', type=int, default=1)
    include_conquered = request.args.get('include_conquered', type=bool, default=False)
    query = BadHabit.query.filter_by(child_id=child_id, is_active=1)
    if not include_conquered:
        query = query.filter_by(is_conquered=0)
    habits = query.order_by(BadHabit.sort_order).all()
    return jsonify([h.to_dict() for h in habits])


@habits_bp.route('/bad', methods=['POST'])
def create_bad_habit():
    data = request.get_json()
    habit = BadHabit(
        child_id=data.get('child_id', 1),
        title=data['title'],
        description=data.get('description', ''),
        icon_url=data.get('icon_url'),
        emoji=data.get('emoji', '😢'),
        sort_order=data.get('sort_order', 0),
    )
    db.session.add(habit)
    db.session.commit()
    return jsonify(habit.to_dict()), 201


@habits_bp.route('/bad/<int:habit_id>', methods=['PUT'])
def update_bad_habit(habit_id):
    habit = db.session.get(BadHabit, habit_id)
    if not habit:
        return jsonify({'error': '未找到'}), 404
    data = request.get_json()
    for field in ('title', 'description', 'icon_url', 'emoji', 'sort_order'):
        if field in data:
            setattr(habit, field, data[field])
    db.session.commit()
    return jsonify(habit.to_dict())


@habits_bp.route('/bad/<int:habit_id>', methods=['DELETE'])
def delete_bad_habit(habit_id):
    habit = db.session.get(BadHabit, habit_id)
    if not habit:
        return jsonify({'error': '未找到'}), 404
    habit.is_active = 0
    db.session.commit()
    return jsonify({'ok': True})


@habits_bp.route('/bad/<int:habit_id>/toggle', methods=['POST'])
def toggle_bad_habit(habit_id):
    """切换坏习惯「今天出现/未出现」"""
    habit = db.session.get(BadHabit, habit_id)
    if not habit:
        return jsonify({'error': '未找到'}), 404
    habit.occurred_today = 0 if habit.occurred_today else 1
    db.session.commit()
    return jsonify(habit.to_dict())
