import json, re, os

# ── 平台配置 ──────────────────────────────────────────────────────────────────
PLATFORM_META = {
    'Torox':    {'color': '#f97316', 'bg': '#fff7ed'},
    'Ayet':     {'color': '#2dd4bf', 'bg': '#f0fdfa'},
    'Adscend':  {'color': '#a78bfa', 'bg': '#f5f3ff'},
    'PubScale': {'color': '#60a5fa', 'bg': '#eff6ff'},
}

# ── Limited Rewards 关键词 ─────────────────────────────────────────────────────
LIMITED_KEYWORDS = [
    'purchase', 'buy', 'spend', 'deposit', 'payment', 'pay ',
    'invest', 'subscription', 'subscribe', 'wager', 'bet',
    'today', 'rush', 'daily', 'repeatable', 'per day', 'every day',
    'in-app purchase', 'iap',
]
# 这些关键词命中了也不算 limited（纯进度类）
EXCLUDE_KEYWORDS = ['reach level', 'complete level', 'install', 'open the app',
                    'register', 'sign up', 'create account', 'start playing']


def is_limited_task(task_name: str, task_desc: str = '') -> bool:
    """判断一个任务是否属于 Limited Rewards（付费/限时类）"""
    text = (task_name + ' ' + task_desc).lower()
    # 先排除纯进度类
    for excl in EXCLUDE_KEYWORDS:
        if excl in text:
            return False
    # 再匹配付费/限时关键词
    for kw in LIMITED_KEYWORDS:
        if kw in text:
            return True
    return False


def extract_days_from_text(text: str) -> int:
    """从文本中提取 'in X days' 的天数，找不到返回 30"""
    match = re.search(r'in\s+(\d+)\s+days?', text, re.IGNORECASE)
    if match:
        return int(match.group(1))
    return 30


def extract_package_from_url(url: str) -> str:
    """从 App Store / Play Store URL 提取包名"""
    # Android: ?id=com.xxx
    m = re.search(r'[?&]id=([a-zA-Z0-9._]+)', url)
    if m:
        return m.group(1)
    # iOS: /id123456789
    m = re.search(r'/id(\d+)', url)
    if m:
        return 'id' + m.group(1)
    return ''


def infer_platform_from_url(url: str) -> str:
    if 'play.google.com' in url:
        return 'android'
    if 'apps.apple.com' in url or 'itunes.apple.com' in url:
        return 'ios'
    return 'unknown'


def clean_html(text: str) -> str:
    """去除 HTML 标签"""
    return re.sub(r'<[^>]+>', '', text or '').strip()


# ── Torox 解析 ────────────────────────────────────────────────────────────────
def parse_torox(filepath: str) -> list:
    data = json.load(open(filepath, encoding='utf-8'))
    offers = data.get('response', {}).get('offers', [])
    result = []
    for o in offers:
        events = o.get('events', [])
        if not events:
            continue
        deadline_days = extract_days_from_text(
            o.get('offer_desc', '') + ' ' + o.get('call_to_action', '')
        )
        tasks_main = []
        tasks_limited = []
        for i, ev in enumerate(events):
            payout = float(ev.get('payout', 0) or 0)
            name = ev.get('event_name', '')
            cta = ev.get('call_to_action', '')
            task = {
                'name': name,
                'description': cta,
                'payout_usd': round(payout, 2),
                'order': i + 1,
                'deadline_days': deadline_days,
            }
            if is_limited_task(name, cta):
                tasks_limited.append(task)
            else:
                tasks_main.append(task)

        device = o.get('device', '')
        platform = 'ios' if 'iphone' in device.lower() else 'android' if 'android' in device.lower() else 'unknown'

        result.append({
            'offer_id': 'torox_' + str(o.get('offer_id', '')),
            'source': 'Torox',
            'name': o.get('offer_name', ''),
            'description': o.get('offer_desc', '')[:200],
            'package_id': o.get('package_id', ''),
            'store_url': o.get('preview_url', ''),
            'icon_url': o.get('image_url', ''),
            'tracking_url': o.get('offer_url', ''),
            'payout_usd': float(o.get('payout', 0)),
            'countries': o.get('countries', []),
            'platform': platform,
            'rating': float(o.get('user_rating', 0) or 0),
            'completions': int(o.get('completions', 0) or 0),
            'tasks_main': tasks_main,
            'tasks_limited': tasks_limited,
        })
    return result


