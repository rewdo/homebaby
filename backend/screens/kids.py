"""
儿童档案 - API 蓝图
"""
from flask import Blueprint, jsonify, request
from datetime import datetime, date, timedelta
from models import db, Child, GoodHabit, BadHabit, Todo, Wish
from models import DailyLog, RewardRule, Achievement

kids_bp = Blueprint('kids', __name__)


@kids_bp.route('', methods=['GET'])
def list_kids():
    kids = Child.query.filter_by(is_active=1).order_by(Child.sort_order).all()
    return jsonify([k.to_dict() for k in kids])


@kids_bp.route('/<int:kid_id>', methods=['GET'])
def get_kid(kid_id):
    kid = db.session.get(Child, kid_id)
    if not kid:
        return jsonify({'error': '未找到'}), 404
    return jsonify(kid.to_dict())


@kids_bp.route('', methods=['POST'])
def create_kid():
    data = request.get_json()
    kid = Child(
        name=data['name'],
        avatar=data.get('avatar'),
        gender=data.get('gender', 'other'),
        birthday=(
            datetime.strptime(data['birthday'], '%Y-%m-%d').date()
            if data.get('birthday') else None
        ),
        sort_order=data.get('sort_order', 0),
    )
    db.session.add(kid)
    db.session.commit()
    return jsonify(kid.to_dict()), 201


@kids_bp.route('/<int:kid_id>', methods=['PUT'])
def update_kid(kid_id):
    kid = db.session.get(Child, kid_id)
    if not kid:
        return jsonify({'error': '未找到'}), 404
    data = request.get_json()
    for field in ('name', 'avatar', 'gender', 'badge', 'sort_order'):
        if field in data:
            setattr(kid, field, data[field])
    if 'birthday' in data and data['birthday']:
        kid.birthday = datetime.strptime(data['birthday'], '%Y-%m-%d').date()
    db.session.commit()
    return jsonify(kid.to_dict())


@kids_bp.route('/<int:kid_id>', methods=['DELETE'])
def delete_kid(kid_id):
    kid = db.session.get(Child, kid_id)
    if not kid:
        return jsonify({'error': '未找到'}), 404
    kid.is_active = 0
    db.session.commit()
    return jsonify({'ok': True})


# ===== 积分相关 =====

@kids_bp.route('/<int:kid_id>/points', methods=['GET'])
def get_points(kid_id):
    kid = db.session.get(Child, kid_id)
    if not kid:
        return jsonify({'error': '未找到'}), 404
    
    rewards = RewardRule.query.filter_by(is_active=1).order_by(RewardRule.sort_order).all()
    achievements = Achievement.query.filter_by(child_id=kid_id).order_by(Achievement.achieved_at.desc()).all()
    
    return jsonify({
        'points': kid.points,
        'badge': kid.badge,
        'rewards': [r.to_dict() for r in rewards],
        'achievements': [a.to_dict() for a in achievements],
    })


@kids_bp.route('/rewards', methods=['POST'])
def create_reward():
    data = request.get_json()
    reward = RewardRule(
        name=data['name'],
        points_cost=data['points_cost'],
        description=data.get('description', ''),
        icon_url=data.get('icon_url'),
        emoji=data.get('emoji', '🎁'),
        sort_order=data.get('sort_order', 0),
    )
    db.session.add(reward)
    db.session.commit()
    return jsonify(reward.to_dict()), 201


@kids_bp.route('/rewards/<int:reward_id>', methods=['DELETE'])
def delete_reward(reward_id):
    reward = db.session.get(RewardRule, reward_id)
    if not reward:
        return jsonify({'error': '未找到'}), 404
    reward.is_active = 0
    db.session.commit()
    return jsonify({'ok': True})


@kids_bp.route('/<int:kid_id>/redeem', methods=['POST'])
def redeem_reward(kid_id):
    """兑换奖励"""
    kid = db.session.get(Child, kid_id)
    if not kid:
        return jsonify({'error': '未找到'}), 404
    data = request.get_json()
    reward_id = data.get('reward_id')
    reward = db.session.get(RewardRule, reward_id)
    if not reward:
        return jsonify({'error': '奖励不存在'}), 404
    if kid.points < reward.points_cost:
        return jsonify({'error': '积分不足'}), 400
    
    kid.points -= reward.points_cost
    
    # 日志
    log = DailyLog(
        child_id=kid_id, log_date=date.today(),
        habit_type='wish', ref_id=reward.id,
        action=f'redeem_{reward.name}',
        points=-reward.points_cost
    )
    db.session.add(log)
    db.session.commit()
    return jsonify({'ok': True, 'points': kid.points})


# ===== 历史记录 =====

@kids_bp.route('/<int:kid_id>/history', methods=['GET'])
def get_history(kid_id):
    """获取历史记录"""
    days = request.args.get('days', type=int, default=7)
    since = date.today() - timedelta(days=days)
    
    logs = DailyLog.query.filter(
        DailyLog.child_id == kid_id,
        DailyLog.log_date >= since
    ).order_by(DailyLog.log_date.desc(), DailyLog.created_at.desc()).all()
    
    # 按日期分组
    from collections import defaultdict
    grouped = defaultdict(list)
    for log in logs:
        grouped[str(log.log_date)].append({
            'id': log.id,
            'type': log.habit_type,
            'ref_id': log.ref_id,
            'action': log.action,
            'points': log.points,
            'time': log.created_at.strftime('%H:%M'),
        })
    
    # 统计
    totals = {
        'total_days': len(grouped),
        'total_points': sum(l.points for l in logs),
        'good_habits_done': sum(1 for l in logs if l.habit_type == 'good'),
        'todos_done': sum(1 for l in logs if l.habit_type == 'todo'),
    }
    
    return jsonify({
        'summary': totals,
        'logs': dict(grouped),
    })


@kids_bp.route('/<int:kid_id>/report', methods=['GET'])
def get_report(kid_id):
    """月度成长报告"""
    today = date.today()
    month_start = today.replace(day=1)
    if today.month == 1:
        prev_month_start = today.replace(year=today.year - 1, month=12, day=1)
    else:
        prev_month_start = today.replace(month=today.month - 1, day=1)
    
    query_month = request.args.get('month', str(today))
    year, month = map(int, query_month.split('-'))
    start = date(year, month, 1)
    if month == 12:
        end = date(year + 1, 1, 1)
    else:
        end = date(year, month + 1, 1)
    
    logs = DailyLog.query.filter(
        DailyLog.child_id == kid_id,
        DailyLog.log_date >= start,
        DailyLog.log_date < end
    ).all()
    
    from collections import Counter
    daily_stats = Counter()
    total_points = 0
    good_count = 0
    todo_count = 0
    days_active = set()
    
    for log in logs:
        daily_stats[str(log.log_date)] += 1
        total_points += log.points
        if log.habit_type == 'good':
            good_count += 1
        elif log.habit_type == 'todo':
            todo_count += 1
        days_active.add(str(log.log_date))
    
    return jsonify({
        'month': f'{year}年{month}月',
        'total_days_active': len(days_active),
        'total_points': total_points,
        'good_habits': good_count,
        'todos': todo_count,
        'avg_daily_points': round(total_points / max(len(days_active), 1), 1),
    })
