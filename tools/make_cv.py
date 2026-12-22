#!/usr/bin/env python3
"""產生學術履歷 HTML（英文版與中文版），之後由 tools/cv_to_pdf.js 轉成 PDF。

用法（在 repo 根目錄）：
    python3 tools/make_cv.py      # 產生 tools/cv.html（英文）與 tools/cv_zh.html（中文）
    node tools/cv_to_pdf.js       # 產生 assets/cv/Chieh-Ying_Ke_CV.pdf 與 Chieh-Ying_Ke_CV_zh.pdf

資料來源：_data/publications.yml、conferences.yml、campaigns.yml、places.yml、countries.yml；
個人資訊、學歷、研究興趣與技能寫在本檔下方的 TEXT（中英各一份）。
所有數字（論文數、研討會數、國家數、觀測次數）都由資料自動計算。
照片：tools/cv_photo.jpg（SHOW_PHOTO = False 可隱藏，例如投遞不收照片的歐美職缺）。
"""
import html
import os
import re
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOW_PHOTO = False  # 需要照片版本時改為 True


def load(name):
    with open(os.path.join(ROOT, '_data', name), encoding='utf-8') as f:
        return yaml.safe_load(f)


def clean(s):
    """保留 <b>/<em>，其餘移除。"""
    return re.sub(r'<(?!/?(b|em)>)[^>]+>', '', str(s))


pubs = load('publications.yml')
try:  # 引用次數（tools/fetch_citations.py 由 OpenAlex 抓取，每週更新）
    CIT = load('citations.yml') or {}
except FileNotFoundError:
    CIT = {}


def cites(p):
    """某篇著作的被引用次數（沒有資料或 0 次時回傳 0）。"""
    return int(((CIT.get('works') or {}).get(str(p.get('doi') or ''), {}) or {}).get('count', 0))


def cite_summary(lang):
    """「被引用 60 次 · h-index 4（OpenAlex，2026-12-22）」一行；沒有資料時回傳空字串。"""
    if not CIT.get('total'):
        return ''
    if lang == 'zh':
        return f'總被引用 {CIT["total"]} 次 · h-index {CIT["h_index"]}（OpenAlex，{CIT["updated"]}）'
    return f'Total citations {CIT["total"]} · h-index {CIT["h_index"]} (OpenAlex, {CIT["updated"]})'
confs = load('conferences.yml')
camps = load('campaigns.yml')
places = load('places.yml')
countries = load('countries.yml')

# ---------- 由資料計算的數字 ----------
journals = [p for p in pubs if p['type'] == 'journal']
under_review = [p for p in journals if 'under review' in (p.get('venue_en') or '')]
published = [p for p in journals if p not in under_review]
first_author = [p for p in published if str(p['authors']).startswith('<b>')]
conf_items = [(y['year'], it) for y in confs for it in y['items']]
intl = [c for c in conf_items if c[1].get('intl')]
domestic = [c for c in conf_items if not c[1].get('intl')]
abroad = sorted({places[it['place']]['country'] for _, it in conf_items
                 if it.get('place') and places.get(it['place'], {}).get('country') not in (None, 'TW')})
ams_radar = [c for c in conf_items if re.search(r'\d+(st|nd|rd|th) (AMS |International )?Conference on Radar Meteorology', c[1].get('text_en') or c[1]['text'])]
camp_years = sorted({int(c['when'][:4]) for c in camps})

STATS = {
    'journal': len(journals), 'published': len(published), 'review': len(under_review),
    'first': len(first_author), 'conf': len(conf_items), 'intl': len(intl), 'dom': len(domestic),
    'countries': len(abroad), 'ams': len(ams_radar), 'camps': sum(1 for c in camps if not c.get('nocount')),
    'camp_from': camp_years[0], 'camp_to': camp_years[-1],
}

# ---------- 野外觀測：依計畫分組 ----------
GROUPS = [
    ('TAHOPE', 'TAHOPE', 'TAHOPE — Taiwan-Area Heavy Rain Observation and Prediction Experiment', 'TAHOPE 臺灣區域豪雨觀測與預報實驗'),
    ('YESRain', 'YESRain', 'YESRain — Yilan Experiment of Severe Rainfall', 'YESRain 宜蘭豪雨觀測實驗'),
    ('TASSE', 'TASSE', 'TASSE — Taipei Summer Storm Experiment', 'TASSE 雙北都會區夏季對流暴雨觀測實驗'),
    ('ICE-POP', 'ICE-POP', 'ICE-POP — PyeongChang 2018 Winter Olympics RDP (Korea)', 'ICE-POP 2018 平昌冬奧觀測實驗（韓國）'),
    ('FAOSE', 'FAOSE', 'FAOSE 2025 — Chiayi Full-Atmosphere Observation and Simulation Experiment', 'FAOSE 2025 嘉義全大氣觀測與模擬實驗'),
    ('CITEWARM', 'CITEWARM', 'CITEWARM 2026 — Convection Initiation Thermodynamics Experiment', 'CITEWARM 2026 嘉南平原對流肇始熱動力實驗'),
    ('monsoon', 'Southwest Monsoon', 'Southwest Monsoon Joint Observation Experiments', '西南氣流聯合觀測實驗'),
    ('typhoon', 'Typhoon', 'Typhoon observations (Chan-hom, Soudelor)', '颱風觀測（昌鴻、蘇迪勒）'),
    ('support', 'Support', 'Operational radar station support (Wufenshan, Hualien; CWB)', '氣象局雷達站支援觀測（五分山、花蓮）'),
    ('marine', None, 'Marine & coastal experiments (drifting buoys; Ørsted offshore wind)', '海洋與海岸觀測（漂流浮標、Ørsted 離岸風場）'),
]


def group_campaigns():
    out = []
    used = set()
    for key, needle, en_name, zh_name in GROUPS:
        items = []
        for i, c in enumerate(camps):
            if i in used:
                continue
            t = c.get('title_en', '')
            if (needle and needle in t) or (key == 'marine' and c['type'] == 'marine') or (key == 'typhoon' and c['type'] == 'typhoon'):
                items.append(c)
                used.add(i)
        if items:
            ys = sorted({int(c['when'][:4]) for c in items})
            yr = str(ys[0]) if len(ys) == 1 else (f'{ys[0]}–{ys[-1]}' if ys == list(range(ys[0], ys[-1] + 1)) else str(ys[0]) + ''.join('/' + str(y)[2:] for y in ys[1:]))
            from collections import Counter
            ty = Counter(c['type'] for c in items).most_common(1)[0][0]  # 該組主要觀測類型
            out.append((yr, en_name, zh_name, len(items), ys[-1], ty))
    rest = [c for i, c in enumerate(camps) if i not in used]
    out.sort(key=lambda g: -g[4])  # 依最近年份遞減
    return [g[:4] + (g[5],) for g in out], rest


GROUPED, OTHER = group_campaigns()
FIELD_AFTER_PROJECTS = {'zh': True, 'en': True}  # CV 中「野外觀測經驗」是否排在「研究計畫參與」之後