# ── Ayet 解析 ─────────────────────────────────────────────────────────────────
def parse_ayet(filepath: str) -> list:
    with open(filepath, encoding='utf-8') as f:
        content = f.read()
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        last = list(re.finditer(r'\},\s*\{', content))
        if last:
            data = json.loads(content[:last[-1].start() + 1] + ']}')
        else:
            return []

    offers = data.get('offers', [])
    result = []
    for o in offers:
        conversion_type = o.get('conversion_type', 'cpa')
        max_secs = o.get('max_conversion_time') or 2592000
        deadline_days = max(1, round(max_secs / 86400))

        raw_tasks = o.get('tasks', [])
        tasks_main = []
        tasks_limited = []
        for i, t in enumerate(raw_tasks):
            payout = float(t.get('payout', 0) or 0)
            name = t.get('name', '')
            task = {
                'name': name,
                'description': '',
                'payout_usd': round(payout, 2),
                'order': i + 1,
                'deadline_days': deadline_days,
            }
            if is_limited_task(name):
                tasks_limited.append(task)
            else:
                tasks_main.append(task)

        # CPA 类型（无 tasks）：整个 offer 作为单个 main task
        if not raw_tasks:
            tasks_main = [{
                'name': clean_html(o.get('conversion_instructions_short', 'Complete the offer')),
                'description': '',
                'payout_usd': round(float(o.get('payout_usd', 0)), 2),
                'order': 1,
                'deadline_days': deadline_days,
            }]

        result.append({
            'offer_id': 'ayet_' + str(o.get('id', '')),
            'source': 'Ayet',
            'name': o.get('name', ''),
            'description': clean_html(o.get('conversion_instructions_short', ''))[:200],
            'package_id': o.get('store_id', ''),
            'store_url': o.get('landing_page', ''),
            'icon_url': o.get('icon', ''),
            'tracking_url': o.get('tracking_link', ''),
            'payout_usd': float(o.get('payout_usd', 0)),
            'countries': o.get('countries', []),
            'platform': o.get('platform', 'unknown'),
            'rating': float(o.get('rating', 0) or 0),
            'completions': 0,
            'tasks_main': tasks_main,
            'tasks_limited': tasks_limited,
        })
    return result


# ── Adscend 解析 ──────────────────────────────────────────────────────────────
def parse_adscend(filepath: str) -> list:
    data = json.load(open(filepath, encoding='utf-8'))
    offers = data.get('offers', [])
    result = []
    for o in offers:
        events = o.get('events', [])
        preview_url = o.get('preview_url', '')
        platform = infer_platform_from_url(preview_url)
        package_id = extract_package_from_url(preview_url)

        tasks_main = []
        tasks_limited = []
        for i, ev in enumerate(events):
            revenue = float(ev.get('event_revenue', 0) or 0)
            name = ev.get('event_name', '').strip()
            desc = ev.get('event_description', '').strip()
            est_secs = int(ev.get('estimated_time_to_complete', 0) or 0)
            deadline_days = max(1, round(est_secs / 86400)) if est_secs > 0 else 30
            task = {
                'name': name,
                'description': desc,
                'payout_usd': round(revenue, 2),
                'order': i + 1,
                'deadline_days': deadline_days,
            }
            if is_limited_task(name, desc):
                tasks_limited.append(task)
            else:
                tasks_main.append(task)

        # 获取图标
        creatives = o.get('creatives', [])
        icon_url = creatives[0].get('url', '') if creatives else ''

        result.append({
            'offer_id': 'adscend_' + str(o.get('offer_id', '')),
            'source': 'Adscend',
            'name': o.get('adwall_name', '') or o.get('name', ''),
            'description': (o.get('adwall_description', '') or '')[:200],
            'package_id': package_id,
            'store_url': preview_url,
            'icon_url': icon_url,
            'tracking_url': o.get('click_url', ''),
            'payout_usd': float(o.get('payout', 0)),
            'countries': o.get('countries', []),
            'platform': platform,
            'rating': 0.0,
            'completions': 0,
            'tasks_main': tasks_main,
            'tasks_limited': tasks_limited,
        })
    return result


