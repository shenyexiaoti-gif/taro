#!/usr/bin/env python3
"""Muse（ブラウザ操作・下書き登録担当）への指示文を作る。

manifest.json の形式（記事ごとに1要素。Drive へ上げたあとの ID を入れる）
  [{"folder": "20261124_muse_copipe_level",     # note_drafts 配下のフォルダ名
    "folder_id": "...",                         # そのフォルダの Drive ID
    "thumb_id": "...",                          # thumbnail_1280x670.png の Drive ID
    "dir": "/path/to/local/out/20261124_..."},  # ローカルの note.md と title.txt がある場所
   ...]

  python make_muse_prompt.py --manifest manifest.json --parent-id <note_drafts の ID> \
      --date 2026-11-26 --out 00_Museへの指示文_引き継ぎ書_20261126.md
"""
import argparse, json, os, datetime as dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--parent-id", required=True)
    ap.add_argument("--date", default=str(dt.date.today()))
    ap.add_argument("--out", required=True)
    ap.add_argument("--creator", default="クラウド側 Claude（x-to-note スキル）")
    a = ap.parse_args()

    items = json.load(open(a.manifest, encoding="utf-8"))
    n = len(items)
    led, rep = [], []
    for i, it in enumerate(items, 1):
        title = open(os.path.join(it["dir"], "title.txt"), encoding="utf-8").read().strip()
        tags = open(os.path.join(it["dir"], "note.md"), encoding="utf-8").read().split("\n")[2].strip()
        led.append(
            f"### {i}. {it['folder']}\n"
            f"- フォルダ ID: `{it['folder_id']}`\n"
            f"- タイトル: `{title}`\n"
            f"- アイキャッチ: `thumbnail_1280x670.png` (ID: `{it['thumb_id']}`)\n"
            f"- 冒頭ハッシュタグ（15個）:\n  `{tags}`\n")
        rep.append(f"| {i} | {it['folder']} | PASS | PASS (1280x670) | PASS (15個) | https://editor.note.com/notes/.../edit/ |")

    text = f"""# Museへの指示文・引き継ぎ書：note記事 下書き登録（{a.date}版）

- 担当：Muse（ブラウザ操作・下書き登録担当エージェント）
- 作成：{a.date} / {a.creator}
- 状態：**制作完了・下書き登録待ち**
- 作業対象：Google ドライブ `outputs/note_drafts/`（フォルダ ID: `{a.parent_id}`）配下の次の{n}本

あなたは、note記事の「下書き登録」の担当です。
この引き継ぎ書に従い、次の{n}本の記事を、note の下書きに入れてください。**公開はしません**。

---

# 0. 絶対に守ること（最重要ルール）

1. **公開ボタンは絶対に押さない**。「下書き保存」までで止まります。
2. **本文の文字や数字を変えない**。直す必要を見つけたら、勝手に直さずに報告します。
3. **冒頭のハッシュタグ15個を必ず残す**。各記事の `note.md` の3行目にある15個（`#` で始まる15単語）をそのまま投入します。
4. **固定CTAは1字も変えない**。「最後までご覧いただきありがとうございました。」から末尾までのリンク・表記をそのまま維持します。
5. **確認していないことを「確認した」と書かない**。ブラウザ画面で実際に目視した結果（URLや状態）だけを報告します。
6. **1本ずつ順に進める**。まとめて同時に投入せず、1本完了ごとに下書き保存とURL取得を確認します。
7. **失敗したら、同じ操作を繰り返さずに止まり、状況を報告する**。
8. 材料（画像・原稿・タイトル）が見つからない場合は、勝手に代用せず止まって報告します。

---

# 1. 投入する材料（outputs/note_drafts/ 配下）

各記事フォルダの中に、次の3点が揃っています。

- **`title.txt`**：note のタイトル欄に入れるテキスト
- **`thumbnail_1280x670.png`**：アイキャッチ画像（note 推奨比率 1.91:1 / 1280×670 px 整形済み）
- **`note.md`**：note の本文原稿（1行目タイトル、**3行目にハッシュタグ15個**、5行目以降に対話本文と固定CTA）

---

# 2. 各記事の note 投入手順

1. note にログイン済みのブラウザで、新規記事作成画面（エディタ）を開く。
2. **タイトル欄**に、`title.txt` の文字列を入れる（または `note.md` 1行目の `# ` を除いた文字列）。
3. **アイキャッチ画像**に、`thumbnail_1280x670.png` をアップロードして設定する。
4. **本文欄**に、`note.md` の3行目以降を投入する。
   - **冒頭ハッシュタグの確認**：本文の1行目に、指定の15個のハッシュタグが入っていることを必ず確認する。
   - **小見出し（`## `）**：Markdown の `## ` は、note エディタの「大見出し」または「小見出し」ブロックに変換し、記号（`## `）が本文に残らないようにする。
   - **コードブロック（``` で囲んだ依頼文）**：note のコードブロックにする。囲み記号が本文に残らないようにする。
   - **太字・リンク**：会話本文内の太字は原則なし。末尾の固定CTAのリンク（オプチャ見出しリンク2箇所、Xアカウントのフォローリンク）が正常に設定されていることを確認する。
   - **URL単独行**：そのまま貼る（リンクカードになってよい）。
5. **「下書き保存」を実行する**（公開ボタンは絶対に押さない）。
6. 保存後に表示される **下書き URL**（`https://editor.note.com/notes/<id>/edit/` 等）を控える。

---

# 3. 記事一覧と冒頭ハッシュタグ15個の台帳（全{n}本）

{chr(10).join(led)}
---

# 4. 投入後の報告フォーマット

全{n}本の投入が完了したら、次の形式で報告してください。

```markdown
## note 下書き投入 完了報告

状態：全{n}本 下書き保存完了（公開なし）

| # | 記事名 | タイトル一致 | アイキャッチ確認 | 冒頭タグ15個確認 | 下書き保存URL |
|---|---|---|---|---|---|
{chr(10).join(rep)}
```

画面で見ていない項目は PASS と書かず、「未確認」と書いてください。
"""
    open(a.out, "w", encoding="utf-8").write(text)
    print(f"OK {a.out} ({n}本)")


if __name__ == "__main__":
    main()
