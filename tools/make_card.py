#!/usr/bin/env python3
"""產生雙面個人名片（9 × 5.4 cm，含 3 mm 出血）：tools/card/card.html → card.pdf / 預覽 PNG。
正面中文、背面英文；QR code 連到個人網站（中文版／英文版）。
執行：python3 tools/make_card.py && node tools/card_to_pdf.js
"""
import os
import segno

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tools', 'card')
os.makedirs(OUT, exist_ok=True)

import yaml
_cfg = yaml.safe_load(open(os.path.join(ROOT, '_config.yml'), encoding='utf-8'))
SITE = (str(_cfg.get('url', '')) + str(_cfg.get('baseurl') or '')).rstrip('/') + '/'
INFO = {
    'email': 'cyke812@g.ncu.edu.tw',
    'gmail': 'cyke812@gmail.com',
    'tel_zh': '03-4227151 #65505',
    'tel_en': '+886-3-4227151 #65505',
    'addr_zh': '320317 桃園市中壢區中大路 300 號 科學二館',
    'addr_en': 'Science Bldg. II, 300 Zhongda Rd., Zhongli Dist.,<br>Taoyuan City 320317, Taiwan',
    'web': SITE.replace('https://', '').rstrip('/'),
    'linkedin': 'linkedin.com/in/chieh-ying-ke',
    'orcid': '0000-0001-8232-6407',
}


def qr_svg(url):
    q = segno.make(url, error='m')
    svg = q.svg_inline(scale=1, border=0, dark='#0b2545', omitsize=True)
    return svg


RINGS = ('<svg class="rings" viewBox="0 0 100 100" aria-hidden="true">'
         '<circle cx="50" cy="50" r="48"/><circle cx="50" cy="50" r="34"/><circle cx="50" cy="50" r="20"/>'
         '<circle cx="50" cy="50" r="6"/><path d="M50 50 L88 22"/></svg>')

ICON = {
    'email': '<path d="M3 6h18v12H3z"/><path d="M3 7l9 6 9-6"/>',
    'gmail': '<path d="M3 6h18v12H3z"/><path d="M3 7l9 6 9-6"/>',
    'tel': '<path d="M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2z"/>',
    'addr': '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.3"/>',
    'web': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.7 5.6 3.7 9s-1.2 6.4-3.7 9c-2.5-2.6-3.7-5.6-3.7-9S9.5 5.6 12 3z"/>',
    'linkedin': '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10.5v6M8 7.5v.01M11.5 16.5v-6M11.5 13c0-1.6 1-2.6 2.4-2.6s2.1 1 2.1 2.6v3.5"/>',
    'orcid': '<circle cx="12" cy="12" r="9"/><path d="M9 10v6M9 7.5v.01M12.5 10h1.5a3 3 0 0 1 0 6h-1.5z"/>',
}


def row(k, label, val, cls=''):
    return (f'<div class="row{cls}"><svg viewBox="0 0 24 24">{ICON[k]}</svg>'
            f'<span class="lab">{label}</span><span class="val">{val}</span></div>')


def side(lang):
    zh = lang == 'zh'
    name = '<h1>柯緁盈<small>Chieh-Ying Ke</small></h1>' if zh else '<h1>Chieh-Ying Ke<small>柯緁盈</small></h1>'
    title = '博士後研究員' if zh else 'Postdoctoral Research Fellow'
    unit = ('國立中央大學 大氣科學學系<br>雷達氣象實驗室' if zh
            else 'Radar Meteorology Laboratory<br>Dept. of Atmospheric Sciences<br>National Central University (NCU), Taiwan')
    tag = ('雷達氣象 · 資料同化 · 豪雨預報' if zh
           else 'Radar Meteorology · Data Assimilation · Heavy-Rainfall Forecasting')
    rows = (row('tel', '電話' if zh else 'Tel', INFO['tel_zh' if zh else 'tel_en'])
            + row('web', '網站' if zh else 'Web', INFO['web'])
            + row('email', 'Email', INFO['email'])
            + row('linkedin', 'LinkedIn', INFO['linkedin'])
            + row('gmail', 'Email', INFO['gmail'])
            + row('orcid', 'ORCID', INFO['orcid'])
            + row('addr', '地址' if zh else 'Address', INFO['addr_zh' if zh else 'addr_en'], ' wide'))
    url = SITE if zh else SITE + 'en/'
    scan = '掃描看個人網站' if zh else 'Scan for website'
    return f'''<section class="card {lang}">
  <div class="bar"></div>{RINGS}
  <div class="top">
    <div class="who">{name}<p class="title">{title}</p><p class="unit">{unit}</p></div>
  </div>
  <p class="tag">{tag}</p>
  <div class="bottom">
    <div class="rows">{rows}</div>
    <figure class="qr">{qr_svg(url)}<figcaption>{scan}</figcaption></figure>
  </div>
</section>'''


