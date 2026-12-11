# Mega BBS

2000〜2001年に megabbs.com で動いていた 2ch 型掲示板 CGI「Mega BBS setpack」の保存・復活プロジェクトです。

- 最初のコミットは当時の配布物（setpack ver 1.69β1, 2001-04-04）を無改変で収録しています。
- 以降のコミットで、現行 Perl で動くための最小修正とセキュリティ補強を加えています。

## 動かし方

```sh
docker build -t megabbs docker
docker run -d -p 8080:80 -v "$PWD/www:/var/www/html/megabbs" megabbs
```

`http://localhost:8080/megabbs/kanri.cgi` を開き、初期パスワード `0000` で管理室に入ります。
**最初に「各種設定」でパスワードとパス（URL）を変更してください。**

## 補強内容（2026年）

- `www/guard.pl`: 全CGIの先頭で読み込み、ファイルパスに使う引数を英数字に限定（パストラバーサル・`open()` 経由のコマンド注入対策）、GET の HTML 特殊文字を拒否
- `docker/megabbs.conf`: 設定・ログ・書き込みホスト記録などのデータファイルへの Web アクセスを拒否
- 任意ファイルを `require` できた `check.cgi` を削除
- `search.cgi` の検索語の XSS を修正

2001年のコードです。インターネットに公開する場合は自己責任でお願いします。

## クレジットと利用条件

このソフトウェアは次のスクリプトをベースにしています。著作権はそれぞれの作者に帰属します。

- **Aska Board** — KENT WEB <https://www.kent-web.com/>
  - 本リポジトリは改造版の再配布です。KENT WEB の利用規定に従います: <https://www.kent-web.com/pubc/kitei.html>
  - 再配布規定: <https://www.kent-web.com/pubc/saihaifu.html>
  - 本改造版について KENT WEB へ問い合わせないでください。
- **2ch-Type BBS** — mono 氏（当時 http://around.tripod.co.jp/）
- **PaintBBS**（`PaintBBS1_43.jar`）— しぃちゃん氏（当時 http://www1.harenet.ne.jp/~shirato/）
- お絵描き画像保存部分は 藍珠氏の oekakibbs.cgi を参考
- Mega BBS 独自部分（kanri.cgi, delete.cgi, search.cgi, count.cgi, allremake.cgi, allview.cgi 及び各改造）— Copyright (C) megabbs.com 2000-2001

フリーソフトとして無保証で提供します。