# ── PubScale 解析 ─────────────────────────────────────────────────────────────
def parse_pubscale(filepath: str) -> list:
    data = json.load(open(filepath, encoding='utf-8'))
    offers = data.get('offers', [])
    result = []
    for o in offers:
        goals = o.get('gls', [])
        deadline_days = 30  # PubScale 无截止天数字段，默认 30

        tasks_main = []
        tasks_limited = []
        for i, g in enumerate(sorted(goals, key=lambda x: x.get('ord', 999))):
            payout = float((g.get('pyt') or {}).get('amt', 0) or 0)
            name = g.get('ttl', '')
            desc = g.get('instr', '')
            task = {
                'name': name,
                'description': desc,
                'payout_usd': round(payout, 2),
                'order': g.get('ord', i + 1),
                'deadline_days': deadline_days,
            }
            if is_limited_task(name, desc):
                tasks_limited.append(task)
            else:
                tasks_main.append(task)

        geo = o.get('geo_tgt', {})
        countries = geo.get('include', [])
        icon_url = (o.get('crtvs') or {}).get('ic_url', '')
        payout = float((o.get('pyt') or {}).get('amt', 0) or 0)

        result.append({
            'offer_id': 'pubscale_' + str(o.get('id', '')),
            'source': 'PubScale',
            'name': o.get('name', ''),
            'description': (o.get('desc') or {}).get('raw', '')[:200],
            'package_id': o.get('s_id', ''),
            'store_url': o.get('lp_url', ''),
            'icon_url': icon_url,
            'tracking_url': o.get('trk_url', ''),
            'payout_usd': round(payout, 2),
            'countries': countries,
            'platform': o.get('os', 'unknown'),
            'rating': 0.0,
            'completions': 0,
            'tasks_main': tasks_main,
            'tasks_limited': tasks_limited,
        })
    return result


# ── 占位符替换 ────────────────────────────────────────────────────────────────
def apply_tracking_placeholders(offers: list, placeholders: dict) -> list:
    """根据 config.json 里的 tracking_placeholders 替换各平台 tracking_url 中的占位符"""
    ayet_id    = placeholders.get('ayet_external_identifier', '')
    torox_uid  = placeholders.get('torox_user_id', '')
    torox_tag  = placeholders.get('torox_tag', '')
    ps_uid     = placeholders.get('pubscale_user_id', '')
    ps_gaid    = placeholders.get('pubscale_gaid', '')
    ps_idfa    = placeholders.get('pubscale_idfa', '')

    for o in offers:
        url = o.get('tracking_url', '')
        if not url:
            continue
        src = o['source']
        if src == 'Ayet' and ayet_id:
            url = url.replace('{external_identifier}', ayet_id)
        elif src == 'Torox':
            if torox_uid:
                url = url.replace('[USER_ID]', torox_uid)
            if torox_tag:
                url = url.replace('[tag]', torox_tag)
        elif src == 'PubScale':
            if ps_uid:  url = url.replace('{your_user_id}', ps_uid)
            if ps_gaid: url = url.replace('{gaid_for_android}', ps_gaid)
            # 只用安卓，直接删除 idfa 参数（无论 config 是否配置）
            url = re.sub(r'[&?]idfa=\{idfa_for_ios\}', '', url)
        elif src == 'Adscend':
            # Adscend click_url 本身无占位符，需追加 sub1/sub2/sub3/sub4 参数
            adscend_sub1 = placeholders.get('adscend_sub1', '')
            adscend_sub2 = placeholders.get('adscend_sub2', '')
            adscend_sub3 = placeholders.get('adscend_sub3', '')
            adscend_sub4 = placeholders.get('adscend_sub4', '')
            params = []
            if adscend_sub1: params.append('sub1=' + adscend_sub1)
            if adscend_sub2: params.append('sub2=' + adscend_sub2)
            if adscend_sub3: params.append('sub3=' + adscend_sub3)
            if adscend_sub4: params.append('sub4=' + adscend_sub4)
            if params:
                sep = '&' if '?' in url else '?'
                url = url + sep + '&'.join(params)
        o['tracking_url'] = url
    return offers

# ── 主流程 ────────────────────────────────────────────────────────────────────
BASE = r'D:/AoneCopilot/积分墙'

