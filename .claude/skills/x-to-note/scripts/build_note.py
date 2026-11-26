#!/usr/bin/env python3
"""spec（対話の骨組み）と原稿から、note.md と title.txt を組み立てる。

spec の形式
  TITLE: タイトル
  TAGS: #a #b ... （ちょうど15個）
  BRIDGE: 固定CTAの直前に置く1行（原稿のブリッジ行があればそれを使う）
  BODY:
  （会話本文。次の差し込み記号が使える）
    {{P:n}}              原稿の n 番目（0始まり）のコードブロックを、そのまま差し込む
    {{R:n}}              原稿の n 番目の参考記事グループ（①タイトル行＋URL行の連続）を差し込む
    {{SLICE:開始正規表現::終了正規表現}}   開始行から終了行の手前までを原文のまま差し込む
    {{AFTER:開始正規表現::終了正規表現}}   開始行の次の行から終了行の手前までを差し込む

数字・URL・依頼文・一覧は、必ず差し込み記号で原稿から取る（手で打ち直さない）。
"""
import argparse, os, re, sys

NOTICE = "職場で起きやすい困りごとをもとに再構成した、会話形式のケースです。実際の職場の記録ではありません。"
CAST = ("## 登場人物\n\n"
        "太郎次長　AIを仕事で使い倒している管理職。田中に仕事のやり方を教える側。\n"
        "田中　太郎次長の部下。AIの新しい手順に、素朴な疑問を出す側。")


def read_lines(path):
    return open(path, encoding="utf-8").read().split("\n")


def codeblocks(path):
    t = open(path, encoding="utf-8").read()
    return [m.group(1).rstrip("\n") for m in re.finditer(r"^```[^\n]*\n(.*?)\n```", t, re.M | re.S)]


def idx(L, rx, start=0):
    for i in range(start, len(L)):
        if re.match(rx, L[i]):
            return i
    raise SystemExit(f"見つからない正規表現: {rx}")


def slice_between(L, s_rx, e_rx):
    s = idx(L, s_rx)
    e = idx(L, e_rx, s + 1)
    seg = L[s:e]
    while seg and not seg[-1].strip():
        seg.pop()
    return "\n".join(seg)


def slice_after(L, s_rx, e_rx):
    s = idx(L, s_rx) + 1
    e = idx(L, e_rx, s)
    seg = L[s:e]
    while seg and not seg[0].strip():
        seg.pop(0)
    while seg and not seg[-1].strip():
        seg.pop()
    return "\n".join(seg)


def refgroups(L):
    nb = [l for l in L if l.strip()]
    groups, cur, i = [], [], 0
    while i < len(nb):
        if re.match(r"^[①-⑩]", nb[i]) and i + 1 < len(nb) and nb[i + 1].startswith("http"):
            cur += [nb[i], nb[i + 1]]
            i += 2
        else:
            if cur:
                groups.append(cur)
                cur = []
            i += 1
    if cur:
        groups.append(cur)
    return ["\n".join(g) for g in groups]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--src", required=True, help="原稿の生ファイル（download_file_content で落としたもの）")
    ap.add_argument("--cta", required=True, help="assets/cta_block.md")
    ap.add_argument("--out", required=True, help="出力フォルダ（note.md と title.txt を書く）")
    a = ap.parse_args()

    spec = open(a.spec, encoding="utf-8").read()
    title = re.search(r"^TITLE: (.*)$", spec, re.M).group(1).strip()
    tags = re.search(r"^TAGS: (.*)$", spec, re.M).group(1).strip()
    bridge = re.search(r"^BRIDGE: (.*)$", spec, re.M).group(1).strip()
    body = spec.split("\nBODY:\n", 1)[1].rstrip("\n")
    if len(tags.split()) != 15 or len(set(tags.split())) != 15:
        sys.exit(f"ハッシュタグは重複なしでちょうど15個にする（現在 {len(tags.split())} 個）")

    L = read_lines(a.src)
    P, R = codeblocks(a.src), refgroups(L)

    def sub(rx, fn):
        nonlocal body
        body = re.sub(rx, fn, body)

    sub(r"\{\{P:(\d+)\}\}", lambda m: "```\n" + P[int(m.group(1))] + "\n```")
    sub(r"\{\{R:(\d+)\}\}", lambda m: R[int(m.group(1))])
    sub(r"\{\{SLICE:(.+?)::(.+?)\}\}", lambda m: slice_between(L, m.group(1), m.group(2)))
    sub(r"\{\{AFTER:(.+?)::(.+?)\}\}", lambda m: slice_after(L, m.group(1), m.group(2)))
    if "{{" in body:
        sys.exit("未解決の差し込み記号が残っている")

    cta = open(a.cta, encoding="utf-8").read().rstrip("\n")
    note = "\n\n".join([f"# {title}", tags, NOTICE, CAST, body, bridge, cta]) + "\n"
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "note.md"), "w", encoding="utf-8").write(note)
    open(os.path.join(a.out, "title.txt"), "w", encoding="utf-8").write(title)
    print(f"OK {a.out} note.md {len(note)}字 / コードブロック {len(P)} / 参考グループ {len(R)}")


if __name__ == "__main__":
    main()