def camp_map_svg(lang):
    """野外觀測地圖（台灣＋韓國小圖），沿用網站首頁的底圖與圖示，於 Python 中畫上觀測點。"""
    svg = open(os.path.join(ROOT, '_includes', 'home-camp-map.svg.html'), encoding='utf-8').read()
    types = load('campaign_types.yml')
    col = lambda t: '#0b2545' if 'var(' in str(types[t]['color']) else types[t]['color']
    def proj(attrs, lat, lng):
        d = dict(re.findall(r'data-(lng0|lat0|k|c)="([\d.]+)"', attrs))
        k, c = float(d['k']), float(d['c'])
        return (lng - float(d['lng0'])) * k * c, (float(d['lat0']) - lat) * k
    tw_attrs = re.search(r'<svg class="rmap tw[^>]*>', svg).group(0)
    kr_attrs = re.search(r'<svg class="rmap kr[^>]*>', svg).group(0)
    kr_vb = float(re.search(r'viewBox="0 0 ([\d.]+)', kr_attrs).group(1)); kr_w = float(re.search(r'width="([\d.]+)"', kr_attrs).group(1))
    groups = {}
    for cp in camps:
        m = 'kr' if cp.get('country') == 'kr' else 'tw'
        key = next((g for g in groups if g[0] == m and abs(g[1] - cp['lat']) < 0.08 and abs(g[2] - cp['lng']) < 0.08), (m, cp['lat'], cp['lng']))
        groups.setdefault(key, {}).setdefault(cp['type'], []).append(cp)
    pins = {'tw': [], 'kr': []}
    for (m, lat, lng), by in groups.items():
        R = 8.0 * (kr_vb / kr_w if m == 'kr' else 1)
        x, y = proj(kr_attrs if m == 'kr' else tw_attrs, lat, lng)
        for j, (t, lst) in enumerate(by.items()):
            cy = y + j * R * 2.1
            g = (f'<g transform="translate({x:.1f},{cy:.1f})" style="color:{col(t)}"><circle r="{R:.2f}" fill="#fff" stroke="currentColor" stroke-width="{R*0.2:.2f}"/>'
                 f'<svg x="{-R*.62:.2f}" y="{-R*.62:.2f}" width="{R*1.24:.2f}" height="{R*1.24:.2f}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" overflow="visible">{types[t]["icon"]}</svg>')
            if len(lst) > 1:
                g += (f'<circle cx="{R*.75:.2f}" cy="{-R*.75:.2f}" r="{R*.45:.2f}" fill="currentColor"/>'
                      f'<text x="{R*.75:.2f}" y="{-R*.75:.2f}" font-size="{R*.6:.2f}" fill="#fff" text-anchor="middle" dominant-baseline="central" font-weight="700">{len(lst)}</text>')
            pins[m].append(g + '</g>')
    parts = svg.split('<g class="pins">')
    # 第一個 pins 屬於韓國小圖（內層 svg），第二個屬於台灣主圖
    kr_first = parts[0].rfind('<svg class="rmap kr') > parts[0].rfind('<svg class="rmap tw')
    order = ['kr', 'tw'] if kr_first else ['tw', 'kr']
    out = parts[0] + '<g class="pins">' + ''.join(pins[order[0]]) + parts[1] + '<g class="pins">' + ''.join(pins[order[1]]) + parts[2]
    out = re.sub(r"\{% if page.lang == 'en' %\}(.*?)\{% else %\}(.*?)\{% endif %\}", lambda m: m.group(1) if lang == 'en' else m.group(2), out)
    return out.replace('class="rmap tw home-cmap"', 'class="cmap"')

_cfg = yaml.safe_load(open(os.path.join(ROOT, '_config.yml'), encoding='utf-8'))
SITE_WEB = (str(_cfg.get('url', '')) + str(_cfg.get('baseurl') or '')).replace('https://', '').replace('http://', '').rstrip('/')
CONTACT = {
    'email': 'cyke812@g.ncu.edu.tw',
    'gmail': 'cyke812@gmail.com',
    'tel_zh': '03-4227151 #65505',
    'tel_en': '+886-3-4227151 #65505',
    'web': SITE_WEB,
    'orcid': '0000-0001-8232-6407',
    'wos': 'AAA-3895-2021',
    'scholar': 'scholar.google.com/citations?user=pxloPuUAAAAJ',
    'linkedin': 'linkedin.com/in/chieh-ying-ke',
}

