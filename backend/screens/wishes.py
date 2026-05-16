"""
愿望清单 - API 蓝图
"""
from flask import Blueprint, jsonify, request
from datetime import datetime, date
from models import db, Child, Wish, WishRequirement, DailyLog
from config import Config

wishes_bp = Blueprint('wishes', __name__)


@wishes_bp.route('', methods=['GET'])
def list_wishes():
    child_id = request.args.get('child_id', type=int, default=1)
    wishes = Wish.query.filter_by(child_id=child_id, is_active=1)\
        .order_by(Wish.sort_order).all()
    return jsonify([w.to_dict() for w in wishes])


@wishes_bp.route('', methods=['POST'])
def create_wish():
    data = request.get_json()
    wish = Wish(
        child_id=data.get('child_id', 1),
        title=data['title'],
        description=data.get('description', ''),
        icon_url=data.get('icon_url'),
        emoji=data.get('emoji', '🎁'),
        sort_order=data.get('sort_order', 0),
        requirement_desc=data.get('requirement_desc', ''),
        requirement_total=data.get('requirement_total', 0),
        valid_until=(
            datetime.strptime(data['valid_until'], '%Y-%m-%d').date()
            if data.get('valid_until') else None
        ),
    )
    db.session.add(wish)
    db.session.flush()  # 获取 id
    
    # 创建前置要求
    requirements = data.get('requirements', [])
    for r in requirements:
        wr = WishRequirement(
            wish_id=wish.id,
            type=r.get('type', 'custom'),
            ref_id=r.get('ref_id'),
            target_count=r.get('target_count', 1),
            description=r.get('description', ''),
        )
        db.session.add(wr)
    
    wish.requirement_total = len(requirements)
    db.session.commit()
    return jsonify(wish.to_dict()), 201


@wishes_bp.route('/<int:wish_id>', methods=['PUT'])
def update_wish(wish_id):
    wish = db.session.get(Wish, wish_id)
    if not wish:
        return jsonify({'error': '未找到'}), 404
    data = request.get_json()
    for field in ('title', 'description', 'icon_url', 'emoji', 'sort_order',
                  'requirement_desc', 'requirement_total'):
        if field in data:
            setattr(wish, field, data[field])
    if 'valid_until' in data and data['valid_until']:
        wish.valid_until = datetime.strptime(data['valid_until'], '%Y-%m-%d').date()
    if 'requirements' in data:
        # 更新前置要求
        WishRequirement.query.filter_by(wish_id=wish.id).delete()
        db.session.flush()
        for r in data['requirements']:
            wr = WishRequirement(
                wish_id=wish.id,
                type=r.get('type', 'custom'),
                ref_id=r.get('ref_id'),
                target_count=r.get('target_count', 1),
                description=r.get('description', ''),
            )
            db.session.add(wr)
        wish.requirement_total = len(data['requirements'])
    db.session.commit()
    return jsonify(wish.to_dict())


@wishes_bp.route('/<int:wish_id>', methods=['DELETE'])
def delete_wish(wish_id):
    wish = db.session.get(Wish, wish_id)
    if not wish:
        return jsonify({'error': '未找到'}), 404
    wish.is_active = 0
    db.session.commit()
    return jsonify({'ok': True})


@wishes_bp.route('/<int:wish_id>/status', methods=['POST'])
def set_wish_status(wish_id):
    """设置愿望状态"""
    wish = db.session.get(Wish, wish_id)
    if not wish:
        return jsonify({'error': '未找到'}), 404
    data = request.get_json()
    new_status = data.get('status', 'pending')
    
    if new_status == 'fulfilled':
        wish.status = 'fulfilled'
        wish.fulfilled_at = datetime.now()
    elif new_status == 'ready':
        wish.status = 'ready'
    elif new_status == 'pending':
        wish.status = 'pending'
    elif new_status == 'expired':
        wish.status = 'expired'
    
    db.session.commit()
    return jsonify(wish.to_dict())


@wishes_bp.route('/<int:wish_id>/progress', methods=['POST'])
def update_wish_progress(wish_id):
    """更新愿望前置要求进度"""
    wish = db.session.get(Wish, wish_id)
    if not wish:
        return jsonify({'error': '未找到'}), 404
    
    data = request.get_json()
    req_id = data.get('requirement_id')
    req = db.session.get(WishRequirement, req_id)
    if not req or req.wish_id != wish.id:
        return jsonify({'error': '前置要求不存在'}), 404
    
    req.current_count = data.get('current_count', req.current_count + 1)
    if req.current_count >= req.target_count:
        req.is_done = 1

    # 重新计算已完成数量
    done_count = WishRequirement.query.filter_by(wish_id=wish.id, is_done=1).count()
    wish.requirement_done = done_count
    
    # 检查是否所有要求都满足了
    total = WishRequirement.query.filter_by(wish_id=wish.id).count()
    if done_count >= total and total > 0:
        wish.status = 'ready'
    
    db.session.commit()
    return jsonify(wish.to_dict())
