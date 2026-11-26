#!/usr/bin/env python3
"""note.md の機械検査。致命（NG）が1つでもあれば終了コード1。

  python check_note.py --dir <記事フォルダ> --src <原稿> --cta ../assets/cta_block.md [--thumb thumbnail_1280x670.png]
"""
import argparse, os, re, sys

KANSAI = re.compile(r"(や。|や」|やで|やない|ええ|せや|そういうこっちゃ|あかん|ほんま|ちゃう|とる[。」]|おる|んや|かん[。」]|けん[。」]|おらん|やろ|入れん|任せん|組まん|消えん|覚えんでええ)")
NUM = re.compile(r"[0-9０-９][0-9,.０-９％%]*(?:ドル|円|時間|カ月|か月|個|本|件|つ|日|月|年|分|行|列|層|社|名|人|枚|冊|ページ)?|[A-Za-z][A-Za-z0-9.\-_/@]{2,}")
UNIT = r"(ドル|円|時間|カ月|か月|個|本|件|つ|日|月|年|分|行|列|層|社|名|人|枚|冊|ページ)$"
BANNED = ["主任", "32歳", "入社", "あんた", "AIライター", "いかがでしたか"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--cta", required=True)
    ap.add_argument("--thumb", default=None)
    a = ap.parse_args()

    note = open(os.path.join(a.dir, "note.md"), encoding="utf-8").read()
    title = open(os.path.join(a.dir, "title.txt"), encoding="utf-8").read().strip()
    src = open(a.src, encoding="utf-8").read()
    cta = open(a.cta, encoding="utf-8").read().rstrip("\n")
    ng, warn = [], []

    lines = note.split("\n")
    if lines[0] != f"# {title}":
        ng.append("1行目が title.txt と一致しない")
    tags = lines[2].split()
    if len(tags) != 15 or len(set(tags)) != 15 or not all(t.startswith("#") for t in tags):
        ng.append(f"3行目のハッシュタグが15個（重複なし）ではない: {len(tags)}個")
    for ch in "？──：":
        if ch in title:
            ng.append(f"タイトルに {ch}")
    if not note.rstrip("\n").endswith(cta):
        ng.append("末尾が固定CTA（assets/cta_block.md）と一字一句一致しない")
    head = note[: note.rfind("最後までご覧いただきありがとうございました。")]
    if "**" in head:
        ng.append("本文に太字（**）")
    body = re.sub(r"```.*?```", "", head, flags=re.S)
    outside = re.sub(r"「[^」]*」", "", body)
    for ch in ["？", "──", "："]:
        for ln in outside.split("\n"):
            if ch in ln and not ln.startswith("http"):
                ng.append(f"{ch} が「」の外にある: {ln[:40]}")
                break
    for w in BANNED:
        if w in head:
            ng.append(f"禁止語 {w}")

    # 数字・英字語が原稿に無い（創作の疑い）
    base = "\n".join(lines[3:]).split("最後までご覧いただきありがとうございました。")[0]
    miss = sorted({t for t in NUM.findall(base) if t not in src and re.sub(UNIT, "", t) not in src})
    if miss:
        warn.append("原稿に無い数字・英字語（意図した変更か確認）: " + " / ".join(miss))

    tl = [l for l in head.split("\n") if l.startswith("太郎「")]
    k = [l for l in tl if KANSAI.search(l)]
    ratio = len(k) / max(1, len(tl))
    if not 0.10 <= ratio <= 0.30:
        warn.append(f"関西弁の比率が約2割から外れている: {ratio:.0%}（{len(k)}/{len(tl)}、概算）")
    if len([l for l in head.split("\n") if l.startswith("田中「")]) < 3:
        warn.append("田中のセリフが少ない")
    if note.count("私が思うに") != 1:
        warn.append(f"自己紹介の1行（「…私が思うに」）が {note.count('私が思うに')} 回（1回が規定）")

    if a.thumb:
        try:
            from PIL import Image
            sz = Image.open(os.path.join(a.dir, a.thumb)).size
            if sz != (1280, 670):
                ng.append(f"サムネが 1280x670 ではない: {sz}")
        except Exception as e:  # noqa
            ng.append(f"サムネを開けない: {e}")

    print(f"[{os.path.basename(a.dir.rstrip('/'))}] 太郎{len(tl)} 関西{len(k)}({ratio:.0%}) 字数{len(note)}")
    for m in ng:
        print("  NG  ", m)
    for m in warn:
        print("  WARN", m)
    if not ng and not warn:
        print("  OK")
    sys.exit(1 if ng else 0)


if __name__ == "__main__":
    main()
