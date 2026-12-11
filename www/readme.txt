## Mega BBS setpack ver 1.69β1
## 2001/04/04
## Copyright(C) megabbs.com 2000-2001
## nihen@megabbs.com
## http://www.megabbs.com/megabbs/index.html


###########＜はじめに＞##################
このスクリプトは
kent-web（http://www.kent-web.com/）
さんのAska Boardをベースに
monoさん（http://around.tripod.co.jp/）
が、開発された2ch-Type BBS をさらにベースに開発したスクリプトです
著作権なども上記の方たちにも帰しているらしいので
上記のサイトをよくごらんになった上でお使いください。
ちなみに具体的に一つ一つのスクリプトの参考スクリプトを記しておきます。

●megabbs.cgi（Aska Board&2ch-Type BBS)
●readres.cgi（2ch-Type BBS)
●readtitle.cgi（2ch-Type BBS)
●readnextpage.cgi（2ch-Type BBS)
●new.cgi（2ch-Type BBS)
●oekakimega.cgi（oekakibbs)
●kanri.cgi（original)
●delete.cgi（original)
●search.cgi（original)
●count.cgi（original)
●allremake.cgi（original)
●allview.cgi（original)


さらにver1.5よりお絵描き掲示板対応となりました。
お絵描き掲示板のアプレット(PaintBBS1_33.jar)
はしぃちゃん様(http://www1.harenet.ne.jp/~shirato/)
のお絵かきしぃ掲示板PaintBBSよりいただきました。
さらには画像保存CGIは藍珠様(http://www.ax.sakura.ne.jp/~aotama/)の
oekakibbs.cgiを参考にさせていただきました。


#################＜設置方法＞################
まずはcgiの全部のファイルの先頭のperlのパスを環境に合わせて書き換えます。

そして設置です。
設置は下記のように設置してください
[数字]←数字はパーミッションです
hogehogeフォルダは適当に名前付けていれてくださいってことです。
  public_html / index.html (トップページ)
      |
      +-- hogehoge [777] / megabbs.cgi [755]
                           readres.cgi [755]
                           readtitle.cgi [755]
                           readnextpage.cgi [755]
                           new.cgi [755]
                           delete.cgi [755]
                           search.cgi [755]
                           kanri.cgi [755]
                           oekakimega.cgi[755]
                           count.cgi[755]
                           allremake.cgi[755]
                           allview.cgi[755]
                           boardmenu.txt[666]
                           jcode.pl [644]
                           ranking.gif[644][バイナリ]
                           PaintBBS1_38.jar[644][バイナリ]

                        PaintBBS1_38.jarはCGIのおくフォルダとhtmlの置くフォルダが違う場合
                        htmlを置くフォルダに入れましょう。

そしてkanri.cgiに直接アクセスしましょう初期パスワードは"0000"です
自動的に"board","lock","del","cap","dellist","count"のフォルダが作られます
////（重要）そしてまずはじめに必ず各種設定にいき設定を変えてください。（重要）/////
特にパス関係とパスワードはかならず変えてください。
まぁあとはがんばってください。（だいたい感覚でわかると思います）

imode版のアドレスはたとえばlobbyという板だとlobby/i/index.htmlです

#####################＜バージョンアップ方法＞###################
☆1.6x→1.69x
cgiのすべてを差し替える.
paintbbsも差し替える。（前のやつは消す。
＜ここからhtmlおくフォルダとcgiおくフォルダが違う人だけ＞
各種ツールにいきバージョンアップをする。
この時ログのバックアップを取っておくことを推奨します。
＜ここまで＞
全部の板のallreloadする。
終わり。
#####################＜更新履歴＞###################
2001/04/04 setpack ver 1.69β1
	paintbbsが1.43に
	ログの置き場をhtmlのフォルダのほうにした。
	のでhtmlおくフォルダとcgiおくフォルダが違った人は各種ツールで専用バージョンアッップが必要。
	他イロイロ。
	今回はβバージョンです。
	正式な1.69バージョンは
	頑強バージョン（バグつぶしバージョン）にする
	つもりなのでバグレポートよろしくおねがいします。
	(βって環境依存文字ですか？)

2001/03/13 setpack ver 1.68
	paintbbsが1.4に（さしかえてね♪）
	時刻の修正が管理室から可能に。
	locationヘッダーがうまく動いていなかった人のためにMETAタグ吐き出しもサポート

2001/02/24 setpack ver 1.67
	paintbbsが1.38に（さしかえてね♪）
	ヘッドライン追加！
	
2001/02/16 setpack ver 1.66
	告知無しレス削除、削除人権限管理ができるよーに。

2001/02/04 setpack ver 1.65
	i-modeからスレ立てができるよーに。
	ほか細かなバグ修正

2001/02/01 setpack ver 1.64s
	http://www.japu.org/sa/
	こちらのサイトで指摘されたセキュリティーホールの修正。
	Paintbbsのバージョンアップ1.35に。

2001/01/26 setpack ver 1.64r
	allremalke.cgiのバグフィックスのみ

2001/01/26 setpack ver 1.64
	バグフィックスいろいろ。
	PAINTBBSのバージョンアップ1.34に

2001/01/16 setpack ver 1.63
	allview.cgiを追加。

2001/01/15 setpack ver 1.62
	i-mode用のホームのアドレスの指定が可能に。
	あと板メニューを表示するかどうかを設定可能に。

2001/01/12 setpack ver 1.61
	パスワードの暗号化をしてもしなくてもいいように。
	「名無しさん板」と「名無しさんダメ板（固定板）」を作れるようにした。
	他こまかなバグ修正

2001/01/09 setpack ver 1.60
	めちゃくちゃいっぱい修正。
	imodeに対応

2000/12/11 setpack ver 1.56
	ログ移転が機能していなかったのを急遽修正
	他、細かなバグ修正

2000/12/11 setpack ver 1.55
	PaintBBSが2.0に。
	allremake.cgiの付加。管理室の各種ツールからつかえます。
	他よくわかんないぐらいバグフィックス

2000/12/01 setpack ver 1.51
	板別ランキングあたりをデザイン変更

2000/11/30 setpack ver 1.5
	お絵描き掲示板対応に。
	板別Rankingを作ったranking.gifは自由に変えてください。
	その他覚えてないバグ修正多数

2000/11/20 setpack ver 1.44
	new.cgiからの書き込みのデフォルトを飛ばない設定にした

2000/11/17 setpack ver 1.43
	config.datの仕様変更（改行制限関係の追加）
	>>レス指定の不都合解消
	readres.cgiから削除できなかったのを修正
	板ごとのレス数、スレ数のカウントをするようにした。
	なんとなく環境変数を見るenv.cgiを入れといた。
	ご自由にお使いください。（笑
	おまけの占い汎用スクリプトも入れました。
	なんかおまけが盛りだくさんになってしまったな、、、(^_^;

2000/11/14 setpack ver 1.41
	config.datの仕様変更（cgiディレクトリーへの相対パスをなくした）
	バージョンアップした場合は必ず管理室の各種設定にいき、パス関係を再設定しなおしましょう。

2000/11/13 setpack ver 1.4
	config.dat,config.cgiを配布セットからは削除
	config.datにまとめ、管理室に最初にアクセスすると自動でつくられるようになった。
	クッキー関係の修正
	削除リストからの復活
	ほか多数修正

2000/11/08 setpack ver 1.31
	index.htmlとreadnextpage.cgiとnew.cgiのbodyタグがそのまま管理室で設定可能に。
	板ごとの設定のところで背景画像を無くしたい場合は半角スペースを入れよう。
	その他こまかなバグつぶし
	all.cgi(+0.1)

2000/11/07 setpack ver 1.3
	kanri.cgiにて削除済みリストが見られるようになった。それに伴って
	システムフォルダに"dellist"が加わった。(1.2→1.3)
	削除リストにdelete.cgiを対応させた(1.2→1.21)
	megabbs.cgiのレス指定機能(>>1)が壊れていたのを直した。(1.2→1.21)
	過去ログメニューのbodyタグも管理室から設定可能にreadtitle.cgi(1.2→1.21)

2000/11/06 setpack ver 1.2
	config.cgiの設定項目を減らし、新たにconfig.batというファイルを作り
	その中に設定を入れ、kanri.cgiから設定可能にした。（すべてのCGIをそれに対応させた。）
	さらに設定できる項目もいくつか増やした。
	error表示を一応独自のにした。
	ロックの仕方も微妙に変えた。
	all.cgi(1.**→1.2)

2000/11/06 setpack ver 1.11(未公開)
	kanri.cgiのログ移転で移転元にのこるメッセージを決められるようにした(1.01→1.1)
	delete.cgiのスレッド移転＆スレッド飛ばしでスレッドタイトルを残す設定を可能にした。(1.01→1.1)
	
2000/11/05 setpack ver 1.1 
	megabbs.cgiでの細かなバグ修正＆config.cgiでindex.htmlに削除の
	チェックボックスを付けるかどうかを設定できるようにした。(1.01→1.1)
	kanri.cgiのバグ修正(1.01→1.02)
	search.cgiのバグ修正(1.01→1.02)
	readres.cgiのbodyタグをconfig.cgiで設定可能に(1.01→1.02)
	
2000/11/03 setpack ver 1.01 
	すべてのcgiのデコード部分を変更＆最適化。(1.0→1.01)(thanks 2ch@perl)
	boardmenu.txtがboardmenu.cgiだったのを修正

2000/11/01 setpack ver 1.0 
	公開

#####################＜今後の予定＞###################
ネタ切れだ。