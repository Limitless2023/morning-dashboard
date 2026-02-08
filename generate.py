#!/usr/bin/env python3
"""
早安仪表盘数据生成器
每天早上运行，抓取最新数据，生成 data.json
"""

import json
import subprocess
import urllib.request
import urllib.parse
from datetime import datetime
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), 'data.json')

def get_weather(city="Shanghai"):
    """获取天气数据 (wttr.in)"""
    try:
        url = f"https://wttr.in/{city}?format=j1"
        req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.64.1'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())
            current = data['current_condition'][0]
            return {
                'temp': current['temp_C'],
                'desc': current['weatherDesc'][0]['value'],
                'humidity': current['humidity'],
                'city': city
            }
    except Exception as e:
        print(f"Weather error: {e}")
        return {'temp': '--', 'desc': '无法获取', 'city': city}

def get_rss_digest():
    """运行RSS脚本获取今日摘要"""
    try:
        script_path = os.path.expanduser("~/.openclaw/workspace/scripts/rss_digest.py")
        if os.path.exists(script_path):
            result = subprocess.run(
                ['python3', script_path],
                capture_output=True,
                text=True,
                timeout=120,
                cwd=os.path.expanduser("~/.openclaw/workspace")
            )
            # 解析输出，提取文章列表
            lines = result.stdout.strip().split('\n')
            articles = []
            current_article = {}
            for line in lines:
                if line.startswith('**') and line.endswith('**'):
                    # 新来源
                    source = line.strip('*').strip()
                    if '.' in source:
                        source = source.split('.')[0]
                    current_article = {'source': source}
                elif line.startswith('[') and '](' in line:
                    # 标题和链接
                    title_end = line.find('](')
                    title = line[1:title_end]
                    url_end = line.find(')', title_end)
                    url = line[title_end+2:url_end]
                    current_article['title'] = title
                    current_article['url'] = url
                    if current_article.get('source'):
                        articles.append(current_article.copy())
            return articles[:5]  # 只取前5条
    except Exception as e:
        print(f"RSS error: {e}")
    
    # 默认返回
    return [
        {'source': 'Simon', 'title': 'Claude Fast Mode: 2.5x速度', 'url': '#'},
        {'source': 'Tech', 'title': '今日无新文章', 'url': '#'}
    ]

def get_polymarket():
    """获取Polymarket热门预测"""
    # 由于Polymarket需要复杂抓取，这里用缓存数据
    # 实际可以通过web_search获取
    return [
        {'name': 'BTC 2月跌破 $60k', 'value': '61%', 'direction': 'down'},
        {'name': 'PLTR 跌到 $126', 'value': '60%', 'direction': 'down'},
        {'name': '2026 美国衰退', 'value': '27%', 'direction': 'up'},
    ]

def get_quote():
    """每日一言"""
    quotes = [
        {"text": "知道什么时候该走，也是一种能力。", "author": "Singularity"},
        {"text": "AI落地的本质不是技术问题，是翻译问题。", "author": "AI落地避坑指南"},
        {"text": "先喂上下文，再期待智能。", "author": "姚顺雨"},
        {"text": "越害怕什么就应该越去做什么。", "author": "Limitless"},
        {"text": "从'讲的人'变成'做的人'。", "author": "今日思考"},
        {"text": "95%的AI试点没有ROI，成为那5%。", "author": "AI落地避坑指南"},
        {"text": "没有翻译者，AI项目必翻车。", "author": "实战经验"},
    ]
    # 根据日期选择
    day_of_year = datetime.now().timetuple().tm_yday
    quote = quotes[day_of_year % len(quotes)]
    return quote

def get_todos():
    """待办事项（从文件读取或默认）"""
    todo_file = os.path.expanduser("~/.openclaw/workspace/TODO.md")
    todos = []
    if os.path.exists(todo_file):
        with open(todo_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line.startswith('- [ ]'):
                    todos.append({'text': line[6:].strip(), 'done': False})
                elif line.startswith('- [x]'):
                    todos.append({'text': line[6:].strip(), 'done': True})
    
    if not todos:
        todos = [
            {'text': '查看早安仪表盘', 'done': False},
            {'text': '规划今日任务', 'done': False},
            {'text': '享受周末', 'done': False},
        ]
    return todos[:5]

def get_calendar():
    """日程（简化版，实际可接日历API）"""
    # TODO: 接入真实日历
    weekday = datetime.now().strftime('%A')
    if weekday in ['Saturday', 'Sunday']:
        return [{'time': '全天', 'title': '🎉 周末休息日'}]
    return [{'time': '09:00', 'title': '开始新的一天'}]

def generate_data():
    """生成完整数据"""
    now = datetime.now()
    
    data = {
        'generated_at': now.isoformat(),
        'date': now.strftime('%Y年%m月%d日'),
        'weekday': ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][now.weekday()],
        'weather': get_weather('Shanghai'),
        'quote': get_quote(),
        'news': get_rss_digest(),
        'market': get_polymarket(),
        'todos': get_todos(),
        'calendar': get_calendar(),
    }
    
    return data

def main():
    print("🌅 正在生成早安仪表盘数据...")
    
    data = generate_data()
    
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 数据已保存到 {DATA_FILE}")
    print(f"   天气: {data['weather']['temp']}° {data['weather']['desc']}")
    print(f"   新闻: {len(data['news'])} 条")
    print(f"   待办: {len(data['todos'])} 条")
    
    return data

if __name__ == '__main__':
    main()