CSS = '''
@page { size: 96mm 60mm; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: "Inter", "Noto Sans TC", "Noto Sans CJK TC", Arial, sans-serif; color: #1a2433; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
/* 96 × 60 mm = 9 × 5.4 cm 成品 + 每邊 3 mm 出血；內容留在 3 mm 安全邊界內 */
.card { position: relative; width: 96mm; height: 60mm; overflow: hidden; page-break-after: always;
  background: linear-gradient(160deg, #ffffff 0%, #f3f8fa 100%); padding: 8mm 8mm 6.6mm 9mm; }
.card:last-child { page-break-after: auto; }
.bar { position: absolute; left: 0; right: 0; top: 0; height: 5mm;
  background: linear-gradient(90deg, #1f6fb2, #0f9b8e 35%, #3a9d5d 55%, #d98e04 78%, #e0573a); }
.rings { position: absolute; right: -10mm; top: -6mm; width: 44mm; height: 44mm; fill: none; stroke: #0f9b8e; stroke-width: .8; opacity: .16; }
.rings path { stroke: #0b2545; stroke-width: 1.4; stroke-linecap: round; opacity: .9; }
h1 { margin: 0; font-size: 17pt; line-height: 1.1; color: #0b2545; letter-spacing: .3px; white-space: nowrap; }
h1 small { font-size: 8.5pt; font-weight: 500; color: #5b6878; margin-left: 2.2mm; letter-spacing: 0; }
.en h1 { font-size: 15.5pt; }
.title { margin: 1.2mm 0 0; font-size: 8.6pt; font-weight: 700; color: #0f9b8e; }
.unit { margin: .8mm 0 0; font-size: 7.2pt; line-height: 1.4; color: #33404f; }
.en .unit { font-size: 6.7pt; }
.tag { position: absolute; left: 9mm; right: 8mm; top: 30.6mm; margin: 0; font-size: 6.4pt; font-weight: 600; letter-spacing: .3px;
  color: #1f6fb2; padding-top: 1.2mm; border-top: .25mm solid #dbe3ec; }
.zh .tag { letter-spacing: 1px; }
.bottom { position: absolute; left: 9mm; right: 8mm; bottom: 6.6mm; display: flex; align-items: flex-end; justify-content: space-between; gap: 3mm; }
.rows { display: grid; grid-template-columns: auto auto; column-gap: 2.6mm; row-gap: .75mm; }
.en .rows { column-gap: 2mm; }
.en .row { font-size: 5.5pt; }
.row.wide { grid-column: 1 / -1; align-items: flex-start; }
.row.wide .val { line-height: 1.35; }
.row { display: flex; align-items: center; gap: 1.2mm; font-size: 6pt; white-space: nowrap; }
.row svg { width: 2.6mm; height: 2.6mm; fill: none; stroke: #0f9b8e; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; flex: none; }
.row .lab { display: none; }
.row .val { color: #1a2433; }
.qr { margin: 0; text-align: center; }
.qr svg { display: block; width: 13mm; height: 13mm; }
.qr figcaption { font-size: 4.8pt; color: #5b6878; margin-top: .6mm; white-space: nowrap; }
/* 裁切參考框（只出現在預覽頁，不印） */
'''


def main():
    html = f'<!doctype html><html><head><meta charset="utf-8"><title>Business card</title><style>{CSS}</style></head><body>{side("zh")}{side("en")}</body></html>'
    p = os.path.join(OUT, 'card.html')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(html)
    print('wrote', p)


if __name__ == '__main__':
    main()