S = STATS
N_INV = sum(2 if t.get('group') == 'sweden' else 1 for t in load('invited.yml'))  # 瑞典兩校各一場
N_MWR = sum(1 for p in pubs if p['type'] == 'journal' and 'Monthly Weather Review' in p['venue'] and 'review' not in str(p.get('venue_en', '')))
N_INTL_CAMP = sum(1 for c in camps if c.get('intl') and not c.get('nocount'))
N_PROJ = len(load('projects.yml'))
TEXT = {
    'en': {
        'html_lang': 'en',
        'name': 'Chieh-Ying Ke', 'name_sub': '柯緁盈',
        'title': 'Postdoctoral Research Fellow · Radar Meteorology',
        'unit': 'Radar Meteorology Laboratory, Department of Atmospheric Sciences, National Central University (NCU), Taoyuan, Taiwan',
        'labels': {'email': 'Email', 'tel': 'Phone', 'web': 'Web', 'orcid': 'ORCID', 'wos': 'ResearcherID', 'scholar': 'Scholar', 'linkedin': 'LinkedIn'},
        'metrics': [
            (S['published'], 'Journal papers', f"{S['first']} first-author · {N_MWR} in MWR"),
            (S['conf'], 'Conference talks', f"{S['intl']} intl. · {S['countries'] + 1} countries"),
            (N_INV, 'Invited talks', 'Sweden · U.S. · Taiwan'),
            (N_PROJ, 'Research projects', 'NSTC · CWB · NCSIST'),
            (S['camps'], 'Field deployments', f"incl. {N_INTL_CAMP} international"),
        ],
        'summary': (
            'Radar meteorologist connecting the full chain from field observation to forecasting: collecting radar data in the field, '
            'retrieving the three-dimensional wind and thermodynamic structure of storms, and assimilating them into numerical models '
            'to improve heavy-rainfall prediction. '
            f"Since 2012 I have joined {S['camps']} field deployments, including two international campaigns — snow observations in Korea "
            'for the PyeongChang 2018 Winter Olympics, and the 2022 Taiwan–U.S.–Japan heavy-rain campaign, where I also operated the U.S. NCAR S-Pol radar — '
            'taking part from scientific planning through site survey. '
            'My Ph.D. at National Central University (NCU, 2022) developed the assimilation of retrieved temperature and humidity with radar data, '
            'a system later shared with Korean collaborators. '
            "As a postdoctoral fellow I have been funded for five consecutive years by Taiwan's National Science and Technology Council, "
            'and my work extends to statistics (clustering ensemble forecasts to explain extreme rainfall) and Arctic research. '
            f"Record: {S['published']} peer-reviewed papers ({S['first']} first-author, mainly in <em>Monthly Weather Review</em>; {S['review']} under review), "
            f"{S['conf']} conference presentations in {S['countries'] + 1} countries, invited talks in Sweden, the U.S. and Taiwan, "
            'and teaching of numerical weather modelling (partly in English) and radar training courses.'
        ),
        'h': {'summary': 'Profile', 'interests': 'Research Interests', 'edu': 'Education &amp; Positions',
              'field': 'Observation Experience', 'journal': 'Journal Publications', 'book': 'Book Chapter',
              'preprint': 'Preprint', 'thesis': 'Thesis', 'awards': 'Awards', 'confs': 'Conference Presentations',
              'intl': 'International ({n})', 'dom': 'Domestic ({n})', 'camps_all': 'All field deployments ({n})',
              'skills': 'Skills'},
        'field_role': 'TEAM-R mobile dual-polarization radar and NCU C-POL radar team member — site survey, system setup, radar operation and scan-strategy tests, surface weather stations and data analysis; edited the TEAM-R standard operating procedure manuals (site setup and teardown; daily observation SOP). International TEAM-R deployments include ICE-POP 2018 in Korea (rare snow and ice observations) and TAHOPE 2022, both from scientific planning through site survey.',
        'deploy': '×{n}',
        'pub_note': 'Bold = C.-Y. Ke.',
        'interests': [
            'Weather radar observation and mobile-radar field campaigns (TEAM-R)',
            'Multiple-Doppler wind and thermodynamic retrieval; mesoscale severe weather',
            'Radar data assimilation (EnKF, WRF-LETKF); thermodynamics and cloud microphysics',
            'Ensemble simulation, ensemble sensitivity analysis (ESA) and k-means clustering',
            'Convective-cell tracking and probabilistic nowcasting',
            'Arctic atmosphere and vertical atmospheric coupling',
        ],
        'edu': [
            ('2022 – present', 'Postdoctoral Research Fellow', 'Radar Meteorology Laboratory, National Central University (NCU)', 'Thermodynamic retrieval; radar data assimilation'),
            ('2022', 'Ph.D., Atmospheric Sciences', 'National Central University (NCU)', 'Radar meteorology; radar data assimilation; EnKF'),
            ('2014 – 2015', 'Research Assistant (full-time)', 'Department of Atmospheric Sciences, National Central University (NCU)', 'Radar meteorology; wind retrieval; radar data assimilation; VDRAS'),
            ('2014', 'M.S., Atmospheric Physics', 'Graduate Institute of Atmospheric Physics, National Central University (NCU)', 'Radar meteorology; wind retrieval; case analysis'),
            ('2012', 'B.S., Atmospheric Sciences', 'National Central University (NCU)', ''),
        ],
        'skills': [
            ('Modeling & DA', 'WRF, EnKF, WRF-LETKF, ensemble simulation, OSSE'),
            ('Radar analysis', 'Multiple-Doppler wind retrieval, thermodynamic retrieval, mobile radar operation'),
            ('Programming', 'Fortran, Python, MATLAB, NCL, GrADS, Linux'),
            ('Methods', 'Ensemble sensitivity analysis, k-means clustering, unsupervised machine learning'),
            ('Languages', 'Mandarin (native), Taiwanese, English'),
        ],
        # 之後補充：每筆 (年份, 內容)；空白時該段落不會出現
        'invited': [], 'projects': [], 'teaching': [], 'review': [],
        'h_extra': {'invited': 'Invited Talks', 'projects': 'Research Projects', 'teaching': 'Teaching, Mentoring & Academic Visits', 'review': 'Professional Service — Journal Reviewer'},
        'sep': ', ', 'dash': ' — ',
    },
    'zh': {
        'html_lang': 'zh-Hant',
        'name': '柯緁盈', 'name_sub': 'Chieh-Ying Ke',
        'title': '博士後研究員 · 雷達氣象',
        'unit': '國立中央大學 大氣科學學系 雷達氣象實驗室（桃園市中壢區）',
        'labels': {'email': 'Email', 'tel': '電話', 'web': '網站', 'orcid': 'ORCID', 'wos': 'ResearcherID', 'scholar': 'Scholar', 'linkedin': 'LinkedIn'},
        'metrics': [
            (S['published'], '期刊論文', f"第一作者 {S['first']} 篇 · MWR {N_MWR} 篇"),
            (S['conf'], '研討會發表', f"國際 {S['intl']} 篇 · {S['countries'] + 1} 個國家"),
            (N_INV, '受邀演講', '瑞典 · 美國 · 台灣'),
            (N_PROJ, '研究計畫', '國科會 · 氣象局 · 中科院'),
            (S['camps'], '野外觀測', f"含國際實驗 {N_INTL_CAMP} 次"),
        ],
        'summary': (
            '雷達氣象研究者，具備從野外觀測、雷達反演到資料同化與數值預報的完整研究能力，致力提升豪雨預報。'
            f"自 2012 年投入雷達氣象研究，參與野外觀測 {S['camps']} 次，包括兩項國際觀測實驗——韓國平昌冬奧的冰雪觀測，"
            '以及 2022 年台、美、日聯合豪雨觀測實驗（並加入美國國家大氣研究中心團隊操作 S-Pol 雷達），皆從科學規劃到場址勘查全程參與。'
            '博士研究（中央大學，2022）建立同化雷達反演溫度與水氣的方法，並提供韓國團隊進行國際比較研究。'
            '博士後期間連續五年獲國科會「延攬客座科技人才」補助，並跨足統計與極地研究，以統計分群結合系集預報解析極端降雨的成因。'
            f"已發表期刊論文 {S['published']} 篇（第一作者 {S['first']} 篇，主要刊登於 <em>Monthly Weather Review</em>；另 {S['review']} 篇審查中），"
            f"研討會發表 {S['conf']} 篇，足跡遍及 {S['countries'] + 1} 個國家，並於瑞典、美國及國內受邀演講；"
            '長期投入教學，負責數值模擬課程的 WRF 模式教學（含英語授課）與雷達訓練課程。'
        ),
        'h': {'summary': '簡介', 'interests': '研究專長', 'edu': '學歷與經歷', 'field': '觀測經驗',
              'journal': '期刊論文', 'book': '專書章節', 'preprint': '預印本', 'thesis': '學位論文', 'awards': '獲獎',
              'confs': '研討會發表', 'intl': '國際研討會（{n} 篇）', 'dom': '國內研討會（{n} 篇）',
              'camps_all': '野外觀測完整列表（{n} 次）', 'skills': '技術能力'},
        'field_role': 'TEAM-R 移動式雙偏極化雷達與 NCU C-POL 雷達團隊成員，負責場址勘查、系統架設、雷達操作與掃描策略測試、地面觀測站架設與資料分析，並編修 TEAM-R 標準作業程序手冊（架站與撤站、每日觀測 SOP）。其中韓國 ICE-POP（難得的冰雪觀測）與 TAHOPE 為國際觀測實驗，皆從科學實驗規劃到場址勘查全程參與。',
        'deploy': '{n} 次',
        'pub_note': '粗體為本人。',
        'interests': [
            '氣象雷達觀測與移動式雷達野外實驗（TEAM-R）',
            '多都卜勒雷達風場與熱動力反演；中尺度劇烈天氣',
            '雷達資料同化（EnKF、WRF-LETKF）；熱動力與雲微物理',
            '系集模擬、系集敏感度分析（ESA）與 k-means 分群',
            '對流胞追蹤與機率臨近預報',
            '北極大氣與大氣垂直耦合',
        ],
        'edu': [
            ('2022 – 現在', '博士後研究員', '國立中央大學 大氣科學學系 雷達氣象實驗室', '熱動力反演、雷達資料同化'),
            ('2022', '博士，大氣科學', '國立中央大學', '雷達氣象、雷達資料同化、系集卡爾曼濾波（EnKF）'),
            ('2014 – 2015', '專任助理', '國立中央大學 大氣科學學系', '雷達氣象、風場反演、雷達資料同化、VDRAS'),
            ('2014', '碩士，大氣物理', '國立中央大學 大氣物理研究所', '雷達氣象、風場反演、個案分析'),
            ('2012', '學士，大氣科學', '國立中央大學', ''),
        ],
        'skills': [
            ('模式與資料同化', 'WRF、EnKF、WRF-LETKF、系集模擬、OSSE'),
            ('雷達分析', '多都卜勒風場反演、熱動力反演、移動式雷達觀測'),
            ('程式語言', 'Fortran、Python、MATLAB、NCL、GrADS、Linux'),
            ('分析方法', '系集敏感度分析（ESA）、k-means 分群、非監督式機器學習'),
            ('語言', '中文（母語）、台語、英文'),
        ],
        'invited': [], 'projects': [], 'teaching': [], 'review': [],
        'h_extra': {'invited': '受邀演講', 'projects': '研究計畫參與', 'teaching': '教學、指導與學術交流', 'review': '學術服務：期刊審稿'},
        'sep': '，', 'dash': '｜',
    },
}

