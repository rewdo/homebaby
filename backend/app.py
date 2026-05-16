"""
宝贝家庭亲子展示平台 - Flask 主应用
homebaby.yiouxiaozhan.top
"""
import os
import random
import json
from datetime import datetime, date, timedelta
from apscheduler.schedulers.background import BackgroundScheduler

from flask import (
    Flask, jsonify, request, render_template_string,
    render_template, session, redirect, url_for, send_from_directory
)
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from models import db, Child, GoodHabit, BadHabit, Todo, Wish, WishRequirement
from models import DailyLog, RewardRule, Achievement, Illustration

# ===== 工厂函数 =====
def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.secret_key = Config.SECRET_KEY
    CORS(app, supports_credentials=True)

    # 初始化数据库
    db.init_app(app)

    # ===== 注册蓝图 =====
    from screens.habits import habits_bp
    from screens.todos import todos_bp
    from screens.wishes import wishes_bp
    from screens.kids import kids_bp
    from screens.ai_art import ai_art_bp
    
    app.register_blueprint(habits_bp, url_prefix='/api/habits')
    app.register_blueprint(todos_bp, url_prefix='/api/todos')
    app.register_blueprint(wishes_bp, url_prefix='/api/wishes')
    app.register_blueprint(kids_bp, url_prefix='/api/kids')
    app.register_blueprint(ai_art_bp, url_prefix='/api/illustrations')

    # ===== 页面路由 =====
    @app.route('/')
    def index():
        return redirect(url_for('tv_display'))

    @app.route('/tv')
    def tv_display():
        """电视大屏展示页"""
        return render_template('tv/main.html')

    @app.route('/admin')
    @app.route('/admin/<path:path>')
    def admin_panel(path='dashboard'):
        """手机管理端"""
        return render_template('admin/dashboard.html')
    
    # ===== TV端数据API =====
    @app.route('/api/tv/data')
    def tv_data():
        """TV端聚合数据接口"""
        child_id = request.args.get('child_id', type=int, default=1)
        child = db.session.get(Child, child_id)
        if not child:
            return jsonify({'error': '儿童不存在'}), 404

        # 获取当日励志语
        today = date.today()
        random.seed(str(today) + str(child_id))
        motto = random.choice(Config.MOTTOES)

        good_habits = [h.to_dict() for h in 
                       GoodHabit.query.filter_by(child_id=child_id, is_active=1)
                       .order_by(GoodHabit.sort_order).all()]
        
        bad_habits = [h.to_dict() for h in 
                      BadHabit.query.filter_by(child_id=child_id, is_active=1, is_conquered=0)
                      .order_by(BadHabit.sort_order).all()]
        
        todos_list = [t.to_dict() for t in 
                      Todo.query.filter_by(child_id=child_id, is_active=1)
                      .order_by(Todo.sort_order).all()]
        
        wishes_list = [w.to_dict() for w in 
                       Wish.query.filter_by(child_id=child_id, is_active=1)
                       .order_by(Wish.sort_order).all()]

        all_done = all(h['completed_today'] for h in good_habits) if good_habits else False
        all_todos_done = all(t['status'] == 'completed' for t in todos_list) if todos_list else False
        
        # 检查是否有愿望刚满足条件
        ready_wishes = [w for w in wishes_list if w['status'] == 'ready']

        return jsonify({
            'child': child.to_dict(),
            'motto': motto,
            'now': {
                'datetime': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'date': today.isoformat(),
                'weekday': today.weekday(),
                'weekday_cn': ['周一','周二','周三','周四','周五','周六','周日'][today.weekday()],
            },
            'good_habits': good_habits,
            'bad_habits': bad_habits,
            'todos': todos_list,
            'wishes': wishes_list,
            'celebrations': {
                'all_habits_done': all_done,
                'all_todos_done': all_todos_done,
                'ready_wishes': len(ready_wishes) > 0,
            }
        })

    # ===== 健康检查 =====
    @app.route('/api/health')
    def health():
        return jsonify({'status': 'ok', 'time': datetime.now().isoformat()})

    # ===== 定时任务 =====
    scheduler = BackgroundScheduler()
    
    def daily_reset():
        """每日重置：清零好习惯completed_today、坏习惯occurred_today、过期愿望"""
        with app.app_context():
            today = date.today()
            # 重置好习惯
            GoodHabit.query.update({GoodHabit.completed_today: 0}, synchronize_session=False)
            # 重置待办（恢复未开始）
            Todo.query.filter(Todo.status != 'completed').update(
                {Todo.status: 'pending'}, synchronize_session=False)
            # 更新坏习惯连续天数
            bad_habits = BadHabit.query.filter_by(is_conquered=0).all()
            for bh in bad_habits:
                if not bh.occurred_today:
                    bh.clean_days += 1
                    if bh.clean_days >= Config.BAD_HABIT_CONQUER_DAYS:
                        bh.is_conquered = 1
                        bh.conquered_at = datetime.now()
                        # 加积分
                        child = db.session.get(Child, bh.child_id)
                        if child:
                            child.points += Config.POINTS_BAD_HABIT_CONQUER
                        # 日志
                        log = DailyLog(
                            child_id=bh.child_id, log_date=today,
                            habit_type='bad', ref_id=bh.id,
                            action='bad_habit_conquered',
                            points=Config.POINTS_BAD_HABIT_CONQUER
                        )
                        db.session.add(log)
                else:
                    bh.clean_days = 0
                bh.occurred_today = 0
            # 过期愿望
            Wish.query.filter(
                Wish.valid_until.isnot(None),
                Wish.valid_until < today,
                Wish.status == 'pending'
            ).update({Wish.status: 'expired'}, synchronize_session=False)
            db.session.commit()
            print(f"[Scheduler] Daily reset done at {datetime.now()}")

    scheduler.add_job(
        daily_reset, 'cron',
        hour=Config.DAILY_RESET_HOUR,
        minute=Config.DAILY_RESET_MINUTE,
        id='daily_reset',
        replace_existing=True
    )
    
    try:
        scheduler.start()
    except Exception as e:
        print(f"Scheduler start skipped (already running): {e}")

    return app


# ===== 入口 =====
app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
