#!/usr/bin/perl
#↑サーバーの設定に合わせてね

#等幅でみてちょ（笑 (重要)
#デザイン崩れてても文句いわないでね(^_^;)
##############################################################
#                                                            #
#                oekakimega.cgi ver1.69β1 by chiba             #
#                     <お絵かき掲示板部分>                   #
#                                                            #
##############################################################

$cgi="oekakimega.cgi";
$ver="1.69β1";

######クレジット##################################################
# <ベース>                                                       #
# お絵描きBBSサーバ                                              #
#		Home：http://www.ax.sakura.ne.jp/~aotama/        #
#　		E-Mail：aotama@ax.sakura.ne.jp                   #
#                                                                #
# Oekaki shi-BBS PaintBBS                                        #
#		Home: http://www1.harenet.ne.jp/~shirato/        #
#		Mail: shirato@po.harenet.ne.jp                   #
##################################################################


###########目次###########
#(01)目次
#(02)メインルーチン                                     (本筋)
#(03)フォームのデコード                                 (&decode)
#(04)お絵かきアプレット                                 (&oekaki)
#(05)お絵かき保存                                       (&save)
#(06)コメント                                           (&coment)
#(07)クッキーの取得                                     (&get_cookie)
#(08)エラー処理                                         (&error)


##################################################
#############☆(02)メインルーチン☆###############
##################################################
#config.cgiの読み込み。
open(CONF,"./config.cgi")|| &error("config.cgiが開けません","no");
@conf=<CONF>;
close(CONF);
foreach(@conf){tr/\x0D\x0A//d;}
($sitename,$subtitle,$nanashiname,$delmessage,$resusuu,$suresuu,$menusuu,$sureseigen,$hostrec,$wrescheck,$trescheck,$new,$lockkey,$delcheck,$mailing,$mailto,$sendmail,$ng,$ngword,$namecolor,$capcolor,$sagecolor,$titlecolor,$body,$rogo,$table,$table2,$table3,$table4,$table6,$readresbody,$koukoku,$readtitlebody,$itenmessage,$pass,$htmlpath,$htmlzpath,$cgizpath,$kaigyouseigen,$shouryakuseigen,$countzpath,$rogosita,$version,$imode,$ranking,$ipath,$head,$headsuu,$headbody,$headtable,$jst,$meta)=@conf;
$|=1;


&decode;
if($FORM{mode} eq "oekaki"){&oekaki;}
elsif($FORM{mode} eq "coment"){&coment;}
elsif($FORM{mode} eq ""){&save;}

exit;

##################################################
################☆(03)デコード☆##################
##################################################
sub decode {
$buffer = $ENV{'QUERY_STRING'};
@pairs = split(/&/,$buffer);
foreach $pair (@pairs) {
($name, $value) = split(/=/, $pair);
$value =~ tr/+/ /;
$value =~ s/%([a-fA-F0-9][a-fA-F0-9])/pack('H2',$1)/eg;
$FORM{$name} = $value;
}
unless($FORM{board}){
read(STDIN, $buffer, $ENV{'CONTENT_LENGTH'});
	@pairs = split(/&/,$buffer);
	foreach $pair (@pairs) {
		($name, $value) = split(/=/, $pair);
		$value =~ tr/+/ /;
		$value =~ s/%([a-fA-F0-9][a-fA-F0-9])/pack('H2',$1)/eg;
		$FORM{$name} = $value;
	}
}
}

##################################################
##########☆(04)お絵かきアプレット☆##############
##################################################
sub oekaki{
open(BOA,"./board/$FORM{board}.txt");
($bbstitle,$oekaki)=(split(/<>/,<BOA>))[0,6];
close(BOA);
if($oekaki eq "no"){&error("この板はお絵かき掲示板対応ではありません");}
$time=time;

#各種設定
$jp=$FORM{jp} || "true";
$image_width=$FORM{image_width} || "300";
$image_height=$FORM{image_height} || "300";
$image_bkcolor=$FORM{image_bkcolor} || "#ffffff";
$undo=$FORM{undo} || "90";
$undo_in_mg=$FORM{undo_in_mg} || "15";
$color_text=$FORM{color_text} || "#505078";
$color_bk=$FORM{color_bk} || "#9999bb";
$color_bk2=$FORM{color_bk2} || "#8888aa";
$color_icon=$FORM{color_icon} || "#ccccff";
$color_iconselect=$FORM{color_iconselect} || "#202030";
$image_bk=$FORM{image_bk};

if($image_width=~/\D/){&error("数字入力の箇所は半角数字で入力してください","no");}
if($image_height=~/\D/){&error("数字入力の箇所は半角数字で入力してください","no");}
if($image_width > 500){&error("幅は500以下にしてください","no");}
if($image_height > 500){&error("高さは500以下にしてください","no");}
$appletwidth=$image_width+100;
$appletheight=$image_height+120;

if($appletwidth < 400){$appletwidth=400;}
if($appletheight < 420){$appletheight=420;}

print "Content-type: text/html\n\n";
$HEAD=1;


print <<"_EOF_";
<HTML>
<HEAD>
<TITLE>$bbstitle@お絵かき</TITLE>
<meta http-equiv="Content-Type" content="text/html; charset=x-sjis">

<Script Language="JavaScript">
<!--
//カラーを取得するメソッドのサンプル。
function getColors(){
colors=document.paintbbs.getColors();
}
//-->
</Script>

</HEAD>

<div align="center">$bbstitle@お絵かき<BR>
<a href="http://www1.harenet.ne.jp/~shirato/garakuta/soft/pbbs.html" target="_blank">説明書</a>　
<a href="http://oekaki-faq.virtualave.net/index.htm#Pfaq" target="_blank">FAQ</a><br>
Macの方はプラウザーを<a href="http://www.icab.de/download.html" target="_blank">icab</a>にして<a href="http://www.apple.co.jp/ftp-info/reference/mrj_2.2.3.html" target="_blank">MRJ</a>をインストールすると幸せになれるかも。
</div>
<body bgcolor="#CCCCFF" text="#505078" link="#FF0000" vlink="#800080" alink="#FF00FF onUnload="getColors()">
<CENTER>
<APPLET CODE="pbbs.PaintBBS.class" ARCHIVE="$htmlzpath/PaintBBS1_43.jar" NAME="paintbbs" WIDTH="$appletwidth" HEIGHT="$appletheight">
<param name="image_width" value="$image_width">
<param name="image_height" value="$image_height">

<param name="image_bkcolor" value="$image_bkcolor">

<param name="undo" value="$undo">
<param name="undo_in_mg" value="$undo_in_mg">
<param name="image_size" value="65">

<param name="color_text" value="$color_text">
<param name="color_bk" value="$color_bk">
<param name="color_bk2" value="$color_bk2">

<param name="color_icon" value="$color_icon">
<param name="color_iconselect" value="$color_iconselect">

<param name="jp" value="$jp">

<param name="url_save" value="oekakimega.cgi?board=$FORM{board}&time=$time">
<param name="url_exit" value="oekakimega.cgi?board=$FORM{board}&time=$time&mode=coment&width=$image_width&height=$image_height">
<param name="poo" value="true">

<param name="tool_advance" value="true">
</APPLET>
<br>
(↓中級者以上向け)<br>
設定は必ず絵を描く前に<br>
分からない人は設定しなくてもいいです。
<form action="oekakimega.cgi" method="POST">
<table border="1" align="center">
  <tr bgcolor="#FFCCCC"> 
    <th colspan="3" nowrap> 
      <div align="center"><font size="4">設定<br></font>
        <font size="3">(分からない設定は無理にいじらないで、デフォルトで) <br><a href="$htmlzpath/ReadMe_Shicyan.html#h5">カスタム設定説明書</a></font></div>
    </th>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"><font size="2">言語</font></th>
    <td nowrap> 
      <input type="radio" name="jp" value="true" checked>
      日本語 </td>
    <td nowrap> 
      <input type="radio" name="jp" value="false">
      英語 </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"><font size="2">キャンパスの幅</font></th>
    <td colspan="2" nowrap> 
      <input type="text" name="image_width" size="3" maxlength="3" value="$image_width">
    </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"> 
      <p><font size="2">キャンバスの高さ</font></p>
    </th>
    <td colspan="2" nowrap> 
      <input type="text" name="image_height" size="3" maxlength="3" value="$image_height">
    </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"><font size="2">キャンバスの背景色</font></th>
    <td colspan="2" nowrap> 
      <input type="text" name="image_bkcolor" value="$image_bkcolor">
    </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"><font size="2">アンドゥの回数</font></th>
    <td colspan="2" nowrap height="15"> 
      <input type="text" name="undo" size="3" maxlength="3" value="$undo">
    </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"><font size="2">アンドゥを幾つにまとめて保存しておくか</font></th>
    <td colspan="2" nowrap height="15"> 
      <input type="text" name="undo_in_mg" size="3" maxlength="3" value="$undo_in_mg">
    </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"><font size="2">アイコン等アプレットのテキストカラー</font></th>
    <td colspan="2" nowrap> 
      <input type="text" name="color_text" value="$color_text">
    </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"><font size="2">アプレットの背景カラー</font></th>
    <td colspan="2" nowrap> 
      <input type="text" name="color_bk" value="$color_bk">
    </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"><font size="2">アプレットの網状の線のカラー</font></th>
    <td colspan="2" nowrap> 
      <input type="text" name="color_bk2" value="$color_bk2">
    </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"><font size="2">アイコンのカラー</font></th>
    <td colspan="2" nowrap> 
      <input type="text" name="color_icon" value="$color_icon">
    </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC"><font size="2">アイコンを選択時出る枠のカラー</font></th>
    <td colspan="2" nowrap> 
      <input type="text" name="color_iconselect" value="$color_iconselect">
    </td>
  </tr>
  <tr bgcolor="#CCFFCC"> 
    <th nowrap bgcolor="#CCFFCC" colspan="3"> 
      <div align="center"> 
        <input type="submit" name="submit" value="設定">
        <input type="reset" name="reset" value="リセット">
      </div>
    </th>
  </tr>
</table>
<input type=hidden name=board value=$FORM{board}>
<input type=hidden name=mode value=oekaki>
</form>
<P>

<table cellpadding="2" cellspacing="2" border="0">
<tbody>
<tr valign="Top">
<td valign="Top"><font color="#006600">基本の動作(恐らくこれだけは覚えておいた方が良い\機\能\)</font><br>
<small><font color="#509078">&lt;基本&gt;</font></small><small><br>
</small><small>PaintBBSでは右クリック,ctrl+クリック,alt+クリックは同じ動作をします。</small><small><br>
</small><small>基本的に操作は一回のクリックか右クリックで動作が完了します。(ベジエやコピー使用時を除く)</small><small><br>
</small><small><font color="#509078"><br>
&lt;ツールバー&gt;</font></small><small><br>
</small><small>ツールバーの殆どのボタンは複数回クリックして\機\能\を切り替える事が出来ます。</small><small><br>
</small><small>右クリックで逆周り。パレットの色,マスクの色,一字保存ツールに現在の状態を登録は全て右クリックです。</small><small><br>
</small><small>逆にクリックでパレットの色と一時保存ツールに保存しておいた状態を取り出せます。</small><small><br>
</small><small><br>
</small><small><font color="#509078">&lt;キャンバス部分&gt;</font></small><small><br>
</small><small>右クリックで色をスポイトします</small><small><br>
</small><small>ベジエやコピー等の処理の途中で右クリックを押すとリセットします。</small><br>
<font color="#509078"><br>
<font color="#006600">特殊動作(使う必要は無いが慣れれば便利な\機\能\)</font><br>
<small>&lt;キャンバス部分&gt;</small><small><br>
</small></font><small>値を変更するバーはドラッグ時バーの外に出した場合変化が緩やかになりますので</small><small><br>
</small><small>それを利用して細かく変更する事が出来ます。</small><small><br>
</small><small>Shift+クリックで色をデフォルトの状態に戻します。</small><small><br>
</small><small><br>
</small><font color="#509078"><small>&lt;キーボードのショートカット&gt;</small><small><br>
</small></font><small>+で拡大-で縮小。 </small><small><br>
</small><small>Ctrl+ZかCtrl+Uで元に戻す、Ctrl+Alt+ZかCtrl+Yでやり直し。</small><small><br>
</small><small>Escでコピーやベジエのリセット。 </small><small><br>
</small><small>スペースキーを押しながらキャンバスをドラッグするとスクロールの自由移動。</small><small><br>
</small><small>Ctrl+Alt+ドラッグで線の幅を変更。</small><br>
<font color="#509078"><br>
<font color="#006600">ツールバーのボタンと特殊な\機\能\の簡単な説明</font></font><br>
<ul type="Circle">
<li><small>ペン先(通常ペン,水彩ペン,テキスト)</small><small><br>
</small><font color="#000000"><small>メインのフリーライン系のペンとテキスト</small><small><br>
</small></font><small> &nbsp; &nbsp; </small><small><br>
</small></li>
<li><small>ペン先2(トーン,ぼかし,他)</small><small><br>
</small><font color="#000000"><small>特殊な効果を出すフリーライン系のペン</small><small><br>
</small></font><small><br>
</small></li>
<li><small>図形(円や長方形)</small><small><br>
</small><font color="#000000"><small>長方形や円等の図形</small><small><br>
</small></font><small><br>
</small></li>
<li><small>特殊(コピーや反転等)</small><small><br>
</small><font color="#000000"><small>コピーは一度選択後、ドラッグして移動、コピーさせるツールです。</small><small><br>
</small></font><small><br>
</small></li>
<li><small>マスクモード指定(通常,マスク,逆マスク</small><small>）</small><small><br>
</small><font color="#000000"><small>マスクで登録されている色を描写不可にします。逆マスクはその逆。</small><small><br>
</small><small>通常でマスク無し。また右クリックでマスクカラーの変更が可能\。</small></font><small><br>
</small><small><br>
</small></li>
<li><small>描写方法の指定。(手書き,直線,ベジエ曲線)</small><small><br>
</small><font color="#000000"><small> ペン先,描写\機\能\指定ではありません。</small><small><br>
</small><small>また適用されるのはフリーライン系のツールのみです。</small><small><br>
</small></font><small><br>
</small></li>
<li><small>カラーパレット郡</small><small><br>
</small><font color="#000000"><small>クリックで色取得。右クリックで色の登録。Shift+クリックでデフォルト値。</small><small><br>
</small></font><small><br>
</small></li>
<li><small>RGBバーとalphaバー</small><small><br>
</small><font color="#000000"><small>細かい色の変更と透過度の変更。Rは赤,Gは緑,Bは青,Aは透過度を指します。</small><small><br>
</small><small>トーンはAlphaバーで値を変更する事で密度の変更が可能\です。</small><small><br>
</small></font><small><br>
</small><small><br>
</small></li>
<li><small>線幅変更ツール</small><small><br>
</small><font color="#000000"><small>水彩ペンを選択時に線幅を変更した時、デフォルトの値がalpha値に代入されます。</small><small><br>
</small></font><small><br>
</small></li>
<li><small>線一時保存ツール</small><small><br>
</small><font color="#000000"><small>クリックでデータ取得。右クリックでデータの登録。(マスク値は登録しません)</small><small><br>
</small></font><small><br>
</small></li>
<li><small>全消し</small><br>
</li>
</ul>
<br>
<br>
<br>
<font color="#509078">投稿に関して：</font><br>
<small>絵が完成したら投稿ボタンで投稿します。</small><small><br>
</small><small>絵の投稿が成功した場合は指定されたURLへジャンプします。</small><small><br>
</small><small>失敗した場合は失敗したと報告するのみでどこにも飛びません。</small><small><br>
</small><small>単に重かっただけである場合、少し間を置いた後、再度投稿を試みて下さい。</small><br>
<small>この際二重で投稿される場合があるかもしれませんがそれは</small><small><br>
</small><small>WebサーバーかCGI側の処理ですのであしからず</small><small>。</small><br>
<br>
<font color="#509078">アンドゥを有効に利用するコツ</font><br>
<small>PaintBBSは膨大な量のアンドゥを無駄なく使う事で製作時間を短く出来るように</small><small><br>
</small><small>思案されたお絵かきソフトです。</small><small><br>
</small><small>他の絵掲示板を利用している方はアンドゥの少なさから（恐らく１回しかない）</small><small><br>
</small><small>線を長めに描写していると思います。</small><small><br>
</small><small>PaintBBSのアンドゥの性質上余り長い線を引かずに細かく描写していく事により</small><small><br>
</small><small>その真価を発揮します。</small><small><br>
</small><small>また、例えばフリーライン系ツールで背景を塗りつぶす時、一回も離さずに塗りつぶした場合</small><small><br>
</small><small>次の数回のアンドゥが少し重くなります。編集のしやすさから言っても何度か区切りをつけると良いです。</small><small><br>
</small><small>水彩、ぼかし等少し重めのペンでの長期描写も同様に短く区切りをつけて描写していくことをお勧めします。</small><small><br>
</small><small>基本的に贅沢に使用してもアンドゥが足りなくなることはそうないと思います。</small></td>
</tr>
</tbody>
</table>

</p>

</CENTER>
<p align="right"><a href="http://www.megabbs.com/megabbs/index.html">$cgi ver.$ver<br>
  (c)megabbs</a> (<a href="http://around.tripod.co.jp/">original</a>)</p>
</BODY>
</HTML>
_EOF_
}



##################################################
###############☆(05)お絵かき保存☆###############
##################################################
sub save{
if($FORM{board} =~/\W/){&error("入力値が不正です");}
if($FORM{time} =~/\D/){&error("入力値が不正です");}
$time=time;
open(BOA,"./board/$FORM{board}.txt");
($oekaki)=(split(/<>/,<BOA>))[6];
close(BOA);
if($oekaki eq "no"){&error("この板はお絵かき掲示板対応ではありません");}

#標準入力よりデータを読み込む
binmode STDIN;
read(STDIN,$buffer,$ENV{'CONTENT_LENGTH'});

######PNGファイルの長さを取り出す
#PNGデータサイズの最終検出
$end = 5;

#PNGデータサイズの獲得（全データサイズからヘッダー6バイトを引いた分）
$PNGlength = $ENV{'CONTENT_LENGTH'} - $end;


######PNGイメージを取り出す
$PNGdata = substr($buffer,$end + 1 ,$PNGlength);#データ開始セグメント：PNGデータサイズの最終+1


#PNGデータをファイルに書き込む
open(PNGFILE,">$htmlpath/$FORM{board}/png/$time.png");
binmode PNGFILE;
print PNGFILE $PNGdata;
close(PNGFILE);

open ANGO,">$htmlpath/$FORM{board}/$FORM{time}.ang";
print ANGO "$time";
close ANGO;

print "Content-type: text/plain\n\n";
print "ok";
#処理完了
exit;
}

##################################################
#################☆(06)コメント☆#################
##################################################
sub coment{
open(BOA,"./board/$FORM{board}.txt");
($bbstitle,$oekaki)=(split(/<>/,<BOA>))[0,6];
close(BOA);
if($oekaki eq "no"){&error("この板はお絵かき掲示板対応ではありません");}
if($FORM{board} =~/\W/){&error("入力値が不正です");}
if($FORM{time} =~/\D/){&error("入力値が不正です");}

open CRYPT,"$htmlpath/$FORM{board}/crypt.txt";
$boardcry=<CRYPT>;
close CRYPT;
$boardcry=~tr/\n//d;

open ANGO,"$htmlpath/$FORM{board}/$FORM{time}.ang";
$time=<ANGO>;
close ANGO;

unlink("$htmlpath/$FORM{board}/$FORM{time}.ang");

&get_cookie;
print "Content-type: text/html\n\n";
$HEAD=1;
print <<"_EOF_";
<html><head>
<meta http-equiv="Content-Type" content="text/html; charset=x-sjis">
<title>投稿</title>
</head>
<body bgcolor=white>
リロードしたら絵きえるからしないでね。<br>
<img src="$htmlzpath/$FORM{board}/png/$time.png" width=$FORM{width} height=$FORM{height}>
<form action="$cgizpath/megabbs.cgi" method="POST">
コメントを絵の　上に<input type=radio name=jouge value="ue" CHECKED>　下に<input type=radio name=jouge value="sita">つける<br>
<input type=hidden name=mode value="regist">
<input type=hidden name=mode2 value="oekaki">
<input type=hidden name=mode3 value="$time">
<input type=hidden name=crypt value="$boardcry">
<input type=hidden name=board value="$FORM{board}">
<input type=hidden name=width value="$FORM{width}">
<input type=hidden name=height value="$FORM{height}">
pre<input type="checkbox" name="pre" value="on">　
等幅<input type="checkbox" name="touhaba" value="on">
<br>
題名：    <input  name=sub size="50" value="">
<br>
名前：<INPUT  NAME=name SIZE=20 VALUE="$COOKIE{NAME}">
メール：<INPUT  NAME=email SIZE=20 VALUE="$COOKIE{EMAIL}">
<input type=submit value="スレッドを立てる" name="submit"><br>
    <TEXTAREA NAME="com" COLS="80" ROWS="8" wrap="soft"></TEXTAREA>
</form>
<p align="right"><a href="http://www.megabbs.com/megabbs/index.html">$cgi ver.$ver<br>
  (c)megabbs</a> (<a href="http://around.tripod.co.jp/">original</a>)</p>
</body></html>
_EOF_

}






##################################################
#############☆(07)クッキーの取得☆###############
##################################################
sub get_cookie {
    local($xx, $name, $value);
    for $xx (split(/; */, $ENV{'HTTP_COOKIE'})) {
        ($name, $value) = split(/=/, $xx);
        $COOKIE{$name} = $value;
    }


##################################################
###############☆(08)エラー処理☆#################
##################################################
sub error {
	if ($_[1] eq "lock"){foreach $lockfiles (@lockfile){if( -e $lockfiles){ unlink($lockfiles); }}} 
	if (-e $tmpfile) { unlink($tmpfile); }

	if ($HEAD eq "") { print "Content-type: text/html\n\n";}
print <<"_EOF_";
<center><font size="4" color="red">エラー</font>
<hr width="60%" size="0" noshade color=red>
$_[0]<center>
</body></html>
_EOF_
exit;
}
}