ICONS = {
    'summary': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>',
    'interests': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.5"/><path d="M12 12 L19 6"/>',
    'edu': '<path d="M2 9l10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/>',
    'field': '<path d="M3 20l6-11 4 7 3-4 5 8z"/><circle cx="17" cy="6" r="2"/>',
    'journal': '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/>',
    'book': '<path d="M4 4h7a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H4z"/><path d="M20 4h-7a3 3 0 0 0-3 3"/>',
    'preprint': '<path d="M6 3h9l4 4v14H6z"/><path d="M9 13h7"/>',
    'thesis': '<path d="M2 9l10-5 10 5-10 5z"/>',
    'awards': '<circle cx="12" cy="9" r="5"/><path d="M8.5 13l-1.5 8 5-3 5 3-1.5-8"/>',
    'confs': '<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M12 16v4M8 20h8"/>',
    'skills': '<path d="M14 7l3-3 3 3-3 3M4 20l9-9"/><path d="M7 4l3 3-3 3-3-3z"/>',
}

e = html.escape


def pick(item, key, lang):
    if lang == 'en':
        return item.get(key + '_en') or item.get(key) or ''
    return item.get(key) or item.get(key + '_en') or ''


research = load('research.yml')

# 研討會依標題關鍵字歸入研究主題（論文則使用 publications.yml 的 topics）
TOPIC_KW = {
    'radar': r'Doppler|Polarimetric|S-PolKa|雷達資料分析',
    'tracking': r'Nowcast|Storm-Based|Tracking Error|Convective Cells|對流胞|路徑預報',
    'retrieval': r'Retriev|Barrier-Jet|反演',
    'da': r'Assimilat|同化|Forecast Errors|預報誤差',
    'ensemble': r'Ensemble Simulation|Ensemble Sensitivity|Clustering|k-Means|Cluster Analysis|Unsupervised|Multi-Microphysics Ensemble|系集模擬',
    'arctic': r'Arctic|Polar Region|Vertical Atmospheric Coupl|極地',  # 注意：不可只寫 Polar（會誤判 Polarimetric）
}


def topic_counts():
    papers = {r['topic']: 0 for r in research}
    talks = {r['topic']: 0 for r in research}
    for p in pubs:
        for t in p.get('topics', []):
            if t in papers:
                papers[t] += 1
    for _, it in conf_items:
        for t in set(it.get('topics', [])):  # 研究主題直接讀 conferences.yml 的 topics
            if t in talks:
                talks[t] += 1
    return papers, talks


def radar_svg(lang):
    """研究主題分布雷達圖：論文與研討會兩組（徑向為平方根刻度；頂點標示實際篇數）。"""
    import math
    papers, talks = topic_counts()
    axes = [(r['topic'], r['label_en'] if lang == 'en' else r['label']) for r in research]
    vmax = 25
    cx, cy, R = 145, 116, 70
    n = len(axes)
    ang = [-math.pi / 2 + 2 * math.pi * k / n for k in range(n)]
    pt = lambda r, a: (cx + r * math.cos(a), cy + r * math.sin(a))
    rad = lambda v: R * math.sqrt(min(v, vmax) / vmax)
    g = []
    for ring in [1, 5, 10, 25]:
        pts = ' '.join('%.1f,%.1f' % pt(rad(ring), a) for a in ang)
        g.append(f'<polygon points="{pts}" class="ring"/>')
        x, y = pt(rad(ring), ang[0])
        g.append(f'<text x="{x + 3:.1f}" y="{y + 3:.1f}" class="tick">{ring}</text>')
    for a in ang:
        x, y = pt(R, a)
        g.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" class="spoke"/>')
    for data, cls in [(talks, 's2'), (papers, 's1')]:
        poly = ' '.join('%.1f,%.1f' % pt(rad(data[k]), a) for (k, _), a in zip(axes, ang))
        g.append(f'<polygon points="{poly}" class="area {cls}"/>')
        for (k, _), a in zip(axes, ang):
            x, y = pt(rad(data[k]), a)
            g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" class="dot {cls}"/>')
    for (k, label), a in zip(axes, ang):
        x, y = pt(R + 12, a)
        c = math.cos(a)
        anchor = 'middle' if abs(c) < .3 else ('start' if c > 0 else 'end')
        dy = -14 if math.sin(a) < -.5 else (9 if math.sin(a) > .5 else -3)
        g.append(f'<text x="{x:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}" class="lab">{label}'
                 f'<tspan x="{x:.1f}" dy="11" class="num n1">{papers[k]}</tspan><tspan class="sl"> / </tspan>'
                 f'<tspan class="num n2">{talks[k]}</tspan></text>')
    if lang == 'en':
        title, l1, l2, note = 'Research topics', 'Publications', 'Conference talks', 'Radial scale: √count · an item may cover several topics'
    else:
        title, l1, l2, note = '研究主題分布', '論文著作', '研討會發表', '徑向刻度：篇數平方根；一篇可屬多個主題'
    legend = (f'<div class="rleg"><span><i class="k1"></i>{l1}</span><span><i class="k2"></i>{l2}</span></div>')
    return (f'<figure class="radar"><figcaption>{title}</figcaption>'
            f'<svg viewBox="0 0 290 236" role="img" aria-label="{title}">{"".join(g)}</svg>'
            f'{legend}<p class="rnote">{note}</p></figure>')


