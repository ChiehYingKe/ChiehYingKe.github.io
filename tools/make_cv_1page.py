#!/usr/bin/env python3
"""一頁版 CV（中／英）：重點摘要，數字與完整版共用 _data/*.yml。
輸出 tools/cv1.html、tools/cv1_zh.html；再由 tools/cv_to_pdf.js 轉成 assets/cv/*_1page.pdf。
執行：python3 tools/make_cv_1page.py （會一併重新產生完整版 CV 的 HTML）
"""
import contextlib
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import make_cv as M  # 共用資料與統計

from html import escape as e

S = M.STATS
pick, load, clean = M.pick, M.load, M.clean


def build(lang):
    zh = lang == 'zh'
    T = M.TEXT[lang]
    C = M.CONTACT

    # ---------- 抬頭與統計 ----------
    contact = (f'<span><b>Email</b> {C["email"]} · {C["gmail"]}</span>'
               f'<span><b>{"電話" if zh else "Phone"}</b> {C["tel_" + lang]}</span><span><b>{"網站" if zh else "Web"}</b> {C["web"]}</span>'
               f'<span><b>LinkedIn</b> {C["linkedin"]}</span><span><b>ORCID</b> {C["orcid"]}</span>')
    metrics = ''.join(f'<div class="m"><b>{n}</b><span>{e(a)}</span><small>{e(b)}</small></div>' for n, a, b in T['metrics'])

    # ---------- 簡介（精簡版） ----------
    if zh:
        profile = ('雷達氣象研究者，具備從野外觀測、雷達反演到資料同化與數值預報的完整研究能力，致力提升豪雨預報。'
                   f'參與野外觀測 {S["camps"]} 次，包括韓國平昌冬奧冰雪觀測與 2022 年台美日聯合豪雨觀測實驗（操作美國 NCAR S-Pol 雷達），皆從科學規劃到場址勘查全程參與。'
                   '博士研究建立同化雷達反演溫度與水氣的方法，並提供韓國團隊進行國際比較研究；博士後期間連續五年獲國科會「延攬客座科技人才」補助，並跨足統計與極地研究。'
                   '長期投入教學，負責數值模擬課程的 WRF 模式教學（含英語授課）與雷達訓練課程。')
    else:
        profile = ('Radar meteorologist connecting the full chain from field observation to forecasting — collecting radar data in the field, '
                   'retrieving storm winds and thermodynamics, and assimilating them into numerical models to improve heavy-rainfall prediction. '
                   f'{S["camps"]} field deployments, including snow observations in Korea (PyeongChang 2018) and the 2022 Taiwan–U.S.–Japan campaign '
                   'operating the U.S. NCAR S-Pol radar, from scientific planning through site survey. '
                   "Ph.D. method for assimilating retrieved temperature and humidity, shared with Korean collaborators; funded five consecutive years "
                   "by Taiwan's National Science and Technology Council; interdisciplinary work in statistics and Arctic research; "
                   'teaches WRF modelling (partly in English) and radar training courses.')

    # ---------- 研究專長 ----------
    RC = {'blue': '#1f6fb2', 'teal': '#0f9b8e', 'amber': '#d98e04', 'coral': '#e0573a', 'navy': '#0b2545', 'green': '#3a9d5d'}
    chips = ''.join(f'<li style="--c:{RC.get(r["color"], "#0f9b8e")}">{e(pick(r, "title", lang))}</li>' for r in M.research)

    # ---------- 學歷與經歷 ----------
    short = lambda y: re.sub(r'(\d{4})–\d{2}(\d{2})', r'\1–\2', y.replace(' – ', '–').replace('present', 'now').replace('現在', '今'))
    edu = ''.join(f'<li><span class="yr">{e(short(a))}</span><div><b>{e(b)}</b><br><span class="muted">{e(c)}</span></div></li>'
                  for a, b, c, d in T['edu'])

    # ---------- 期刊論文（全部，精簡格式） ----------
    pubs = ''
    n = 0
    for p in M.pubs:
        if p['type'] != 'journal':
            continue
        n += 1
        venue = clean(pick(p, 'venue', lang))
        venue = re.sub(r',\s*\d[\d\s,–\-]*\.?$', '', venue).rstrip('.')  # 只保留期刊名（去卷期頁）
        first = ' first' if str(p['authors']).startswith('<b>') else ''
        cy = (f'<span class="cite">{"引用 " + str(M.cites(p)) if zh else "cited " + str(M.cites(p))}</span>' if M.cites(p) else '')
        pubs += (f'<li class="pub{first}"><span class="yr">{e(str(p["year"]))}{cy}</span><div>{clean(pick(p, "authors", lang))}: '
                 f'<span class="pt">{e(pick(p, "title", lang))}</span>. {venue}.</div></li>')

    # ---------- 研究計畫（依類別摘要） ----------
    prj = load('projects.yml')
    def yrs(block):
        ys = sorted({int(str(p['years'])[:4]) for p in prj if p.get('block') == block})
        return f'{ys[0]}–{ys[-1]}' if len(ys) > 1 else str(ys[0])
    if zh:
        proj = [(yrs('talent'), '國科會「延攬客座科技人才」補助（連續五年）：雙偏極化與差異反射率同化、熱動力反演、近地表水氣反演'),
                (yrs('nstc'), '國科會跨領域助攻計畫：統計分群演算法解析極端天氣；北極研究聯合助攻（赴北極架設儀器）'),
                (f"{yrs('cwb1')[:4]}–{yrs('cwb2')[-4:]}", '中央氣象局委託計畫（6 項）：對流胞臨近預報、冰雹與致災對流、觀測資料同化效益、邊界層觀測'),
                (yrs('ncsist'), '國家中山科學研究院：無人機人工增雨焰彈試驗之天氣守視與觀測')]
    else:
        proj = [(yrs('talent'), "NSTC Visiting S&T Talent grants (five consecutive years): dual-pol & ZDR assimilation; thermodynamic retrieval; near-surface moisture retrieval"),
                (yrs('nstc'), 'NSTC interdisciplinary joint projects: statistical clustering for extreme weather; Arctic research (on-site instrument deployment)'),
                (f"{yrs('cwb1')[:4]}–{yrs('cwb2')[-4:]}", 'Central Weather Bureau contracts (6): convective-cell nowcasting, hail and hazardous cells, data-assimilation benefits, boundary layer'),
                (yrs('ncsist'), 'NCSIST: weather watch and observation for UAV cloud-seeding flare tests')]
    proj_html = ''.join(f'<li><span class="yr">{e(re.sub(r"(\d{4})–\d{2}(\d{2})", r"\1–\2", a))}</span><div>{e(b)}</div></li>' for a, b in proj)

    # ---------- 觀測經驗 ----------
    if zh:
        field = [('2017', '<b>ICE-POP 2018</b> 平昌冬奧國際觀測（韓國）：TEAM-R 值班，冰雪觀測'),
                 ('2022', '<b>TAHOPE / PRECIP</b> 台美日聯合豪雨觀測：TEAM-R 與美國 NCAR S-Pol 雷達值班'),
                 ('2015–25', '<b>TEAM-R</b> 台灣觀測實驗：YESRain、TASSE、FAOSE、西南氣流、颱風、雷達站支援等；編修 TEAM-R SOP 手冊'),
                 ('2026', '<b>氣象署雲雷達訓練</b>：課程與新竹港南實地觀測'),
                 ('2026', '<b>CITEWARM</b> 嘉南平原對流肇始實驗：實驗規劃、場勘協調、施放微型探空')]
    else:
        field = [('2017', '<b>ICE-POP 2018</b> (Korea): TEAM-R shifts, snow and ice observations'),
                 ('2022', '<b>TAHOPE / PRECIP</b>: Taiwan–U.S.–Japan campaign; TEAM-R and NCAR S-Pol radar shifts'),
                 ('2015–25', '<b>TEAM-R</b> campaigns in Taiwan: YESRain, TASSE, FAOSE, monsoon, typhoons, radar-station support; edited TEAM-R SOP manuals'),
                 ('2026', '<b>CWA cloud radar training</b>: course and field observation, Gangnan, Hsinchu'),
                 ('2026', '<b>CITEWARM</b>: experiment planning, site-survey coordination, mini-radiosonde launches')]
    field_html = ''.join(f'<li><span class="yr">{a}</span><div>{b}</div></li>' for a, b in field)

    # ---------- 受邀演講 ----------
    if zh:
        talks = [('2023', '瑞典 Chalmers 理工大學、哥德堡大學（短期訪問）'), ('2024', '美國夏威夷大學（線上）'),
                 ('2025', '東吳大學數學系'), ('2023–26', '南區統計研討會邀請演講（4 屆）')]
    else:
        talks = [('2023', 'Chalmers Univ. of Technology & Univ. of Gothenburg, Sweden (research visit)'), ('2024', 'University of Hawaiʻi (online)'),
                 ('2025', 'Dept. of Mathematics, Soochow University'), ('2023–26', 'Southern Taiwan Statistics Conference (4 invited talks)')]
    talks_html = ''.join(f'<li><span class="yr">{a}</span><div>{e(b)}</div></li>' for a, b in talks)

    # ---------- 教學與服務 ----------
    if zh:
        teach = [('2022–26', '大氣系「數值模擬」WRF 模式教學（112–114 學年度英語授課）'),
                 ('2014–26', '雷達訓練課程講師（SOLO、Rakit、雙偏極化雷達操作等）'),
                 ('2016–22', '課程助教：大氣科學概論、雲微物理、向量分析、數值模擬、專題'),
                 ('2022', '協助指導碩士生（成果發表於 MWR 2025）'),
                 ('2023', '期刊審稿：Acta Geophysica（Springer Nature）')]
    else:
        teach = [('2022–26', 'WRF model lectures, Numerical Simulation course (in English 2023–2025)'),
                 ('2014–26', 'Instructor, radar training courses (SOLO, Rakit, dual-pol radar operation)'),
                 ('2016–22', 'TA: Intro. Atmospheric Sciences, Cloud Microphysics, Vector Analysis, Numerical Simulation'),
                 ('2022', 'Co-mentored an M.S. student (published in MWR 2025)'),
                 ('2023', 'Reviewer, Acta Geophysica (Springer Nature)')]
    teach_html = ''.join(f'<li><span class="yr">{a}</span><div>{e(b)}</div></li>' for a, b in teach)

    # ---------- 獲獎 ----------
    aw = load('awards.yml')
    awards_html = ''.join(f'<li><span class="yr">{e(str(a["when"]))}</span><div>{e(pick(a, "title", lang))}</div></li>' for a in aw[:3])

    # ---------- 技能 ----------
    skills = ('雷達：TEAM-R、NCU C-POL、WISSDOM、TPTRS、Rakit｜同化與模式：WRF、EnKF、WRF-LETKF、VDRAS、OSSE｜統計：ESA、k-means｜程式：Fortran、Python、MATLAB、NCL、Linux／HPC｜語言：中文、台語、英文'
              if zh else
              'Radar: TEAM-R, NCU C-POL, WISSDOM, TPTRS, Rakit | DA & modelling: WRF, EnKF, WRF-LETKF, VDRAS, OSSE | Statistics: ESA, k-means | '
              'Computing: Fortran, Python, MATLAB, NCL, Linux/HPC | Languages: Mandarin, Taiwanese, English')

    H = (dict(profile='簡介', interests='研究專長', edu='學歷與經歷', pubs=f'期刊論文（{S["published"]} 篇已發表，另 {S["review"]} 篇審查中）' + (f' · 被引用 {M.CIT["total"]} 次' if M.CIT.get('total') else ''),
              proj=f'研究計畫（{M.N_PROJ} 項）', field='觀測經驗', talks=f'受邀演講（{M.N_INV} 場）', teach='教學與學術服務', awards='獲獎', skills='技術')
         if zh else
         dict(profile='Profile', interests='Research Interests', edu='Education & Positions',
              pubs=(f'Journal Papers ({S["published"]} + {S["review"]} in review; {M.CIT["total"]} citations)' if M.CIT.get('total')
                    else f'Journal Papers ({S["published"]} published, {S["review"]} under review)'), proj=f'Research Projects ({M.N_PROJ})',
              field='Observation Experience', talks=f'Invited Talks ({M.N_INV})', teach='Teaching & Service', awards='Awards', skills='Skills'))

    def sec(title, body, cls=''):
        return f'<section class="{cls}"><h2>{e(title)}</h2>{body}</section>'

    # 順序與完整版一致：簡介 → 研究專長 → 學歷與經歷 → 期刊論文 → 教學與學術服務 → 觀測經驗 → 研究計畫 → 受邀演講 → 獲獎 → 技術
    main = sec(H['profile'], f'<p class="summary">{profile}</p>')
    flow = (sec(H['interests'], f'<ul class="chips">{chips}</ul>')
            + sec(H['edu'], f'<ol class="list side">{edu}</ol>')
            + sec(H['pubs'], f'<ol class="list pubs">{pubs}</ol>')
            + sec(H['teach'], f'<ol class="list side">{teach_html}</ol>')
            + sec(H['field'], f'<ol class="list side">{field_html}</ol>')
            + sec(H['proj'], f'<ol class="list side">{proj_html}</ol>')
            + sec(H['talks'], f'<ol class="list side">{talks_html}</ol>')
            + sec(H['awards'], f'<ol class="list side">{awards_html}</ol>')
            + sec(H['skills'], f'<p class="skills">{e(skills)}</p>'))
    side = ''

    fonts = ('"Noto Sans TC", "Noto Sans CJK TC", "Inter", Arial, sans-serif' if zh
             else '"Inter", "Noto Sans TC", "Noto Sans CJK TC", Arial, sans-serif')
    fs = '8.1pt' if zh else '7.75pt'
    return f'''<!doctype html><html lang="{T["html_lang"]}"><head><meta charset="utf-8"><title>{T["name"]} — CV (1 page)</title>
<style>
@page {{ size: A4; margin: 8mm 10mm 7mm 10mm; }}
* {{ box-sizing: border-box; }}
:root {{ --navy: #0b2545; --teal: #0f9b8e; --blue: #1f6fb2; --coral: #e0573a; --amber: #d98e04; --muted: #5b6878; --line: #dbe3ec; --soft: #f1f6f9; }}
body {{ font-family: {fonts}; color: #1a2433; font-size: {fs}; line-height: {'1.40' if zh else '1.32'}; margin: 0; }}
header {{ position: relative; padding: 9px 12px 8px; border: 1px solid var(--line); border-radius: 10px; background: linear-gradient(180deg, #f4f9fb, #fff); overflow: hidden; }}
header::before {{ content: ""; position: absolute; left: 0; right: 0; top: 0; height: 3.5px;
  background: linear-gradient(90deg, var(--blue), var(--teal) 35%, #3a9d5d 55%, var(--amber) 78%, var(--coral)); }}
.hrow {{ display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }}
h1 {{ margin: 0; font-size: 18pt; color: var(--navy); line-height: 1.1; }}
h1 small {{ font-size: 10pt; font-weight: 500; color: var(--muted); margin-left: 6px; }}
.role {{ margin: 0; font-weight: 700; color: var(--teal); font-size: 9pt; }}
.unit {{ margin: 1px 0 0; color: var(--muted); }}
.contact {{ display: flex; flex-wrap: wrap; gap: 0 14px; margin-top: 3px; font-size: 7.6pt; }}
.contact b {{ color: var(--teal); margin-right: 3px; }}
.metrics {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; margin: 7px 0 2px; }}
.m {{ border: 1px solid var(--line); border-top: 3px solid var(--teal); border-radius: 7px; padding: 3px 4px; text-align: center; }}
.m:nth-child(1) {{ border-top-color: var(--amber); }} .m:nth-child(2) {{ border-top-color: var(--coral); }} .m:nth-child(3) {{ border-top-color: var(--blue); }}
.m:nth-child(4) {{ border-top-color: var(--navy); }} .m:nth-child(5) {{ border-top-color: #3a9d5d; }}
.m b {{ display: block; font-size: 13pt; line-height: 1.1; color: var(--navy); }}
.m span {{ display: block; font-size: 7.4pt; font-weight: 700; }}
.m small {{ display: block; font-size: 6.6pt; color: var(--muted); white-space: nowrap; }}
.flow {{ columns: 2; column-gap: 16px; column-rule: 1px solid var(--line); margin-top: 2px; }} .flow section {{ break-inside: avoid-column; }} .flow section:first-child {{ margin-top: 0; }}
.cols {{ display: grid; grid-template-columns: minmax(0, 1.62fr) minmax(0, 1fr); gap: 14px; margin-top: 4px; }}
.cols > div:last-child {{ border-left: 1px solid var(--line); padding-left: 12px; }}
section {{ margin-top: 7px; }}
h2 {{ font-size: 8.8pt; text-transform: uppercase; letter-spacing: .6px; color: var(--navy); margin: 0 0 3px; padding-bottom: 2px; border-bottom: 1.3px solid var(--line); }}
.summary {{ margin: 0; text-align: justify; }}
.list {{ list-style: none; padding: 0; margin: 0; }}
.list li {{ display: grid; grid-template-columns: 54px 1fr; gap: 6px; margin-bottom: {'3px' if zh else '2.6px'}; }}
.list.side li {{ grid-template-columns: 50px 1fr; gap: 5px; }}
.yr {{ color: var(--teal); font-weight: 700; font-variant-numeric: tabular-nums; white-space: nowrap; font-size: .95em; }}
.pubs li {{ grid-template-columns: 30px 1fr; }}
.pub.first .yr {{ color: var(--coral); }}
.pt {{ font-weight: 600; }}
.cite {{ display: block; font-size: 6.4pt; font-weight: 600; color: var(--teal); white-space: nowrap; line-height: 1.2; }}
.citesum {{ margin: -1px 0 3px; font-size: .95em; font-weight: 600; color: var(--teal); }}
.muted {{ color: var(--muted); }}
.chips {{ list-style: none; padding: 0; margin: 0; display: flex; flex-wrap: wrap; gap: 3px; }}
.chips li {{ padding: 1px 7px; border-radius: 999px; font-size: 7.2pt; font-weight: 600; color: var(--c); background: color-mix(in srgb, var(--c) 10%, #fff); }}
.skills {{ margin: 0; font-size: 7.4pt; }}
</style></head><body>
<header>
  <div class="hrow"><h1>{T["name"]}<small>{T["name_sub"]}</small></h1><p class="role">{e(T["title"])}</p></div>
  <p class="unit">{e(T["unit"])}</p>
  <div class="contact">{contact}</div>
</header>
<div class="metrics">{metrics}</div>
{main}<div class="flow">{flow}</div>
</body></html>'''


for lang, fname in [('en', 'cv1.html'), ('zh', 'cv1_zh.html')]:
    out = os.path.join(M.ROOT, 'tools', fname)
    with open(out, 'w', encoding='utf-8') as f:
        f.write(build(lang))
    print('wrote', out)
