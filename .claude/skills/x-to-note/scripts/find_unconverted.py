#!/usr/bin/env python3
"""X記事のうち、note下書き素材が未作成のものを洗い出す。

入力
  --articles  x_articles の一覧 JSON（Drive の search_files 結果の files 配列、または
              [{"name":..., "id":..., "createdTime":...}] の配列）
  --drafts    note_drafts 直下のフォルダ名一覧 JSON（["20261119_...", ...] か files 配列）
  --days      対象期間（既定 7）
  --today     基準日 YYYY-MM-DD（既定は今日）

出力（標準出力に JSON）
  candidates : 未変換の記事（記事ごとに最新版 1 本）
  held       : 変換せず保留にした記事と理由（【要確認】が残る等は呼び出し側で原稿を見て追加判定する）
  converted  : 変換済みと判定した記事
"""
import argparse, datetime as dt, json, re, sys

def load(path):
    raw = open(path, encoding="utf-8").read()
    try:
        d = json.loads(raw)
    except ValueError:  # JSON でなければ 1行1フォルダ名のテキストとして読む
        return [l.strip() for l in raw.splitlines() if l.strip()]
    if isinstance(d, dict) and "files" in d:
        d = d["files"]
    return d

def base_key(name):
    """20261124_copilot_excel_teikei_10sen_v2.md -> 20261124_copilot_excel_teikei_10sen"""
    n = re.sub(r"\.md$", "", name)
    n = re.sub(r"_v\d+$", "", n)
    return n

def ver(name):
    m = re.search(r"_v(\d+)\.md$", name)
    return int(m.group(1)) if m else 0

def name_date(name):
    m = re.match(r"(\d{8})_", name)
    if not m:
        return None
    try:
        return dt.datetime.strptime(m.group(1), "%Y%m%d").date()
    except ValueError:
        return None

def theme(key):
    """日付を除いたテーマ部分（日付が1日ずれても同じ記事と見なすため）"""
    return re.sub(r"^\d{8}_", "", key)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--articles", required=True)
    ap.add_argument("--drafts", required=True)
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--today", default=None)
    a = ap.parse_args()

    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    since = today - dt.timedelta(days=a.days)

    arts = [x for x in load(a.articles) if str(x.get("name", x.get("title", ""))).endswith(".md")]
    drafts = load(a.drafts)
    draft_names = [d if isinstance(d, str) else d.get("title", d.get("name")) for d in drafts]
    draft_themes = {theme(n) for n in draft_names if n}
    draft_keys = set(draft_names)

    best = {}
    for x in arts:
        name = x.get("name") or x.get("title")
        key = base_key(name)
        cur = best.get(key)
        if cur is None or ver(name) > ver(cur["name"]):
            best[key] = {"name": name, "id": x.get("id"), "createdTime": x.get("createdTime"), "key": key}

    candidates, converted, out_of_range = [], [], []
    for key, x in sorted(best.items(), reverse=True):
        d = name_date(key)
        created = None
        if x.get("createdTime"):
            created = dt.datetime.fromisoformat(x["createdTime"].replace("Z", "+00:00")).date()
        ref = max([v for v in (d, created) if v] or [None]) if (d or created) else None
        if ref is None or ref < since:
            out_of_range.append(x["name"]); continue
        if key in draft_keys or theme(key) in draft_themes:
            converted.append(x["name"])
        else:
            candidates.append(x)

    json.dump({"since": str(since), "today": str(today), "candidates": candidates,
               "converted": converted, "out_of_range_count": len(out_of_range),
               "held": []}, sys.stdout, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
