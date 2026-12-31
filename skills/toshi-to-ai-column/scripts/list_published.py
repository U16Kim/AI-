#!/usr/bin/env python3
"""誰が：Claude／ユーザー　どこで：ネットに出られるPC・環境　何を：note の既刊APIから「都市とAI」の記事を一覧化し、次回番号の候補を出す
使い方：python3 list_published.py [--user kmru1] [--records 投稿記録.md]
注意：WebFetch は note API を取得できない（robots）。この環境から直接取れない場合は、PC側で実行する。
"""
import argparse, json, re, sys, urllib.request

def fetch(user, page):
    url = f"https://note.com/api/v2/creators/{user}/contents?kind=note&page={page}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["data"]

def episode_no(title):
    m = re.search(r"第\s*([0-9０-９]+)\s*話", title)
    return int(m.group(1).translate(str.maketrans("０１２３４５６７８９", "0123456789"))) if m else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default="kmru1")
    ap.add_argument("--records", help="投稿記録.md のパス（下書き保存済みの最大回番号を加味する）")
    a = ap.parse_args()
    rows = []
    complete = False
    for page in range(1, 21):  # 上限20ページ
        d = fetch(a.user, page)
        for c in d.get("contents", []):
            if "都市とAI" in c.get("name", ""):
                rows.append((episode_no(c["name"]), c["name"], c.get("key"), c.get("publishAt")))
        if d.get("isLastPage"):
            complete = True
            break
    for no, name, key, at in sorted(rows, key=lambda r: (r[0] is None, r[0] or 0)):
        print(f"{no}\t{name}\thttps://note.com/{a.user}/n/{key}\t{at}")
    nums = [r[0] for r in rows if r[0] is not None]
    if a.records:
        try:
            for line in open(a.records, encoding="utf-8"):
                if "下書き保存済み" in line:
                    n = episode_no(line)
                    if n: nums.append(n)
        except OSError as e:
            print(f"# 投稿記録を読めない: {e}", file=sys.stderr)
    if not complete:
        print("# 警告: 20ページの上限に達しても最終ページに届かず、既刊の一覧は不完全。次回番号は出さない。上限を上げるか、ブラウザで確認すること")
        sys.exit(2)
    print(f"# 次回番号の候補: {max(nums) + 1 if nums else 'TODO(既刊なし。確認)'}")
    print("# 回番号が取れない記事（番外編等）は TODO T4 を確認")

if __name__ == "__main__":
    main()