def build(lang):
    T = TEXT[lang]
    H = T['h']

    def keep_first(head, body):
        """標題與後面第一個項目綁在一起（避免標題單獨留在頁尾）。body 須以 <ol ...> 或 <table ...> 開頭。"""
        m = re.match(r'(<(ol|table)[^>]*>)(<(li|tr)\b.*?</\4>)(.*)$', body, re.S)
        if not m:
            return head + body
        open_tag, tag, first, rest = m.group(1), m.group(2), m.group(3), m.group(5)
        return f'<div class="kh">{head}{open_tag}{first}</{tag}></div>{open_tag}{rest}'

    def section(key, title, body, cls=''):
        icon = f'<svg viewBox="0 0 24 24">{ICONS[key]}</svg>' if key in ICONS else ''
        h2 = f'<h2>{icon}{title}</h2>'
        # 小標題 h3 也與其第一個項目綁定
        body = re.sub(r'(<h3>(?:(?!</?h3>).)*</h3>)(<(ol|table)[^>]*>.*?</\3>)', lambda m: keep_first(m.group(1), m.group(2)), body, flags=re.S)
        if body.startswith('<ol') or body.startswith('<table'):
            return f'<section class="{cls}">{keep_first(h2, body)}</section>'
        if body.startswith('<div class="kh">'):
            return f'<section class="{cls}"><div class="kh">{h2}{body[len("<div class=\"kh\">"):]}</section>'
        return f'<section class="{cls}">{h2}{body}</section>'

    def pub_rows(kind, prefix):
        rows = []
        n = 0
        for p in pubs:
            if p['type'] != kind:
                continue
            n += 1
            doi = f' <span class="doi">doi:{e(p["doi"])}</span>' if p.get('doi') else ''
            if cites(p):
                doi += f' <span class="cite">{"被引用 " + str(cites(p)) + " 次" if lang == "zh" else "Cited by " + str(cites(p))}</span>'
            first = ' first' if str(p['authors']).startswith('<b>') else ''
            rows.append(
                f'<li class="pub{first}"><span class="tag">{prefix}{n}</span><span class="yr">{e(str(p["year"])) if str(p["year"]).isdigit() else "—"}</span><div>'
                f'{clean(pick(p, "authors", lang))}: <span class="ptitle">{e(pick(p, "title", lang))}</span>. {clean(pick(p, "venue", lang))}{doi}'
                + (f'<br><span class="muted pnote">{e(pick(p, "note", lang))}</span>' if p.get('note') else '') + '</div></li>')
        return '<ol class="list pubs">' + ''.join(rows) + '</ol>'

    awards = [(a['when_zh'] if lang == 'zh' else a['when'], pick(a, 'title', lang), pick(a, 'org', lang))
              for a in load('awards.yml')]

    # header
    lab = T['labels']
    cval = dict(CONTACT, email=f"{CONTACT['email']} · {CONTACT['gmail']}", tel=CONTACT['tel_' + lang])
    contact = ''.join(f'<div><b>{lab[k]}</b><span>{cval[k]}</span></div>' for k in ['email', 'tel', 'web', 'linkedin', 'orcid', 'wos', 'scholar'])
    photo = '<img class="photo" src="cv_photo.jpg" alt="">' if SHOW_PHOTO else ''
    metrics = ''.join(f'<div class="m"><b>{n}</b><span>{e(a)}</span><small>{e(b)}</small></div>' for n, a, b in T['metrics'])

    parts = []
    parts.append(section('summary', H['summary'], f'<p class="summary">{T["summary"]}</p>'))
    # 研究專長：直接使用網站「研究專長」的六個主題（_data/research.yml），顏色與網站一致
    RC = {'blue': '#1f6fb2', 'teal': '#0f9b8e', 'amber': '#d98e04', 'coral': '#e0573a', 'navy': '#0b2545', 'green': '#3a9d5d'}
    interests = section('interests', H['interests'], '<ul class="chips topics">' + ''.join(
        f'<li style="--c:{RC.get(r["color"], "#0f9b8e")}">{e(pick(r, "title", lang))}</li>' for r in research) + '</ul>')
    left = (interests if lang == 'zh' else '') + section('edu', H['edu'], '<ol class="list">' + ''.join(
        f'<li><span class="yr">{e(a)}</span><div><b>{e(b)}</b>{T["sep"]}{e(c)}'
        + (f'<br><span class="muted">{e(d)}</span>' if d else '') + '</div></li>'
        for a, b, c, d in T['edu']) + '</ol>')
    if lang == 'en':  # 英文：研究專長橫跨整頁，研究主題圖往下與學歷並排
        parts.append(interests)
    parts.append(f'<div class="two"><div>{left}</div>{radar_svg(lang)}</div>')

    _ct = load('campaign_types.yml')
    SHORT_EN = {'convection': 'Convection', 'heavyrain': 'Heavy Rain', 'support': 'Radar Support', 'marine': 'Marine',
                'winter': 'Snowfall', 'monsoon': 'Monsoon', 'typhoon': 'Typhoon', 'meiyu': 'Mei-Yu', 'training': 'Training',
                'integrated': 'Integrated', 'cloudseed': 'Cloud Seeding'}
    def type_chip(t):
        c = _ct[t]['color']; c = '#0b2545' if 'var(' in str(c) else c
        return (f'<span class="tchip" style="--t:{c}"><svg viewBox="0 0 24 24">{_ct[t]["icon"]}</svg>'
                f'{e(_ct[t]["zh"] if lang == "zh" else SHORT_EN.get(t, _ct[t]["en"]))}</span>')
    NOTES = {  # 非 TEAM-R 的兩項另外說明
        'CITEWARM': ('協助規劃實驗、參與儀器場勘協調、資料蒐集分析、施放微型探空',
                     'Experiment planning, instrument site-survey coordination, data collection and analysis, mini-radiosonde launches'),
        'PRECIP': ('加入美國 NCAR 團隊值班操作 S-Pol 雷達，與美國科學家交流劇烈天氣現場觀測與分析',
                   'With the NCAR team; exchanged severe-weather field observation and analysis with U.S. scientists'),
    }
    rows = [(yr, en_, zh, ty, next((v for k, v in NOTES.items() if en_.startswith(k)), None), int(re.match(r'\d{4}', yr).group()) if '/' not in yr and '–' not in yr else None) for yr, en_, zh, n, ty in GROUPED]
    rows = [r[:5] for r in rows]
    precip = ('2022', 'PRECIP 2022 — U.S. NCAR S-Pol radar operation shifts',
              'PRECIP 2022 美國 NCAR S-Pol 雷達觀測值班', 'heavyrain', NOTES['PRECIP'])
    cwa = ('2026', 'CWA cloud radar training course and field observation',
           '中央氣象署雲雷達訓練課程與實地觀測', 'training',
           ('新竹港南風景區（3/12、3/13、3/19）', 'Gangnan Scenic Area, Hsinchu (Mar 12, 13 & 19)'))
    others = [r for r in rows if r[1].startswith('CITEWARM')] + [cwa, precip]
    rows = [r for r in rows if not r[1].startswith('CITEWARM')]
    def note_html(nt):
        return f'<br><span class="muted fnote">{e(nt[0] if lang == "zh" else nt[1])}</span>' if nt else ''
    def li(yr, en_, zh, ty, nt):
        return f'<li><span class="yr">{e(yr)}</span>{type_chip(ty)}<div><b>{e(zh if lang == "zh" else en_)}</b>{note_html(nt)}</div></li>'
    h_tr, h_ot = ('TEAM-R 觀測實驗', '其他觀測實驗') if lang == 'zh' else ('TEAM-R Campaigns', 'Other Campaigns')
    top = f'<h3>{h_tr}</h3><p class="role">{e(T["field_role"])}</p>'
    field = ((f'<div class="field2"><div>{top}' if lang == 'zh' else f'{top}<div class="field2 en"><div>') + '<ol class="list fieldl">'
             + ''.join(li(*r) for r in rows) + f'</ol><h3>{h_ot}</h3><ol class="list fieldl">' + ''.join(li(*r) for r in others)
             + f'</ol></div><figure class="cmapfig"><figcaption>{"觀測地點" if lang == "zh" else "Field Sites"}</figcaption>{camp_map_svg(lang)}</figure></div>')
    T = dict(T)
    _pl = []  # 同名計畫（連續年度）在 CV 中合併為一列，例如 2022–2023
    for pr in load('projects.yml'):
        prev = next((x for x in _pl if x['title'] == pr['title'] and x['funder'] == pr['funder']), None)
        if prev:  # 同名計畫：年份合併為區間（如 2024–2025、2022–2023）
            prev['years'] = f"{pr['years']}–{str(prev['years']).split('–')[-1]}"
        else:
            _pl.append(dict(pr))
    T['projects'] = [(pr.get('years_zh') if lang == 'zh' and pr.get('years_zh') else pr['years'],
                      f'<b>{e(pick(pr, "title", lang))}</b><br><span class="muted">{e(pick(pr, "funder", lang))}{T["dash"]}{e(pick(pr, "role", lang))}</span>')
                     for pr in _pl]
    def inv_row(t):
        talk = pick(t, 'talk', lang)
        host, note = e(pick(t, 'host', lang)), e(pick(t, 'note', lang))
        if not talk:
            return f'<b>{host}</b><span class="muted">{T["dash"]}{note}</span>'
        au = f'{t["authors"]}<br>' if t.get('authors') else ''
        return f'<b>{e(talk)}</b><br>{au}<span class="muted">{host}{T["dash"]}{note}</span>'
    _il = load('invited.yml')
    _go = list(dict.fromkeys(t.get('group', i) for i, t in enumerate(_il)))  # 同一 group 排在一起
    _il = [t for g in _go for i, t in enumerate(_il) if t.get('group', i) == g]
    T['invited'] = [(t.get('years') or ('Invited' if lang == 'en' else '受邀'), inv_row(t)) for t in _il]
    def teach_row(t):
        yrs = (t.get('years_zh') if lang == 'zh' else None) or t.get('years')
        yrs = f'<span class="muted">（{e(str(yrs))}）</span>' if lang == 'zh' and yrs else (f'<span class="muted"> ({e(str(yrs))})</span>' if yrs else '')
        desc = f'<br><span class="muted">{e(pick(t, "desc", lang))}</span>' if t.get('desc') else ''
        doi = next((l['url'].replace('https://doi.org/', '') for l in t.get('links', []) if 'doi.org' in l['url']), None)
        doi = f' <span class="doi">DOI: {e(doi)}</span>' if doi else ''
        return f'<b>{e(pick(t, "title", lang))}</b>{yrs}{desc}{doi}'
    _tl = load('teaching.yml')
    _order = list(dict.fromkeys(t['kind'] for t in _tl))  # 同類別歸在一起，依首次出現順序
    _tl = [t for k in _order for t in _tl if t['kind'] == k]
    T['teaching'] = [(pick(t, 'label', lang) if i == 0 or _tl[i - 1]['kind'] != t['kind'] else '', teach_row(t)) for i, t in enumerate(_tl)]
    # 雷達訓練課程：CV 中合併成一列（講題（年份）以分號串接），節省篇幅
    _tr = [t for t in _tl if t['kind'] == 'train']
    if _tr:
        _sep = '；' if lang == 'zh' else '; '
        _row = (_sep.join(f'{e(pick(t, "title", lang))}' + (f'（{e(str(t.get("years_zh") or t["years"]))}）' if lang == 'zh' else f' ({e(str(t["years"]))})') for t in _tr))
        _lead = '擔任雷達訓練課程講師：' if lang == 'zh' else 'Instructor, radar training courses: '
        _k = next(i for i, t in enumerate(_tl) if t['kind'] == 'train')
        _rows = [r for r, t in zip(T['teaching'], _tl) if t['kind'] != 'train']
        _rows.insert(_k, (pick(_tr[0], 'label', lang), f'<b>{_lead}</b>{_row}'))
        T['teaching'] = _rows
    T['review'] = [(r['years'], (f'<i>{e(r["journal"])}</i>（{e(r["publisher"])}）｜審稿 {r["count"]} 篇，{e(r["verified"])}' if lang == 'zh'
                    else f'<i>{e(r["journal"])}</i> ({e(r["publisher"])}) — {r["count"]} manuscript reviews, {e(r["verified_en"])}'))
                   for r in load('reviews.yml')]
    # ── 主要區塊整合：著作、研究計畫、野外觀測、演講與研討會、教學與學術服務、獲獎 ──
    HH = ({'pubs': '著作發表', 'talks': '受邀演講與研討會發表', 'tsv': '教學、指導與學術服務',
           'invited': '受邀演講（{n} 場）', 'confs': f'研討會發表（{S["conf"]} 篇）', 'teach': '教學、訓練與研究指導', 'review': '期刊審稿'} if lang == 'zh' else
          {'pubs': 'Publications', 'talks': 'Invited Talks &amp; Conference Presentations', 'tsv': 'Teaching, Mentoring &amp; Service',
           'invited': 'Invited Talks ({n})', 'confs': f'Conference Presentations ({S["conf"]})', 'teach': 'Teaching, Training &amp; Mentoring', 'review': 'Journal Reviewing'})
    def plain_list(rows):
        return '<ol class="list">' + ''.join(f'<li><span class="yr">{e(str(a))}</span><div>{b}</div></li>' for a, b in rows) + '</ol>'

    pub_body = f'<h3>{H["journal"]} <span class="note">{T["pub_note"]}</span></h3>'
    if cite_summary(lang):
        pub_body += f'<p class="citesum">{cite_summary(lang)}</p>'
    pub_body += pub_rows('journal', 'J')
    pub_body += f'<h3>{H["book"]}</h3>' + pub_rows('book', 'B')
    if any(p['type'] == 'preprint' for p in pubs):
        pub_body += f'<h3>{H["preprint"]}</h3>' + pub_rows('preprint', 'P')
    pub_body += f'<h3>{H["thesis"]}</h3>' + pub_rows('thesis', 'T')
    parts.append(section('journal', HH['pubs'], pub_body))

    # 順序：著作 → 教學指導與學術服務 → 觀測經驗 → 研究計畫 → 受邀演講 → 獲獎 → 技術能力 → 研討會發表 → 附錄
    parts.append(section('edu', HH['tsv'], f'<h3>{HH["teach"]}</h3>' + plain_list(T['teaching'])
                         + (f'<h3>{HH["review"]}</h3>' + plain_list(T['review']) if T['review'] else '')))
    parts.append(section('field', H['field'], field))
    parts.append(section('edu', T['h_extra']['projects'], plain_list(T['projects'])))
    parts.append(section('confs', HH['invited'].format(n=N_INV), plain_list(T['invited'])))
    if awards:
        parts.append(section('awards', H['awards'], '<ol class="list">' + ''.join(
            f'<li><span class="yr">{e(str(y))}</span><div><b>{e(a)}</b>{T["sep"]}{e(v)}</div></li>' for y, a, v in awards) + '</ol>'))

    sk_rows = []
    for g in load('skills.yml'):
        items = g['items_en'] if lang == 'en' else g['items']
        ev = pick(g, 'evidence', lang)
        sk_rows.append(f'<tr><th>{e(pick(g, "title", lang))}</th><td>{e(("; " if lang == "en" else "、").join(items))}'
                       + (f'<br><span class="muted sk-ev">{e(ev)}</span>' if ev else '') + '</td></tr>')
    parts.append(section('skills', H['skills'], '<table class="skills">' + ''.join(sk_rows) + '</table>'))

    def conf_list(items, prefix):
        return '<ol class="list small">' + ''.join(
            f'<li><span class="tag">{prefix}{i + 1}</span><span class="yr">{y}</span><div>{clean(pick(it, "text", lang))}</div></li>'
            for i, (y, it) in enumerate(items)) + '</ol>'
    parts.append(section('confs', HH['confs'],
                         f'<h3>{H["intl"].format(n=len(intl))}</h3>' + conf_list(intl, 'C') +
                         f'<h3>{H["dom"].format(n=len(domestic))}</h3>' + conf_list(domestic, 'D')))

    camp_li = [f'<li><span class="yr">{e(c["when"][:7].strip())}</span>'
               f'<div>{e(pick(c, "title", lang))} <span class="muted">{T["dash"]}{e(pick(c, "where", lang))}</span></div></li>'
               for c in camps]
    # 手動分成左右兩欄（依文字長度估計行數平均分配），避免瀏覽器多欄排版跨頁時排錯
    _w = [1 + len(pick(c, 'title', lang) + pick(c, 'where', lang)) // (34 if lang == 'zh' else 58) for c in camps]
    _cut, _acc = len(camps), 0
    for i, w in enumerate(_w):
        _acc += w
        if _acc * 2 > sum(_w):
            _cut = i
            break
    camp_rows = (f'</ol><ol class="list small camps2">'.join([''.join(camp_li[:_cut]), ''.join(camp_li[_cut:])]))
    parts.append(section('field', H['camps_all'].format(n=S['camps']), f'<div class="camps2g"><ol class="list small camps2">{camp_rows}</ol></div>'))

    fonts = ('"Noto Sans TC", "Noto Sans CJK TC", "Inter", Arial, sans-serif' if lang == 'zh'
             else '"Inter", "Noto Sans TC", "Noto Sans CJK TC", Arial, sans-serif')
    lh = 1.37 if lang == 'zh' else 1.35
    return f'''<!doctype html><html lang="{T["html_lang"]}"><head><meta charset="utf-8"><title>{T["name"]} — CV</title>
<style>
@page {{ size: A4; margin: 11mm 12mm 12mm 12mm; }}
* {{ box-sizing: border-box; }}
:root {{ --navy: #0b2545; --teal: #0f9b8e; --blue: #1f6fb2; --coral: #e0573a; --amber: #d98e04; --muted: #5b6878; --line: #dbe3ec; --soft: #f1f6f9; }}
body {{ font-family: {fonts}; color: #1a2433; font-size: 9.4pt; line-height: {lh}; margin: 0; }}
header {{ display: grid; grid-template-columns: {'96px ' if SHOW_PHOTO else ''}1fr; gap: 18px; align-items: center;
  padding: 14px 16px 12px; border-radius: 12px; color: #1a2433; position: relative; overflow: hidden;
  background: linear-gradient(180deg, #f4f9fb 0%, #ffffff 100%); border: 1px solid var(--line); }}
header::before {{ content: ""; position: absolute; left: 0; right: 0; top: 0; height: 4px;
  background: linear-gradient(90deg, var(--blue), var(--teal) 35%, #3a9d5d 55%, var(--amber) 78%, var(--coral)); }}
.photo {{ width: 96px; height: 96px; border-radius: 50%; object-fit: cover; border: 3px solid var(--line); }}
h1 {{ font-size: 21pt; margin: 0; color: var(--navy); letter-spacing: .2px; line-height: 1.15; white-space: nowrap; }}
h1 small {{ font-size: 11.5pt; font-weight: 500; color: var(--muted); margin-left: 8px; }}
.role-line {{ margin: 4px 0 0; font-weight: 600; color: var(--teal); }}
.unit {{ margin: 1px 0 0; color: var(--muted); font-size: 8.8pt; }}
.contact {{ font-size: 8.2pt; line-height: 1.5; color: #33404f; margin-top: 6px; display: flex; flex-wrap: wrap; gap: 2px 14px; padding-top: 6px; border-top: 1px dashed var(--line); }}
.contact div {{ white-space: nowrap; }}
.contact b {{ color: var(--teal); font-weight: 600; margin-right: 4px; }}
.metrics {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 7px; margin: 10px 0 4px; }}
.m b .since {{ font-style: normal; font-size: .5em; font-weight: 600; margin-right: 3px; vertical-align: .3em; }}
.m:nth-child(5) {{ border-top-color: #3a9d5d; }}
.m {{ border: 1px solid var(--line); border-top: 3px solid var(--teal); border-radius: 8px; padding: 6px 8px; text-align: center; background: #fff; }}
.m:nth-child(1) {{ border-top-color: var(--amber); }} .m:nth-child(2) {{ border-top-color: var(--coral); }}
.m:nth-child(3) {{ border-top-color: var(--blue); }} .m:nth-child(4) {{ border-top-color: var(--navy); }}
.m b {{ display: block; font-size: 17pt; line-height: 1.1; color: var(--navy); white-space: nowrap; }}
.m span {{ display: block; font-size: 8.2pt; font-weight: 600; }}
.m small {{ display: block; font-size: 7.4pt; color: var(--muted); }}
section {{ margin-top: 19px; }}
section.keep {{ break-inside: avoid; }}
.fnote {{ font-size: 8pt; }}
.tchip {{ display: inline-flex; align-items: center; gap: 2px; font-size: 7pt; font-weight: 700; color: var(--t); background: color-mix(in srgb, var(--t) 11%, #fff);
  border-radius: 999px; padding: 0 6px 0 4px; margin-right: 5px; vertical-align: 1px; white-space: nowrap; }}
.tchip svg {{ width: 9px; height: 9px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }}
.kh {{ break-inside: avoid; }} .kh + ol, .kh + table {{ margin-top: 0; }} .kh > ol, .kh > table {{ margin-bottom: 0; }}
.pnote {{ font-size: 8.2pt; }}
.field2 {{ display: grid; grid-template-columns: minmax(0, 1fr) {'196px' if lang == 'zh' else '200px'}; gap: 14px; align-items: start; }} .cmapfig {{ break-inside: avoid; }}
.field2 > .cmapfig {{ margin-top: 27px; }} .field2.en > .cmapfig {{ margin-top: 14px; }} .cmapfig {{ margin: 0; border: 1px solid var(--line); border-radius: 10px; background: var(--soft); padding: 8px 8px 6px; break-inside: avoid; }} .cmapfig figcaption {{ font-size: 9pt; font-weight: 700; color: var(--navy); text-align: center; text-transform: uppercase; letter-spacing: .6px; margin-bottom: 5px; }} .cmap {{ display: block; width: 100%; height: auto; border-radius: 8px; }}
.cmap .sea {{ fill: #eef4f8; }} .cmap .land {{ fill: #d5dbe2; stroke: #fff; stroke-width: .8; }}
.cmap .inset-frame {{ fill: #f3f7fa; stroke: #b8c2cd; stroke-width: .8; }} .cmap .inset-text {{ font-size: 7px; font-weight: 700; fill: #5b6878; }}
.list.fieldl .yr {{ white-space: nowrap; }} .list.fieldl li {{ grid-template-columns: {'72px 86px' if lang == 'zh' else '72px 84px'} 1fr; gap: 6px; align-items: baseline; }} .list.fieldl .tchip {{ justify-self: start; margin-right: 0; }}
.camps2g {{ display: grid; grid-template-columns: 1fr 1fr; gap: 0 18px; }} .camps2g > ol + ol {{ border-left: 0.6px solid var(--line); padding-left: 18px; margin-left: -0.3px; }} .list.small.camps2 li {{ grid-template-columns: 52px 1fr; gap: 4px; font-size: 7.5pt; line-height: 1.18; margin-bottom: 1.5px; }}
h2 {{ break-after: avoid; }}
.two {{ display: grid; grid-template-columns: minmax(0, 1fr) 250px; gap: 16px; align-items: center; }}
.radar {{ margin: 11px 0 0; border: 1px solid var(--line); border-radius: 10px; background: var(--soft); padding: 8px 6px 6px; break-inside: avoid; }}
.radar figcaption {{ font-size: 9pt; font-weight: 700; color: var(--navy); text-align: center; text-transform: uppercase; letter-spacing: .6px; }}
.radar svg {{ display: block; width: 100%; height: auto; overflow: visible; }}
.radar .ring {{ fill: none; stroke: #c9d4df; stroke-width: .7; }}
.radar .spoke {{ stroke: #c9d4df; stroke-width: .7; }}
.radar .tick {{ font-size: 6.5px; fill: #8a96a3; }}
.radar .area {{ stroke-width: 2; stroke-linejoin: round; }}
.radar .area.s1 {{ fill: rgba(15,155,142,.25); stroke: #0f9b8e; }}
.radar .area.s2 {{ fill: rgba(224,87,58,.10); stroke: #e0573a; stroke-dasharray: 4 2.5; }}
.radar .dot {{ stroke: #fff; stroke-width: 1.4; }} .radar .dot.s1 {{ fill: #0f9b8e; }} .radar .dot.s2 {{ fill: #e0573a; }}
.radar .sl {{ fill: #8a96a3; font-size: 9px; }}
.rleg {{ display: flex; justify-content: center; gap: 12px; font-size: 7.6pt; color: #1a2433; margin-top: 2px; }}
.rleg i {{ display: inline-block; width: 14px; height: 0; border-top: 2.5px solid #0f9b8e; vertical-align: middle; margin-right: 4px; }}
.rleg i.k2 {{ border-top: 2.5px dashed #e0573a; }}
.radar .lab {{ font-size: 8.6px; fill: #1a2433; font-weight: 600; }}
.radar .num {{ font-weight: 800; font-size: 10.5px; fill: #1a2433; }}
.rnote {{ margin: 0; font-size: 6.8pt; color: var(--muted); text-align: center; }}
h2 {{ display: flex; align-items: center; gap: 7px; font-size: 10.6pt; text-transform: uppercase; letter-spacing: .8px; color: var(--navy);
  margin: 0 0 6px; padding-bottom: 3px; border-bottom: 1.5px solid var(--line); }}
h2 svg {{ width: 15px; height: 15px; fill: none; stroke: var(--teal); stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; flex: none; }}
h2 .note {{ margin-left: auto; text-transform: none; letter-spacing: 0; font-weight: 400; font-size: 8pt; color: var(--muted); }}
h3 {{ font-size: 9.4pt; color: var(--blue); margin: 6px 0 4px; }}
.summary {{ margin: 0; text-align: justify; }}
.chips {{ list-style: none; padding: 0; margin: 0; display: flex; flex-wrap: wrap; gap: 5px; }}
.chips li {{ padding: 2px 10px; border-radius: 999px; background: #e7f5f3; color: #0b5e57; font-size: 8.6pt; }}
.chips.topics li {{ color: var(--c); background: color-mix(in srgb, var(--c) 10%, #fff); font-weight: 600; }}
.list {{ list-style: none; padding: 0; margin: 0; }}
.list li {{ display: grid; grid-template-columns: 96px 1fr; gap: 8px; margin-bottom: 2.5px; break-inside: avoid; }}
.list.pubs li, .list.small li:has(.tag) {{ grid-template-columns: 26px 44px 1fr; gap: 6px; }}
.list.small li {{ font-size: 8.3pt; margin-bottom: 1px; }}
.tag {{ color: var(--muted); font-size: 7.8pt; font-weight: 600; padding-top: 1px; }}
.pub.first .tag {{ color: var(--coral); }}
.ptitle {{ font-weight: 600; }}
.yr {{ color: var(--teal); font-weight: 700; font-variant-numeric: tabular-nums; }}
.muted {{ color: var(--muted); }}
.role {{ margin: 0 0 5px; padding: 5px 9px; background: var(--soft); border-left: 3px solid var(--teal); border-radius: 4px; font-size: 8.8pt; }}
.pill {{ display: inline-block; font-size: 7.6pt; font-weight: 600; padding: 0 7px; border-radius: 999px; background: #e7f5f3; color: #0b5e57; margin-left: 4px; }}
.doi {{ color: var(--muted); font-size: 8pt; }}
.cite {{ display: inline-block; font-size: 7.6pt; font-weight: 700; color: var(--teal); background: #e7f5f3; border-radius: 3px; padding: 0 4px; white-space: nowrap; }}
.citesum {{ margin: -2px 0 5px; font-size: 8.4pt; font-weight: 600; color: var(--teal); }}
.skills {{ border-collapse: collapse; }} .skills tr {{ break-inside: avoid; }} .skills th {{ text-align: left; padding: 1px 12px 1px 0; color: var(--navy); width: 150px; vertical-align: top; }} .skills td {{ padding: 2px 0 4px; }} .skills th {{ padding-top: 2px !important; }} .sk-ev {{ font-size: 8pt; }}
b {{ font-weight: 700; }}
</style></head><body>
<header>
  {photo}
  <div>
    <h1>{T["name"]}<small>{T["name_sub"]}</small></h1>
    <p class="role-line">{T["title"]}</p>
    <p class="unit">{T["unit"]}</p>
    <div class="contact">{contact}</div>
  </div>
</header>
<div class="metrics">{metrics}</div>
{''.join(parts)}
</body></html>'''


for lang, fname in [('en', 'cv.html'), ('zh', 'cv_zh.html')]:
    out = os.path.join(ROOT, 'tools', fname)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(build(lang))
    print('wrote', out)
# 網站「關於我」頁使用的研究主題雷達圖（與 CV 相同資料）
for lang in ['zh', 'en']:
    out = os.path.join(ROOT, '_includes', f'topic-radar-{lang}.html')
    with open(out, 'w', encoding='utf-8') as f:
        f.write('<!-- 由 tools/make_cv.py 自動產生，請勿手動修改 -->\n' + radar_svg(lang) + '\n')
    print('wrote', out)
print('stats', STATS)
print('groups', [(g[0], g[1], g[3]) for g in GROUPED], 'ungrouped', [c.get('title_en') for c in OTHER])
