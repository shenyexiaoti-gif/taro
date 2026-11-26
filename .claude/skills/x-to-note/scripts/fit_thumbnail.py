#!/usr/bin/env python3
"""カバー画像を note 用 1280x670 に整える。AI生成はしない。

  python fit_thumbnail.py --in cover.png --out thumbnail_1280x670.png [--bottom sample|top]

- 縮小は縦横比を保つ。文字が切れないよう、切り取りはしない（足りない分は余白で補う）。
- 余白の色は、画像の端の色を取る（上の余白は上端、下の余白は下端、左右は左端・右端）。
  下端に帯がある画像は、既定（sample）なら帯の色が下の余白へ延びる。
  帯を浮かせたいときは --bottom top（下の余白も上端の色）。
- すでに 1280x670 ならコピーするだけ。
"""
import argparse, shutil
from PIL import Image

W, H = 1280, 670


def avg(img, box):
    return img.crop(box).convert("RGB").resize((1, 1), Image.LANCZOS).getpixel((0, 0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--bottom", choices=["sample", "top"], default="sample")
    a = ap.parse_args()

    im = Image.open(a.src).convert("RGB")
    if im.size == (W, H):
        shutil.copy(a.src, a.out)
        print("already 1280x670")
        return
    w, h = im.size
    sc = min(W / w, H / h)
    nw, nh = round(w * sc), round(h * sc)
    r = im.resize((nw, nh), Image.LANCZOS)
    left, top = (W - nw) // 2, (H - nh) // 2
    right, bot = W - nw - left, H - nh - top
    c_top = avg(r, (0, 0, nw, 3))
    c_bot = c_top if a.bottom == "top" else avg(r, (0, nh - 3, nw, nh))
    c_left, c_right = avg(r, (0, 0, 3, nh)), avg(r, (nw - 3, 0, nw, nh))
    canvas = Image.new("RGB", (W, H), c_top)
    if top:
        canvas.paste(Image.new("RGB", (W, top), c_top), (0, 0))
    if bot:
        canvas.paste(Image.new("RGB", (W, bot), c_bot), (0, top + nh))
    if left:
        canvas.paste(Image.new("RGB", (left, nh), c_left), (0, top))
    if right:
        canvas.paste(Image.new("RGB", (right, nh), c_right), (left + nw, top))
    canvas.paste(r, (left, top))
    canvas.save(a.out)
    print(f"{w}x{h} -> {nw}x{nh} on {W}x{H} (pad top {top} bottom {bot} left {left} right {right})")


if __name__ == "__main__":
    main()
