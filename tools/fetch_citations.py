#!/usr/bin/env python3
"""從 OpenAlex 抓每篇著作（有 DOI 者）的被引用次數，寫到 _data/citations.yml。

網站的著作列表會讀這個檔案，在每篇論文旁顯示「被引用 N 次」，並在著作頁上方顯示總引用數與 h-index。
GitHub Actions 每週自動執行一次（.github/workflows/update-citations.yml）；也可以手動執行：
    python3 tools/fetch_citations.py
OpenAlex 免費、不需要帳號。某篇抓不到時沿用上次的數字，不會把它歸零。
"""
import datetime
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBS = os.path.join(ROOT, '_data', 'publications.yml')
OUT = os.path.join(ROOT, '_data', 'citations.yml')
API = 'https://api.openalex.org/works/doi:'


def fetch(doi):
    url = API + urllib.parse.quote(doi.lower(), safe='/:.()_-')
    req = urllib.request.Request(url, headers={'User-Agent': 'academic-website-citations/1.0'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
            return int(d.get('cited_by_count') or 0), d.get('id', '')
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None, ''
            time.sleep(3 * (attempt + 1))
        except Exception:
            time.sleep(3 * (attempt + 1))
    return None, ''


def main():
    pubs = yaml.safe_load(open(PUBS, encoding='utf-8'))
    old = {}
    if os.path.exists(OUT):
        old = (yaml.safe_load(open(OUT, encoding='utf-8')) or {}).get('works', {}) or {}
    works = {}
    for p in pubs:
        doi = str(p.get('doi') or '').strip()
        if not doi:
            continue
        n, oid = fetch(doi)
        if n is None:
            if doi in old:
                works[doi] = old[doi]
                print(f'keep  {doi}: {old[doi]["count"]} (fetch failed)')
            else:
                print(f'skip  {doi}: not found')
            continue
        works[doi] = {'count': n, 'openalex': oid.replace('https://openalex.org/', '')}
        print(f'ok    {doi}: {n}')
        time.sleep(0.3)
    counts = sorted((w['count'] for w in works.values()), reverse=True)
    h = sum(1 for i, c in enumerate(counts, 1) if c >= i)
    data = {
        'source': 'OpenAlex',
        'updated': datetime.date.today().isoformat(),
        'total': sum(counts),
        'h_index': h,
        'works': works,
    }
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('# 由 tools/fetch_citations.py 自動產生（資料來源：OpenAlex），請勿手動修改。\n')
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)
    print(f'total {data["total"]}, h-index {h} -> {OUT}')
    if not works:
        sys.exit('no citation data fetched')


if __name__ == '__main__':
    main()
