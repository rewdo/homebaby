"""
AI 简笔画生成 - API 蓝图
输入内容 → 自动构建 prompt → 调用 AI 文生图 API → 返回图片URL及备选
当前实现：使用 Pollinations.ai（免费，无需API Key）https://image.pollinations.ai/prompt/
"""
import requests
import json
import time
from flask import Blueprint, jsonify, request
from models import db, Illustration

ai_art_bp = Blueprint('ai_art', __name__)


def build_prompt(content, style='simple doodle'):
    """根据输入内容自动构建 AI 简笔画提示词"""
    base_prompt = (
        f"A simple, cute, child-friendly {style} illustration of {content}. "
        "Clean white background, thick black outlines, flat colors, "
        "no shading, no details, minimalist cartoon style, "
        "suitable for children aged 3-12, kawaii style, "
        "one single subject centered, very simple lines"
    )
    return base_prompt


@ai_art_bp.route('/generate', methods=['POST'])
def generate_illustration():
    """生成简笔画"""
    data = request.get_json()
    content = data.get('content', '')
    count = min(data.get('count', 4), 8)  # 最多8张
    keyword = data.get('keyword', content)
    style = data.get('style', 'simple doodle')

    if not content:
        return jsonify({'error': '请输入内容描述'}), 400

    prompt = build_prompt(content, style)
    
    # 使用 Pollinations.ai（免费API）
    results = []
    for i in range(count):
        # 添加随机种子确保不同
        seed = int(time.time() * 1000) + i
        image_url = (
            f"https://image.pollinations.ai/prompt/"
            f"{requests.utils.quote(f'{prompt}. seed:{seed}')}"
            f"?width=256&height=256&seed={seed}&nofeed=true"
        )
        results.append({
            'id': i + 1,
            'url': image_url,
            'prompt': prompt,
            'seed': seed,
            'style': style,
        })
        time.sleep(0.5)  # 避免请求过快

    # 保存第一条到素材库
    if results:
        ill = Illustration(
            keyword=keyword,
            prompt=prompt,
            image_url=results[0]['url'],
            source='ai',
        )
        db.session.add(ill)
        db.session.commit()

    return jsonify({
        'keyword': keyword,
        'prompt': prompt,
        'results': results,
    })


@ai_art_bp.route('/prompt', methods=['POST'])
def preview_prompt():
    """仅生成提示词，不调用API（供用户预览和手动使用）"""
    data = request.get_json()
    content = data.get('content', '')
    style = data.get('style', 'simple doodle')
    
    if not content:
        return jsonify({'error': '请输入内容描述'}), 400
    
    prompt = build_prompt(content, style)
    
    # 额外生成多个风格的提示词
    prompts = {
        'simple_doodle': build_prompt(content, 'simple doodle'),
        'cute_cartoon': build_prompt(content, 'cute cartoon'),
        'line_art': build_prompt(content, 'simple line art'),
        'flat_icon': build_prompt(content, 'flat icon style'),
    }
    
    return jsonify({
        'content': content,
        'prompts': prompts,
    })


@ai_art_bp.route('/search', methods=['GET'])
def search_illustrations():
    """搜索已生成的简笔画素材库"""
    keyword = request.args.get('keyword', '')
    if not keyword:
        illustrations = Illustration.query.order_by(Illustration.created_at.desc()).limit(50).all()
    else:
        illustrations = Illustration.query.filter(
            Illustration.keyword.like(f'%{keyword}%')
        ).order_by(Illustration.created_at.desc()).all()
    
    return jsonify([{
        'id': i.id,
        'keyword': i.keyword,
        'image_url': i.image_url,
        'source': i.source,
        'created_at': i.created_at.isoformat() if i.created_at else None,
    } for i in illustrations])


# 预置简笔画推荐关键词
STOCK_KEYWORDS = [
    '刷牙', '洗脸', '洗手', '吃饭', '喝水', '叠被子',
    '穿衣服', '穿鞋子', '收拾玩具', '看书', '画画',
    '写作业', '自己走路', '说谢谢', '早睡', '早起',
    '骑自行车', '跳绳', '打喷嚏捂住嘴', '排队',
    '发脾气', '抢玩具', '挑食', '不睡懒觉', '不哭闹',
    '买新玩具', '去游乐园', '吃冰淇淋', '去海边',
    '看电影', '养小宠物', '去动物园',
]


@ai_art_bp.route('/keywords', methods=['GET'])
def list_keywords():
    """返回推荐关键词列表"""
    return jsonify(STOCK_KEYWORDS)
