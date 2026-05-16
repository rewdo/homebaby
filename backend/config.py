"""
宝贝家庭 - 配置文件
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'homebaby-dev-key-2026')
    
    # MySQL
    DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'homebaby')
    
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        "?charset=utf8mb4"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 每日重置时间（凌晨1点）
    DAILY_RESET_HOUR = 1
    DAILY_RESET_MINUTE = 0
    
    # 每周重置（周一凌晨1点）
    WEEKLY_RESET_DAY = 1  # Monday
    WEEKLY_RESET_HOUR = 1
    
    # 坏习惯自动改正天数
    BAD_HABIT_CONQUER_DAYS = 7
    
    # 积分规则
    POINTS_GOOD_HABIT = 1
    POINTS_TODO = 1
    POINTS_BAD_HABIT_CONQUER = 5
    
    # 简笔画生成
    AI_ILLUSTRATION_API = os.getenv('AI_ILLUSTRATION_API', '')
    AI_API_KEY = os.getenv('AI_API_KEY', '')
    
    # 励志语列表
    MOTTOES = [
        "今天也要加油鸭！🦆",
        "每一个好习惯，都是在为未来的自己投票 🌟",
        "坚持就是胜利，未未最棒！💪",
        "今天比昨天进步一点点就好 🌱",
        "微笑面对每一天 😊",
        "自己的事情自己做 🎒",
        "做一个温暖的小太阳 ☀️",
        "所有的努力都算数 🌈",
        "未未，你就是最闪亮的小星星 ⭐",
        "今天有什么开心的事？😄",
        "好习惯像存钱罐，一天天装满 🏆",
        "慢慢来，比较快 🐢",
        "认真吃饭、好好睡觉、快乐长大 🎈",
        "犯错没关系，改正就是好孩子 ❤️",
    ]
