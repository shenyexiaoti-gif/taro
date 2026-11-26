---
name: x-to-note
description: 「X記事をnoteにして」と言われたら即発動。直近7日のX記事のうち、note下書き素材が未作成のものをDriveで探し、太郎次長と田中の対話形式に変換し、サムネを1280×670に直し、Driveの note_drafts へ保存して、Museに下書きさせる指示文まで作って提出する。「note変換」「note用に」「noteの下書き素材」「未変換のX記事」「Museに下書き」などの指示でも使う。公開と下書き投入はしない（下書き投入はMuseの仕事）。
---

# X記事 → note 下書き素材 一気通貫スキル

トリガーは「X記事をnoteにして」。次の6工程を最後まで通す。途中で止めてよいのは、変換対象が0本のときと、原稿に【要確認】が残るなど判断が要るときだけ。

作業フォルダは、セッションのスクラッチパッド直下に `x2note/`（`src/` `spec/` `out/` `thumbs/`）を作る。スクリプトは `scripts/`、ルールは `references/rules.md`、固定CTAは `assets/cta_block.md`。

## 工程1　検索（未変換の記事を洗い出す）

1. 期間は直近7日（ユーザーが日数を言えばそれに従う）。基準日は今日。
2. Drive から2つを取る。どちらも `search_files` で `parentId = '<ID>'`、`excludeContentSnippets: true`、`pageSize: 100`。
   - X記事の正本 `outputs/x_articles/`（2026-11-26 時点のID `1UusJYwoCrOC187aun2R719PYL6c-h_Cs`。同名フォルダが複数あるので、直近の記事ファイルが入っているものを選ぶ）
   - note下書き素材 `outputs/note_drafts/`（ID `1CurGo5Ckea7NtkP9DvOgGp9cgIpbTKvg`）の直下のフォルダ名
3. 結果が大きいときはファイルに保存されるので、それを `--articles` `--drafts` に渡す。

   ```bash
   python3 -I scripts/find_unconverted.py --articles articles.json --drafts drafts.json --days 7
   ```

   記事ごとに最新版（`_v2` が `_v1` に勝つ）を1本選び、日付を除いたテーマ名で note_drafts のフォルダと突き合わせる。
4. 候補ごとに原稿の冒頭と末尾を読み、次のものは**変換せず保留**にして報告に書く。
   - 【要確認】【仮】、「公開できない」「未実施」の注記が残っている
   - 週次の棚卸しなど、単発のX記事ではないもの（迷ったらユーザーに聞く）
5. 候補が0本なら、「未変換なし」と、見た期間・件数だけ報告して終わる。

## 工程2　原稿を確定して取得する

- 原稿は **`download_file_content`**（生ファイル）で落とす。`read_file_content` は絵文字を壊す。落ちたファイルを `src/<記事名>.md` にコピーする。
- 原稿に「タイトル案（確定したらこのブロックごと削除）」や【仮】のタイトルがある場合は、確定版を Typefully 引き継ぎ側（`outputs/typefully_handoff/<記事名>/` の `post_ready.md` と `title.txt`）から取る。本文は同じで、タイトルだけが違う。
- 原稿にタイトルが無い場合は、サムネの文言と冒頭からタイトルを作り、作ったと報告する。

## 工程3　変換する

1. `references/rules.md` を読む。登場人物の決定事項、関西弁の2割、禁止事項、自己紹介の1行、差し込みの方針が書いてある。
2. 記事ごとに spec（`spec/<記事名>.txt`）を書く。形式と見本は `references/example_spec.txt`。会話の骨組みは自分で書き、依頼文・一覧・参考記事は差し込み記号で原稿から取る。
3. 組み立てる。

   ```bash
   python3 -I scripts/build_note.py --spec spec/X.txt --src src/X.md --cta assets/cta_block.md --out out/<記事名>
   ```

4. 検査する。NG は直す。WARN は理由を判断して、直すか報告に書く。

   ```bash
   python3 -I scripts/check_note.py --dir out/<記事名> --src src/X.md --cta assets/cta_block.md
   ```

5. 仕上げの関所（masking-guard、thumbnail-title-hook-check、x-article-check）が使える環境なら通す。通していなければ、報告に「未実施」と書く。

## 工程4　サムネを直す

1. カバーを探す。Typefully 引き継ぎの `assets/cover.png`、`cover_logo_v1.png`、記事フォルダ内の `*thumb*.png`。無ければ公式ロゴを白地に置いた既存サムネを流用する。
2. 整える。

   ```bash
   python3 -I scripts/fit_thumbnail.py --in cover.png --out out/<記事名>/thumbnail_1280x670.png
   ```

   下端に帯があるカバーは既定で帯が延びる。浮かせたいときは `--bottom top`。
3. **必ず画像を目で見て確認する**（Read で開く）。文字が切れていないか、余白が不自然でないか。
4. `check_note.py --thumb thumbnail_1280x670.png` で 1280×670 を確かめる。

## 工程5　Driveへ提出する

1. `note_drafts` の下に記事ごとのフォルダを `create_file`（`contentMimeType: application/vnd.google-apps.folder`）で作る。
2. 各フォルダに `note.md`（`text/markdown`）、`title.txt`（`text/plain`）、`thumbnail_1280x670.png`（`image/png`）を `create_file` で入れる。`disableConversionToGoogleType: true`、`base64Content` は `sha256:<ハッシュ>:<絶対パス>` の形のファイル参照で渡す（本文を打ち直さない）。
3. 返ってきた `fileSize` が手元のサイズと一致するか確かめる。
4. サムネの Drive ID は、`title = 'thumbnail_1280x670.png' and createdTime > '<今回の開始時刻>'` で検索すると、`id`（サムネ）と `parentId`（記事フォルダ）の組で取れる。ID は手で写すので、写したあと `get_file_metadata` で `title` と `parentId` が合っているかを確かめる。
5. `manifest.json`（形式は `scripts/make_muse_prompt.py` の冒頭）を作り、Museへの指示文を作る。

   ```bash
   python3 -I scripts/make_muse_prompt.py --manifest manifest.json --parent-id <note_draftsのID> \
       --date <今日> --out out/00_Museへの指示文_引き継ぎ書_<YYYYMMDD>.md
   ```

6. 指示文も `note_drafts` 直下に `create_file` で入れる（既存の `00_Museへの指示文_引き継ぎ書.md` は上書きしない。日付つきの名前にする）。

## 工程6　報告する（提出）

ユーザーへの最終報告に入れるもの。
- 変換した記事の一覧（フォルダのリンク）と、Museへの指示文のリンク
- 変換せず保留にした記事と理由
- 要確認点（作ったタイトル、サムネの流用、元記事の不整合、WARN の判断）
- 検査したことと、していないこと（関所を通したか、note の画面での確認は未実施、など）

状態は「制作完了・Muse下書き投入待ち」と書く。「下書き投入済み」「公開済み」とは書かない。note には触らない。

## やってはいけないこと

- noteへの下書き投入、公開（Museの仕事。このスキルは指示文を渡すところまで）
- 原稿に無い事実・数字の追加、依頼文・URL・固定CTAの打ち直し
- 確認していないことを「確認した」と書くこと
- note下書きの既存フォルダの上書き（同名フォルダがあれば、その記事は変換済みとして扱う）