all_offers = []
all_offers += parse_torox(f'{BASE}/torox_update.txt')
all_offers += parse_ayet(f'{BASE}/ayet.txt')
all_offers += parse_adscend(f'{BASE}/adscend.txt')
all_offers += parse_pubscale(f'{BASE}/long_text_5022d258-a8a7-429c-9aef-6317e2886f87.txt')
all_offers += parse_pubscale(f'{BASE}/long_text_1410e5d1-5555-4c82-abed-bd9c65b17cf9.txt')

# 过滤掉没有任何 tasks 的 offer（数据质量问题）
all_offers = [o for o in all_offers if o['tasks_main'] or o['tasks_limited']]

# 按 payout 降序排列
all_offers.sort(key=lambda x: -x['payout_usd'])

# 读取 config.json，应用 tracking_url 占位符替换
config_path = f'{BASE}/config.json'
if os.path.exists(config_path):
    try:
        config = json.load(open(config_path, encoding='utf-8'))
        placeholders = {
            k: v for k, v in (config.get('tracking_placeholders') or {}).items()
            if not k.startswith('_comment')
        }
        all_offers = apply_tracking_placeholders(all_offers, placeholders)
        filled = {k: v for k, v in placeholders.items() if v}
        if filled:
            print(f"Applied tracking placeholders: {list(filled.keys())}")
        else:
            print("No tracking placeholders configured (all empty)")
    except Exception as exc:
        print(f"Warning: failed to apply tracking placeholders: {exc}")

# 统计
source_counts = {}
for o in all_offers:
    source_counts[o['source']] = source_counts.get(o['source'], 0) + 1
print(f"Total offers: {len(all_offers)}")
for src, cnt in sorted(source_counts.items()):
    print(f"  {src}: {cnt}")

# 输出 JSON 供 HTML 使用
out_path = f'{BASE}/tasks_data.json'
json.dump(all_offers, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f"Saved to {out_path}")

# ── 生成内嵌数据的独立 HTML（双击即可打开，无需 HTTP 服务器）─────────────────
html_template = open(f'{BASE}/offer_tasks.html', encoding='utf-8').read()

# 读取 config.json，在生成时直接应用国家过滤，把过滤后的数据内嵌进 HTML
# 这样 standalone 版本无需 fetch config.json，双击即可使用
config_path = f'{BASE}/config.json'
standalone_offers = all_offers
if os.path.exists(config_path):
    try:
        config = json.load(open(config_path, encoding='utf-8'))
        allowed = [c.upper() for c in (config.get('allowed_countries') or [])]
        if allowed:
            standalone_offers = [
                o for o in all_offers
                if any(c.upper() in allowed for c in (o.get('countries') or []))
            ]
            print(f"Standalone: filtered to {len(standalone_offers)} offers by countries {allowed}")
        else:
            print("Standalone: no country filter (allowed_countries is empty)")
    except Exception as exc:
        print(f"Warning: failed to read config.json: {exc}")
else:
    print("Warning: config.json not found, no country filter applied")

# 替换数据加载块：standalone 版本直接使用内嵌数据，不 fetch 外部文件
inline_block = (
    '// __LOAD_DATA_BLOCK_START__\n'
    'allOffers = window.__OFFERS_DATA__ || [];\n'
    "document.getElementById('totalBadge').textContent = allOffers.length.toLocaleString() + ' offers';\n"
    'applyFilters();\n'
    '// __LOAD_DATA_BLOCK_END__'
)

import re as _re
html_out = _re.sub(
    r'// __LOAD_DATA_BLOCK_START__.*?// __LOAD_DATA_BLOCK_END__',
    inline_block,
    html_template,
    flags=_re.DOTALL
)

# 在 </head> 前插入内嵌数据（使用过滤后的 standalone_offers）
data_json = json.dumps(standalone_offers, ensure_ascii=False, separators=(',', ':'))
inline_script = '<script>\nwindow.__OFFERS_DATA__ = ' + data_json + ';\n</script>'
html_out = html_out.replace('</head>', inline_script + '\n</head>')

out_html = f'{BASE}/offer_tasks_standalone.html'
open(out_html, 'w', encoding='utf-8').write(html_out)
print(f"Standalone HTML saved to {out_html} ({len(standalone_offers)} offers embedded)")
