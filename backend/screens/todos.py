"""
待办事项 - API 蓝图
"""
from flask import Blueprint, jsonify, request
from datetime import datetime, date
from models import db, Child, Todo, DailyLog
from config import Config

todos_bp = Blueprint('todos', __name__)


@todos_bp.route('', methods=['GET'])
def list_todos():
    child_id = request.args.get('child_id', type=int, default=1)
    todos = Todo.query.filter_by(child_id=child_id, is_active=1)\
        .order_by(Todo.sort_order).all()
    return jsonify([t.to_dict() for t in todos])


@todos_bp.route('', methods=['POST'])
def create_todo():
    data = request.get_json()
    todo = Todo(
        child_id=data.get('child_id', 1),
        title=data['title'],
        description=data.get('description', ''),
        icon_url=data.get('icon_url'),
        emoji=data.get('emoji', '📋'),
        deadline_label=data.get('deadline_label'),
        sort_order=data.get('sort_order', 0),
    )
    db.session.add(todo)
    db.session.commit()
    return jsonify(todo.to_dict()), 201


@todos_bp.route('/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return jsonify({'error': '未找到'}), 404
    data = request.get_json()
    for field in ('title', 'description', 'icon_url', 'emoji', 'deadline_label', 'sort_order'):
        if field in data:
            setattr(todo, field, data[field])
    db.session.commit()
    return jsonify(todo.to_dict())


@todos_bp.route('/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return jsonify({'error': '未找到'}), 404
    todo.is_active = 0
    db.session.commit()
    return jsonify({'ok': True})


@todos_bp.route('/<int:todo_id>/toggle', methods=['POST'])
def toggle_todo(todo_id):
    """切换待办完成状态"""
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return jsonify({'error': '未找到'}), 404
    
    today = date.today()
    
    if todo.status == 'completed':
        # 恢复
        todo.status = 'pending'
        todo.completed_at = None
        child = db.session.get(Child, todo.child_id)
        if child:
            child.points = max(0, child.points - Config.POINTS_TODO)
        DailyLog.query.filter_by(
            child_id=todo.child_id, log_date=today,
            habit_type='todo', ref_id=todo.id
        ).delete()
    else:
        # 完成
        todo.status = 'completed'
        todo.completed_at = datetime.now()
        child = db.session.get(Child, todo.child_id)
        if child:
            child.points += Config.POINTS_TODO
        log = DailyLog(
            child_id=todo.child_id, log_date=today,
            habit_type='todo', ref_id=todo.id,
            action='todo_done',
            points=Config.POINTS_TODO
        )
        db.session.add(log)
    
    db.session.commit()
    return jsonify(todo.to_dict())


@todos_bp.route('/<int:todo_id>/progress', methods=['POST'])
def set_todo_progress(todo_id):
    """设置待办为进行中"""
    todo = db.session.get(Todo, todo_id)
    if not todo:
        return jsonify({'error': '未找到'}), 404
    data = request.get_json()
    status = data.get('status', 'in_progress')
    if status in ('pending', 'in_progress', 'completed'):
        todo.status = status
        if status == 'completed':
            todo.completed_at = datetime.now()
    db.session.commit()
    return jsonify(todo.to_dict())


@todos_bp.route('/batch', methods=['POST'])
def batch_todos():
    """批量操作"""
    data = request.get_json()
    action = data.get('action')
    ids = data.get('ids', [])
    
    if action == 'complete':
        for tid in ids:
            todo = db.session.get(Todo, tid)
            if todo and todo.status != 'completed':
                toggle_todo(tid)
        return jsonify({'ok': True})
    elif action == 'delete':
        Todo.query.filter(Todo.id.in_(ids)).update(
            {Todo.is_active: 0}, synchronize_session=False)
        db.session.commit()
        return jsonify({'ok': True})
    
    return jsonify({'error': '未知操作'}), 400
