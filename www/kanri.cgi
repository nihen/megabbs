#!/usr/bin/perl
#↑サーバーの設定に合わせてね

#等幅でみてちょ（笑 (重要)
#デザイン崩れてても文句いわないでね(^_^;)
##############################################################
#                                                            #
#                   kanri.cgi ver1.69β1 by chiba               #
#                          <管理CGI>                         #
#                                                            #
##############################################################

$cgi="kanri.cgi";
$ver="1.69β1";

#gzip圧縮送信を使う（管理CGIとかが真っ白に表示されたらこれを0にしてください）
#(1=圧縮する、0=圧縮しない）
$gzip=0;

#gzip圧縮するときのgzipのパス
$gzippath='/bin/gzip';
########目次########
#(01)目次
#(02)メインルーチン                                (本筋)
#(03)フォームのデコード                            (&decode)
#(04)ヘッダー                                      (&header)
#(05)ヘッダー2                                     (&header2)
#(06)フッダー                                      (&footer)
#(07)初期設定                                      (&first)
#(08)入り口                                        (&lobby)
#(09)各掲示板設定                                  (&board)
#(10)設定変更                                      (&rename)
#(11)ログ移転                                      (&move)
#(12)板削除                                        (&remove)
#(13)キャップ管理                                  (&capkanri)
#(14)削除人管理                                    (&delkanri)
#(15)板作成                                        (&itamake)
#(16)すべてを終了                                  (&last;)
#(17)各種設定                                      (&config;)
#(18)削除済みリスト                                (&dellist;)
#(19)ディレクトリ削除                              (&dirdel;)
#(20)各種ツール                                    (&tool;)
#(21)お絵描き投稿                                  (&toukou;)
#(22)ロックファイル（symlink関数）                 (&lock1)
#(23)ロックファイル（open関数）                    (&lock2)
#(24)エラー処理                                    (&error)




##################################################
#############☆(02)メインルーチン☆###############
##################################################

#config.cgiの読み込み。
if(open(CONF,"./config.cgi")){
@conf=<CONF>;
close(CONF);
foreach(@conf){tr/\x0D\x0A//d;}
($sitename,$subtitle,$nanashiname,$delmessage,$resusuu,$suresuu,$menusuu,$sureseigen,$hostrec,$wrescheck,$trescheck,$new,$lockkey,$delcheck,$mailing,$mailto,$sendmail,$ng,$ngword,$namecolor,$capcolor,$sagecolor,$titlecolor,$body,$rogo,$table,$table2,$table3,$table4,$table6,$readresbody,$koukoku,$readtitlebody,$itenmessage,$pass,$htmlpath,$htmlzpath,$cgizpath,$kaigyouseigen,$shouryakuseigen,$countzpath,$rogosita,$version,$imode,$ranking,$ipath,$head,$headsuu,$headbody,$headtable,$jst,$meta)=@conf;
}
else{$pass="0000";}
$|=1;
# jcode.plのパス
require './jcode.pl';
&decode; #----------------------------------------フォームのデコード
if(($FORM{mode} ne "itamake" || $FORM{mode2} ne "jikkou") && ($FORM{mode} ne "tool" || $FORM{mode2} ne "png" || $FORM{mode3} ne "toukou")){
if($ENV{'HTTP_ACCEPT_ENCODING'}=~/gzip/ && $gzip == 1){
	print "Content-type: text/html\n";
	print "Content-encoding: gzip\n\n";
	open(STDOUT,"| $gzippath -1 -c");
}else{
	print "Content-type: text/html\n\n";
}
$HEAD=1;
&header;
}
           $salt = substr($pass, 0, 2);
 
if($FORM{pass} eq ""){&lobby;}
elsif (($version eq "1.6") && ($pass ne crypt($FORM{pass}, $salt)) || ($version ne "1.6") && ($pass ne $FORM{pass})){&error("パスワードが違います","no"); }
else{
if($FORM{password} ne ""){$FORM{pass}=$FORM{password};}
unless(-e "./config.cgi"){&first;}
if(($FORM{mode} ne "itamake" || $FORM{mode2} ne "jikkou") && ($FORM{mode} ne "tool" || $FORM{mode2} ne "png" || $FORM{mode3} ne "toukou")){&header2;}
if($FORM{mode} eq "board"){&board;}
elsif($FORM{mode} eq "cap"){&capkanri;}
elsif($FORM{mode} eq "del"){&delkanri;}
elsif($FORM{mode} eq "itamake"){&itamake;}
elsif($FORM{mode} eq "config"){&config;}
elsif($FORM{mode} eq "deldel"){&last;}
elsif($FORM{mode} eq "dellist"){&dellist;}
elsif($FORM{mode} eq "tool"){&tool;}
}
&footer;
exit;



##################################################
#############☆(03)フォームのデコード☆###########
##################################################
sub decode {
	if ($ENV{'REQUEST_METHOD'} eq "POST") {
		read(STDIN, $buffer, $ENV{'CONTENT_LENGTH'});
	} else { $buffer = $ENV{'QUERY_STRING'};}

	@pairs = split(/&/,$buffer);
	foreach $pair (@pairs) {
		($name, $value) = split(/=/, $pair);
		$value =~ tr/+/ /;
		$value =~ s/%([a-fA-F0-9][a-fA-F0-9])/pack('H2',$1)/eg;

		# S-JISコード変換
		&jcode'convert(*value,'sjis');

		# タグ処理
			$value =~ s/\&/&amp;/g;
			$value =~ s/</&lt;/g;
			$value =~ s/>/&gt;/g;

		if($value eq "check"){push(@del,$name);}
		else{$FORM{$name} = $value;}
	}

	
	$board   = $FORM{'board'};
	$name   = $FORM{'name'};

	# 一時ファイルを定義
	$temp = "$$";
	if ($temp eq '') {
		srand;
		$temp = 1000000000000000 * rand;
	}
	$tmpfile = "$temp" . '.tmp';

	# 日時の取得
	$ENV{'TZ'} = "JST-9";
	($sec,$min,$hour,$mday,$mon,$year,$wday) = localtime($jst+time);

	# 日時のフォーマット
	$date = sprintf("%04d/%02d/%02d(%s) %02d:%02d",
			$year+1900,$mon+1,$mday,('Sun','Mon','Tue','Wed','Thu','Fri','Sat')[$wday],$hour,$min);
}



##################################################
#############☆(04)ヘッダー☆#####################
##################################################
sub header{
print <<"_EOF_";
<html><head>
<title>管理室 on $sitename</title>
<meta http-equiv="Content-Type" content="text/html; charset=x-sjis">
</head>
<body bgcolor=white>
_EOF_
}



##################################################
###############☆(05)ヘッダー2☆##################
##################################################
sub header2{
print <<"_EOF_";
<a href="./kanri.cgi?mode=board&pass=$FORM{pass}">各掲示板設定</a>/
<a href="./kanri.cgi?mode=itamake&pass=$FORM{pass}">新規板作成</a>/
<a href="./kanri.cgi?mode=cap&pass=$FORM{pass}">キャップ管理</a>/
<a href="./kanri.cgi?mode=del&pass=$FORM{pass}">削除人管理</a>/
<a href="./kanri.cgi?mode=dellist&pass=$FORM{pass}">削除済みリスト</a>/
<a href="./kanri.cgi?mode=config&pass=$FORM{pass}">各種設定</a>/
<br>
<a href="./kanri.cgi?mode=tool&pass=$FORM{pass}">各種ツール</a>/
<a href="./kanri.cgi?mode=deldel&pass=$FORM{pass}">BBS運営を終了する。</a>
<hr size=1>
_EOF_
}



##################################################
################☆(06)フッダー☆##################
##################################################
sub footer{
	print <<"_EOF_";
<br>
<p align="right"><a href="http://www.megabbs.com/megabbs/index.html">$cgi ver.$ver<br>
  (c)megabbs</a></p>
	</body></html>
_EOF_
}


##################################################
##################☆(07)初期設定☆################
##################################################
sub first{
mkdir "board",0777;
mkdir "lock",0777;
mkdir "count",0777;
mkdir "cap",0755;
mkdir "del",0755;
mkdir "dellist",0755;
open(INDEX,">./cap/index.html");
print INDEX "You can't accese this directory.";
close(INDEX);
open(INDEX,">./del/index.html");
print INDEX "You can't accese this directory.";
close(INDEX);
open(INDEX,">./dellist/index.html");
print INDEX "You can't accese this directory.";
close(INDEX);
open(CONF,">./config.cgi");
print CONF <<"_EOF_";
nihen.com
<br>最新20件って便利だね。スレッドたててこその掲示板！！<br>
名無しさん
削除済み
9
20
100
1000
はい
はい
はい
はい
symlink
はい
いいえ
nihen\@ann.to
/usr/lib/sendmail
タラコ
<font color=red>NGワードです</font>
#A73D4A
#99958C
#99958C
red
<body background="http://megabbs.com/back.gif" text="black" bgcolor="white">
<center></center>
<TABLE align=center width="85%"   BORDER="1">
<TABLE align=center width="85%"   BORDER="1">
<TABLE align=center width="85%"   BORDER="1">
<TABLE width="30%"  BORDER="1">
<TABLE align=center width="85%"   BORDER="1">
<body bgcolor="#D3D3D3"text=black LINK="#1f1f1f" VLINK="#590fca"ALINK="#ffffff">
<TABLE align=center width="85%"   BORDER="1"><TR><TD><center><a href="http://www3.tky.3web.ne.jp/~weirdo/"target="_blank"><img src="http://nihen.on.arena.ne.jp/orozco2.gif"BORDER="0"></a><a name="pagetop"></a></TD></TR></TABLE>
<body bgcolor="#FFFFFF" text="#1a1a1a" link="#29338d" alink="#ff9900" leftmargin="20" marginwidth="20" marginheight="10">
移転しました
0000
.
http://www.nihen.com/megabbs
http://www.nihen.com/megabbs
50
20
http://www.nihen.com/megabbs


はい
はい

はい
10
<body bgcolor=white>
<table bgcolor=#ccffcc>


_EOF_
close(CONF);
chmod (0600,"./config.cgi");
}



##################################################
##################☆(08)入り口☆##################
##################################################
sub lobby{
print <<"_EOF_";
<center><b>管理室入り口</b><br>
<form action="kanri.cgi" method="post">
パスワード<input type=password name=pass>
<input type=hidden name=mode value=board>
<input type=submit value=入室 name=submit>
<input type=reset value=リセット>
</form>
_EOF_
}



##################################################
###############☆(09)各掲示板設定☆###############
##################################################
sub board {
print <<"_EOF_";
<center><b>各掲示板設定</b></center><br>
_EOF_
if($FORM{mode2} eq "" && $FORM{submit} eq "\削\除"){$FORM{mode2}="remove";}
elsif($FORM{mode2} eq "" && $FORM{submit} eq "\移\転"){$FORM{mode2}="move";}

if($FORM{mode2} eq "rename"){&rename;}
elsif($FORM{mode2} eq "move"){&move;}
elsif($FORM{mode2} eq "remove"){&remove;}
if($FORM{jikkou} eq "yes" || $FORM{board} eq "" ){
unless(($FORM{mode2} eq "remove" && $FORM{jikkou} eq "") || ($FORM{mode2} eq "move" && $FORM{jikkou} eq "")){


open(BOARD,"./board.txt");
print <<"_EOF_";
<table border=1>
<form action="kanri.cgi" method="post">
_EOF_

	while(<BOARD>){
		($board,$bbstitle,$oekakiyes,$itenyes)=split(/<>/);
		if($itenyes eq "yes"){push(@iten,"$board<>$bbstitle<>$oekakiyes<>");}
		else{
		if($oekakiyes eq "yes"){$oekakicom="お絵かき掲示板";}
		else{$oekakicom="";}
		print <<"_EOF_";
		<tr>
		<td><input type=checkbox name=$board value=check ></td>
		<td><a href="$htmlzpath/$board/index.html" target="_blank">$bbstitle</a></td>
		<td><a href="kanri.cgi?board=$board&mode=board&mode2=rename&pass=$FORM{pass}">設定変更</a></td>
		<td><a href="kanri.cgi?$board=check&mode=board&mode2=move&pass=$FORM{pass}">ログ移行</a></td>
		<td><a href="kanri.cgi?$board=check&mode=board&mode2=remove&pass=$FORM{pass}">削除</a></td>
		<td><a href="megabbs.cgi?board=$board&remake=yes" target="_blank">リロード&リメイク</a>(<a href="megabbs.cgi?board=$board&remake=no" target="_blank">noremake</a>)</td>
		<td>$oekakicom</td>
		</tr>
_EOF_
	}}
close(BOARD);
print "<\/table>";
if($iten[0] ne ""){
print <<"_EOF_";
<table border=1>
<tr><th colspan=7>移転済み板</th></tr>
_EOF_
foreach(@iten){
($board,$bbstitle,$oekakiyes)=split(/<>/);
		if($oekakiyes eq "yes"){$oekakicom="お絵かき掲示板";}
		else{$oekakicom="";}
		print <<"_EOF_";
		<tr>
		<td><input type=checkbox name=$board value=check ></td>
		<td><a href="$htmlzpath/$board/index.html" target="_blank">$bbstitle</a></td>
		<td><a href="kanri.cgi?board=$board&mode=board&mode2=rename&pass=$FORM{pass}">設定変更</a></td>
		<td><a href="kanri.cgi?$board=check&mode=board&mode2=move&pass=$FORM{pass}">ログ移行</a></td>
		<td><a href="kanri.cgi?$board=check&mode=board&mode2=remove&pass=$FORM{pass}">削除</a></td>
		<td><a href="megabbs.cgi?board=$board&remake=yes" target="_blank">リロード&リメイク</a></td>
		<td>$oekakicom</td>
		</tr>
_EOF_

}
}
	print <<"_EOF_";
	</table>
	<input type=hidden name=mode value=board>
	<input type=hidden name=pass value=$FORM{pass}>
	<input type="submit" name=submit value="削除">
	<input type="submit" name=submit value="移転">
	<input type=reset name=reset value=リセット>
	</form>
_EOF_
}}
}



##################################################
###############☆(10)設定変更☆###################
##################################################
sub rename{
if ($FORM{jikkou} eq "yes"){
my(@tagok)=("setumei","nanasi","bodybo","rogo","table","table6","table2","table3","table4","koukoku","rogosita","headtablebo");
foreach(@tagok){
$FORM{$_} =~ s/&amp;/\&/g;
$FORM{$_} =~ s/&lt;/</g;
$FORM{$_} =~ s/&gt;/>/g;
$FORM{$_}=~tr/\x0D\x0A//d;
}



if($FORM{oekaki} eq "yes"){mkdir "$htmlpath/$board/png",0777;}
open(BBS,">./board/$FORM{board}.txt")|| &error("./board/$FORM{board}.txtが開けません。","no");
print BBS "$name<>$FORM{setumei}<>$FORM{nanasi}<>$FORM{bodybo}<>$FORM{oekaki}<>$FORM{sureddosuu}<>$FORM{menusureddosuu}<>$FORM{resusuubo}<>$FORM{sureseigenbo}<>$FORM{hostrecbo}<>$FORM{trescheckbo}<>$FORM{wrescheckbo}<>$FORM{rogo}<>$FORM{table}<>$FORM{table6}<>$FORM{table2}<>$FORM{table3}<>$FORM{table4}<>$FORM{koukoku}<>$FORM{rogosita}<>$FORM{newbo}<>$FORM{ibo}<>$FORM{nanashiita}<>$FORM{menuhyouji}<>$FORM{rankingbo}<>$FORM{headbo}<>$FORM{headsuubo}<>$FORM{headtablebo}<>";
close(BBS);
open(LOG,"./board.txt");
open(TMP,">$tmpfile");
while(<LOG>){
$boardlog=(split /<>/)[0];
if($boardlog ne $FORM{board}){print TMP;}
else{print TMP "$board<>$FORM{name}<>$FORM{oekaki}<>\n";}
}
close(TMP);
close(LOG);
rename("$tmpfile","./board.txt");
}
else{
open(BBS,"./board/$FORM{board}.txt")|| &error("./board/$FORM{board}.txtが開けません。","no");
		($bbstitle,$setumei,$nanasi,$bodybo,$oekaki,$sureddosuu,$menusureddosuu,$resusuubo,$sureseigenbo,$hostrecbo,$trescheckbo,$wrescheckbo,$rogobo,$tablebo,$table6bo,$table2bo,$table3bo,$table4bo,$koukokubo,$rogositabo,$newbo,$ibo,$nanashiita,$menuhyouji,$rankingbo,$headbo,$headsuubo,$headtablebo)=split(/<>/,<BBS>);
		close(BBS);
if($oekaki eq "yes"){$oekakiyes=" selected";}
else{$oekakino=" selected";}
if($nanashiita eq "nanashi"){$nanashiitacheck=" selected";}
elsif($nanashiita eq "kotei"){$koteiitacheck=" selected";}
elsif($nanashiita eq "cap"){$capitacheck=" selected";}
else{$noitacheck=" selected";}
if($ibo eq "はい"){$icheck="CHECKED";}
if($newbo eq "はい"){$newcheck="CHECKED";}
if($ranking eq "はい"){$rankingcheck="CHECKED";}
if($hostrecbo eq "はい"){$hostreccheck="CHECKED";}
if($hostrecbo eq "はい"){$hostreccheck="CHECKED";}
if($trescheckbo eq "はい"){$trescheckcheck="CHECKED";}
if($wrescheckbo eq "はい"){$wrescheckcheck="CHECKED";}
if($nanashiita eq "はい"){$nanashiitacheck="CHECKED";}
if($koteiita eq "はい"){$koteiitacheck="CHECKED";}
if($menuhyouji eq "はい"){$menuhyoujicheck="CHECKED";}
if($headbo eq "はい"){$headbocheck="CHECKED";}
print <<"_EOF_";
$bbstitleの設定を変える<br>
<form action="kanri.cgi" method="post">
<input type=hidden name=board value="$FORM{board}">
<input type=hidden name=mode value="board">
<input type=hidden name=mode2 value="rename">
<input type=hidden name=jikkou value="yes">
<input type=hidden name=pass value=$FORM{pass}>
  <input type=submit value="送信する" name="submit"><br><br>
掲示板タイプ
<select name=oekaki>
<option value=no$oekakino>通常掲示板
<option value=yes$oekakiyes>お絵かき掲示板
</select>
<br>
書き込み制限
<select name=nanashiita>
<option value=no$noitacheck>通常掲示板（固定あり名無しあり）
<option value=nanashi$nanashiitacheck>名無しさん限定板（名前欄がなくなります）
<option value=kotei$koteiitacheck>名無しさんダメ板（名前記入しないとエラー）
<option value=cap$capitacheck>キャップのみ板（キャップ記入しないとエラー）
</select>
<br><br>
板の名前
<input tupe=txt name=name value="$bbstitle"><br><br>

<font size=4><b>ここから下は設定しなくても支障ありません。</b></font><br><br>
<br>板の説明とか(タグ可)<br>
<textarea name=setumei cols="70" rows="5" wrap=off>$setumei</textarea>
  <br>
  名前欄未記入時の名前(タグ可)（ex.名無しさん<br>
<textarea name=nanasi cols="50" rows="1">$nanasi</textarea>
  <br>
  この板のbodyタグ(タグ可)<br>
  <textarea name=bodybo cols="50" rows="3">$bodybo</textarea>
<br>
 投稿欄の上に挿入するタグ（たとえばロゴ、バナーなどを挿入すればいいです）<br>
<textarea name=rogo cols="100" rows="3">$rogobo</textarea>
<br>
  投稿部分のtableタグ設定<br>
<textarea name=table cols="100" rows="3">$tablebo</textarea>
<br>
  板メニュー\表\示部分のtableタグ設定<br>
<textarea name=table6 cols="100" rows="3">$table6bo</textarea>
<br>
  スレッド一覧部分のtableタグ設定<br>
<textarea name=table2 cols="100" rows="3">$table2bo</textarea>
<br>
  スレッド\表\示部分のtableタグ設定<br>
<textarea name=table3 cols="100" rows="3">$table3bo</textarea>
<br>
  次のページを見る\表\示部分のtableタグ設定<br>
<textarea name=table4 cols="100" rows="3">$table4bo</textarea>
<br>
  板メニューとスレッドメニューの間のタグ<br>
<textarea name=koukoku cols="100" rows="5">$koukokubo</textarea>
<br>
  一番したに入れるタグ（広告とか？）<br>
<textarea name=rogosita cols="100" rows="3">$rogositabo</textarea>
<br>
  一画面に\表\示するスレッド数
  <input type="text" name=sureddosuu value="$sureddosuu">
<br>
  メニューに\表\示するスレッド数
  <input type="text" name=menusureddosuu value="$menusureddosuu">
<br>
  １スレッドのレス数
  <input type="text" name=resusuubo value="$resusuubo">
<br>
  スレッド数制限
  <input type="text" name=sureseigenbo value="$sureseigenbo">
<br>
板メニューを\表\示するかどうか
<input type=checkbox name=menuhyouji value="はい" $menuhyoujicheck><br>
最新20件参加板にするかどうか
<input type=checkbox name=newbo value="はい" $newcheck><br>
imode版を作成するかどうか
<input type=checkbox name=ibo value="はい" $icheck><br>
板別ランキングに参加するかどうか
<input type=checkbox name=rankingbo value="はい" $rankingcheck><br>
ヘッドラインに参加するかどうか
<input type=checkbox name=headbo value="はい" $headbocheck><br>
 ヘッドラインで\表\示するスレ数
  <input type="text" name=headsuubo value="$headsuubo">
<br>
  ヘッドライン中のこの板のtableタグ設定<br>
<textarea name=headtablebo cols="100" rows="3">$headtablebo</textarea>
<br>
スレ立て時のホスト記録＆チェック（二重投稿チェック）をするかどうか
<input type=checkbox name=hostrecbo value="はい" $hostreccheck><br>
レス時の二重投稿チェックをするかどうか
<input type=checkbox name=wrescheckbo value="はい" $wrescheckcheck><br>
レス時の多重投稿チェックをするかどうか（スレッドの垣根を越えます
<input type=checkbox name=trescheckbo value="はい" $trescheckcheck><br>
  <input type=submit value="送信する" name="submit">
<input type=reset value=リセット>
</form>
_EOF_
}
}



##################################################
###############☆(11)ログ移転☆##################
##################################################
sub move{
if ($FORM{jikkou} eq "yes"){
my(@tagok)=("msg");
foreach(@tagok){
$FORM{$_} =~ s/&amp;/\&/g;
$FORM{$_} =~ s/&lt;/</g;
$FORM{$_} =~ s/&gt;/>/g;
}
#板があるかどうかチェック
unless(-e "./board/$FORM{toboard}.txt"){&error("移転先の板がありません。作ってから移転してください。","no");}

foreach $board (@del){
# ロックファイル名
@lockfile=("./lock/$board.lock","./lock/$FORM{toboard}.lock");
	# ロック処理
         if($lockkey eq 'symlink'){&lock1;}
         elsif($lockkey eq 'open'){&lock2;}
         
         


$time=time;
opendir(DIR,"$htmlpath/$board/txt/");
open(TMP,">$tmpfile");
print TMP "00001\n";
foreach $file (grep !/(^..?$|b.txt$)/,readdir DIR){
if(-e "$htmlpath/$board/txt/$file"){
$file=~s/^${board}_(.*)a\.txt$/$1/;
while(-e "$htmlpath/$FORM{toboard}/txt/$FORM{toboard}_${time}a.txt"){$time++;}
$renamefilea="$htmlpath/$FORM{toboard}/txt/$FORM{toboard}_${time}a.txt";
$renamefileb="$htmlpath/$FORM{toboard}/txt/$FORM{toboard}_${time}b.txt";
$renamehtmlfile="$htmlpath/$FORM{toboard}/html/$FORM{toboard}_${time}.html";
$loga="$htmlpath/$board/txt/${board}_${file}a.txt";
$logb="$htmlpath/$board/txt/${board}_${file}b.txt";
$htmlfile="$htmlpath/$board/html/${board}_${file}.html";
open(LOGA,"$loga");
$title=(split /<>/,<LOGA>)[2];
close(LOGA);
my($resukazu)=1;
	rename ($loga,$renamefilea) || system("mv", $loga, $renamefilea)|| &error("Rename error","lock");
	if (-e $loga) { unlink($loga); }

if(-e "$logb"){
open(LOG,"$logb");
while(read LOG, $_, 1024) { 
    $resukazu += tr/\n//; 
}
close(LOG);
	rename ($logb,$renamefileb) || system("mv", $logb, $renamefileb)|| &error("Rename error","lock");
	if (-e $logb) { unlink($logb); }
	}
	rename ($htmlfile,$renamehtmlfile) || system("mv", $htmlfile,$renamehtmlfile)|| &error("Rename error","lock");
	print TMP "$time<>$title<>$resukazu\n";
}
}
closedir (DIR);
$tonewb="$htmlpath/$FORM{toboard}/$FORM{toboard}_newb.txt";

open(NEW,"$tonewb");
while(<NEW>){if (/<>/){print TMP;}}
close(NEW);
print TMP "00001\n";
close(TMP);
unlink("$htmlpath/${board}/${board}_newb.txt");
rename($tmpfile,$tonewb)|| system("mv", $tmpfile, $tonewb)|| &error("Rename error","no");

open(TMP,">$tmpfile");
open(BOARDMENU,"board.txt");
while(<BOARDMENU>){
($logboard,$logbbstitle,$logoekakiyes)=split /<>/;
if($logboard eq $board){print TMP "$logboard<>$logbbstitle<>$logoekakiyes<>yes<>\n";}
else{print TMP;}
}
close(BOARDMENU);
close(TMP);
rename($tmpfile,"board.txt");

	# ロック解除
	foreach $lockfiles (@lockfile){
	if (-e "$lockfiles") { unlink($lockfiles); }
	}

open(HTML,">$htmlpath/$board/index.html");
print HTML <<"_EOF_";
<a href="$htmlzpath/$FORM{toboard}/index.html">$FORM{msg}</a>
_EOF_
close(HTML);

}
}

else{
print <<"_EOF_";
<form action="kanri.cgi" method="post">
<table border=1>
<tr><th>掲示板名</th>
<th>フォルダ名</th>
</tr>
_EOF_

foreach(@del){
open(BBS,"./board/$_.txt");
($bbstitle,$setumei)=split(/<>/,<BBS>);
close(BBS);
print <<"_EOF_";
<tr><td>$bbstitle</td><td>$_<input type=hidden name="$_" value=check></td></tr>
_EOF_
}
print <<"_EOF_";
</table>
上記の板のログすべてを
<input type=hidden name=mode value="board">
<input type=hidden name=mode2 value="move">
<input type=hidden name=jikkou value="yes">
<SELECT name="toboard" >
_EOF_
open(BOARD,"./board.txt");
	while(<BOARD>){
		($board,$bbstitle,$oekaki)=split /<>/;
print <<"_EOF_";
<OPTION value="$board">$bbstitle
_EOF_
}
close(BOARD);
print <<"_EOF_";
</SELECT>
<br>に移転する（板の削除はされません）<br>
移転メッセージ(タグ可)<input  name=msg value="移転しました"><br>
(メッセージは移転先の板へのリンクになります)<br>
<input type=hidden name=pass value=$FORM{pass}>
<input type=submit value="移転" name="submit">
<INPUT TYPE="reset"  VALUE="リセット">
</form>
_EOF_
}
}



##################################################
###############☆(12)板削除☆#####################
##################################################
sub remove{
if ($FORM{jikkou} eq "yes"){

foreach $board (@del){
&alldel("$htmlpath/$board");
unlink("./board/$board.txt");
open(LOG,"./board.txt");
open(TMP,">$tmpfile");
while(<LOG>){
$boardlog=(split /<>/)[0];
if($boardlog ne $board){print TMP;}
}
close(TMP);
close(LOG);
rename("$tmpfile","./board.txt");
}
}else{
print <<"_EOF_";
<form action="kanri.cgi" method="post">
<table border=1>
<tr><th>掲示板名</th>
<th>フォルダ名</th>
</tr>
_EOF_

foreach(@del){
open(BBS,"./board/$_.txt");
($bbstitle,$setumei)=split(/<>/,<BBS>);
close(BBS);
print <<"_EOF_";
<tr><td>$bbstitle</td><td>$_<input type=hidden name=$_ value=check></td></tr>
_EOF_
}
print <<"_EOF_";
</table>
<br>上記の掲示板を削除します。<br>
<input type=hidden name=mode value="board">
<input type=hidden name=mode2 value="remove">
<input type=hidden name=jikkou value="yes">
<input type=hidden name=pass value=$FORM{pass}>
<input type=submit value="削除" name="submit">
<INPUT TYPE="reset"  VALUE="リセット">
</form>
_EOF_
}
}






##################################################
###############☆(13)キャップ管理☆###############
##################################################
sub capkanri{

print  <<"_EOF_";
<center><b>キャップ管理</b></center><br>
<a href="./kanri.cgi?mode=cap&mode2=sinki&pass=$FORM{pass}">新規キャップ作成</a><br>
_EOF_

#####設定変更確認
if($FORM{mode2} eq "settei"){
open(USER,"./cap/$FORM{userpass}.cgi");
$username=<USER>;
close(USER);

print  <<"_EOF_";
$usernameの設定変更
<form action="./kanri.cgi" method=post>
<input type=hidden name=mode value=cap>
<input type=hidden name=mode2 value=setteijikkou>
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=olduserpass value=$FORM{userpass}>
<input type=hidden name=oldusername value=$username>
ハンドルネーム<input  name=username value=$username><br>
パスワード<input  name=userpass value=$FORM{userpass}><br>
<input type=submit name=submit value=決定>
<input type=reset name=reset value=リセット>
</form>
_EOF_
 }


#####設定変更実行
elsif($FORM{mode2} eq "setteijikkou"){
unless($FORM{userpass}=~/^[\w\d]+$/){&error("パスワードの設定がおかしいですパスワードは半角英数字で","no");}
if($FORM{olduserpass} ne $FORM{userpass}){
if(-e "./cap/$FORM{userpass}.cgi"){&error("そのパスワードは既に使われています。","no");}
}

if($FORM{oldusername} ne $FORM{username}){

opendir(CAP,"./cap");
foreach (grep !/(?:^\.\.?$|index.html)/,readdir CAP){
open(USER,"./cap/$_");
$username=<USER>;
close(USER);
if($FORM{username} eq $username){&error("その名前は既に使われています。","no");}
}
closedir(CAP);
}

open(CAP,">./cap/$FORM{userpass}.cgi");
print CAP "$FORM{username}";
close(CAP);
chmod (0600,"./cap/$FORM{userpass}.cgi");
if($FORM{olduserpass} ne $FORM{userpass}){unlink("./cap/$FORM{olduserpass}.cgi");}
}

#####削除確認
elsif($FORM{mode2} eq "del"){
print  <<"_EOF_";
<table border=1>
<form action="./kanri.cgi" method=post>
<tr><th>ハンドルネーム</th>
<th>キャップパス</th>
</tr>
_EOF_

foreach(@del){
open(CAP,"./cap/$_.cgi");
$capname=<CAP>;
close(CAP);
print  <<"_EOF_";
<tr><td>$capname</td><td>$_<input type=hidden name=$_ value=check></td></tr>
_EOF_
}
print  <<"_EOF_";
</table>
本当に上記のキャップを削除してもよろしいですか？

<input type=hidden name=mode value=cap>
<input type=hidden name=mode2 value=deletejikkou>
<input type=hidden name=pass value=$FORM{pass}>
<input type=submit name=submit value=削除する>
</form>
_EOF_
}


#####削除実行
elsif($FORM{mode2} eq "deletejikkou"){
foreach(@del){
unlink("./cap/$_.cgi");
}
}

#####新規キャップ設定
elsif($FORM{mode2} eq "sinki"){
print  <<"_EOF_";
新規キャップの設定をしてください
<form action="./kanri.cgi" method=post>
<input type=hidden name=mode value=cap>
<input type=hidden name=mode2 value=sinkijikkou>
<input type=hidden name=pass value=$FORM{pass}>
ハンドルネーム<input  name=username><br>
パスワード<input  name=userpass><br>
<input type=submit name=submit value=決定>
<input type=reset name=reset value=リセット>
</form>
_EOF_
}


#####新規キャップ設定実行
elsif($FORM{mode2} eq "sinkijikkou"){
unless($FORM{userpass}=~/^[\w\d]+$/){&error("パスワードの設定がおかしいですパスワードは半角英数字で","no");}
if(-e "./cap/$FORM{userpass}.cgi"){&error("そのパスワードは既に使われています。","no");}


opendir(CAP,"./cap");
foreach (grep !/(?:^\.\.?$|index.html)/,readdir CAP){
open(USER,"./cap/$_");
$username=<USER>;
close(USER);
if($FORM{username} eq $username){&error("その名前は既に使われています。","no");}
}
closedir(CAP);
open(CAP,">./cap/$FORM{userpass}.cgi");
print CAP "$FORM{username}";
close(CAP);
chmod (0600,"./cap/$FORM{userpass}.cgi");
}




#######デフォルト表示
print  <<"_EOF_";
<form action="./kanri.cgi" method=post>
<table border=1>
<tr>
<th>/</th>
<th>ハンドルネーム</th>
<th>キャップパス</th>
<th>設定変更</th>
</tr>
_EOF_

opendir(CAP,"./cap");
foreach (grep !/(?:^\.\.?$|index.html)/,readdir CAP){

open(USER,"./cap/$_");
$username=<USER>;
close(USER);

$userpass=(split(/\./,$_))[0];

print  <<"_EOF_";
<tr>
<td><input type=checkbox name=$userpass value=check ></td>
<td>$username</td>
<td>$userpass</td>
<td>
<a href="$cgizpath/kanri.cgi?pass=$FORM{pass}&mode=cap&mode2=settei&userpass=$userpass">設定変更</a>
</td>
<td><a href="$cgizpath/kanri.cgi?pass=$FORM{pass}&mode=cap&mode2=del&$userpass=check">削除</a></td>
</tr>
_EOF_
}
closedir(CAP);
print  <<"_EOF_";
</table>
<input type=hidden name=mode value=cap>
<input type=hidden name=mode2 value=del>
<input type=hidden name=pass value=$FORM{pass}>
<input type=submit name=submit value=削除する>
<input type=reset name=reset value=リセット>
</form>
_EOF_
}




##################################################
###############☆(14)削除人管理☆#################
##################################################
sub delkanri{

print  <<"_EOF_";
<b><center>削除人管理</center></b><br>
<a href="./kanri.cgi?mode=del&mode2=sinki&pass=$FORM{pass}">新規削除人作成</a><br>
_EOF_

#####設定変更確認
if($FORM{mode2} eq "settei"){
open(USER,"./del/$FORM{userpass}.cgi");
($username,$target)=split /<>/,<USER>;
close(USER);
if($target ne "all"){$itatarget="CHECKED";@target=split/\,/,$target;}
else{$alltarget="CHECKED";}
print  <<"_EOF_";
$usernameの設定変更
<form action="./kanri.cgi" method=post>
<input type=hidden name=mode value=del>
<input type=hidden name=mode2 value=setteijikkou>
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=olduserpass value=$FORM{userpass}>
<input type=hidden name=oldusername value=$username>
ハンドルネーム<input  name=username value=$username><br>
パスワード<input  name=userpass value=$FORM{userpass}><br>
対象掲示板<br>
<input type=radio name=target value=all $alltarget>全板<br>
<input type=radio name=target value=no>全板外す<br>
<input type=radio name=target value=ita $itatarget>板指定
<DL><DD>
_EOF_
open(BOARD,"./board.txt");
	while(<BOARD>){
		($board,$bbstitle)=split(/<>/);
$itatargetcheck="";
foreach(@target){if($_ eq $board){$itatargetcheck="CHECKED";}}
if($target eq "all"){$itatargetcheck="CHECKED";}
print "<input type=checkbox name=$board value=check $itatargetcheck>$bbstitle";
}
print <<"_EOF_";
<DT>
<input type=submit name=submit value=決定>
<input type=reset name=reset value=リセット>
</form>
_EOF_
 }


#####設定変更実行
elsif($FORM{mode2} eq "setteijikkou"){
unless($FORM{userpass}=~/^[\w\d]+$/){&error("パスワードの設定がおかしいですパスワードは半角英数字で","no");}
if($FORM{olduserpass} ne $FORM{userpass}){
if(-e "./del/$FORM{userpass}.cgi"){&error("そのパスワードは既に使われています。","no");}
}

if($FORM{oldusername} ne $FORM{username}){
opendir(DEL,"./del");
foreach (grep !/(?:^\.\.?$|index.html)/,readdir DEL){
open(USER,"./del/$_");
$username=<USER>;
close(USER);
if($FORM{username} eq $username){&error("その名前は既に使われています。","no");}
}
closedir(DEL);
}

open(CAP,">./del/$FORM{userpass}.cgi");
print CAP "$FORM{username}<>";
if($FORM{target} ne "no"){
if($FORM{target} ne "all"){
foreach(@del){print CAP "$_,";}
}
else{print CAP "all";}
}
print CAP "<>";
close(CAP);
chmod (0600,"./del/$FORM{userpass}.cgi");
if($FORM{olduserpass} ne $FORM{userpass}){unlink("./del/$FORM{olduserpass}.cgi");}
}

#####削除確認
elsif($FORM{mode2} eq "del"){
print  <<"_EOF_";
<table border=1>
<form action="./kanri.cgi" method=post>
<tr><th>ハンドルネーム</th>
<th>パスワード</th>
</tr>
_EOF_

foreach(@del){
open(CAP,"./del/$_.cgi");
$capname=(split/<>/,<CAP>)[0];
close(CAP);
print  <<"_EOF_";
<tr><td>$capname</td><td>$_<input type=hidden name=$_ value=check></td></tr>
_EOF_
}
print  <<"_EOF_";
</table>
本当に上記の削除人を削除してもよろしいですか？（笑

<input type=hidden name=mode value=del>
<input type=hidden name=mode2 value=deletejikkou>
<input type=hidden name=pass value=$FORM{pass}>
<input type=submit name=submit value=削除する>
</form>
_EOF_
}


#####削除実行
elsif($FORM{mode2} eq "deletejikkou"){
foreach(@del){
unlink("./del/$_.cgi");
}
}

#####新規削除人設定
elsif($FORM{mode2} eq "sinki"){
print  <<"_EOF_";
新規削除人の設定をしてください
<form action="./kanri.cgi" method=post>
<input type=hidden name=mode value=del>
<input type=hidden name=mode2 value=sinkijikkou>
<input type=hidden name=pass value=$FORM{pass}>
ハンドルネーム<input  name=username><br>
パスワード<input  name=userpass><br>
対象掲示板<br>
<input type=radio name=target value=all checked>全板<br>
<input type=radio name=target value=ita>板指定
<DL><DD>
_EOF_
open(BOARD,"./board.txt");
	while(<BOARD>){
		($board,$bbstitle)=split(/<>/);
print "<input type=checkbox name=$board value=check>$bbstitle";
}
print <<"_EOF_";
<DT>
<input type=submit name=submit value=決定>
<input type=reset name=reset value=リセット>
</form>
_EOF_
}


#####新規削除人設定実行
elsif($FORM{mode2} eq "sinkijikkou"){
unless($FORM{userpass}=~/^[\w\d]+$/){&error("パスワードの設定がおかしいですパスワードは半角英数字で","no");}
if(-e "./del/$FORM{userpass}.cgi"){&error("そのパスワードは既に使われています。","no");}

opendir(DEL,"./del");
foreach (grep !/(?:^\.\.?$|index.html)/,readdir DEL){
open(USER,"./del/$_");
$username=<USER>;
close(USER);
if($FORM{username} eq $username){&error("その名前は既に使われています。","no");}
}
closedir(DEL);
open(CAP,">./del/$FORM{userpass}.cgi");
print CAP "$FORM{username}<>";
if($FORM{target} ne "all"){
foreach(@del){print CAP "$_,";}
}
else{print CAP "all";}
print CAP "<>";
close(CAP);
chmod (0600,"./del/$FORM{userpass}.cgi");
}




#######デフォルト表示
print  <<"_EOF_";
<table border=1>
<form action="./kanri.cgi" method=post>
<tr>
<th>/</th>
<th>ハンドルネーム</th>
<th>パスワード</th>
<th>対象掲示板</th>
<th>設定変更</th>
<th>削除</th>
</tr>
_EOF_

opendir(DEL,"./del");
foreach (grep !/(?:^\.\.?$|index.html)/,readdir DEL){

open(USER,"./del/$_");
($username,$target)=split /<>/,<USER>;
close(USER);

$userpass=(split(/\./,$_))[0];

print  <<"_EOF_";
<tr>
<td><input type=checkbox name=$userpass value=check ></td>
<td>$username</td>
<td>$userpass</td>
<td>$target</td>
<td>
<a href="$cgizpath/kanri.cgi?pass=$FORM{pass}&mode=del&mode2=settei&userpass=$userpass">設定変更</a>
</td>
<td><a href="$cgizpath/kanri.cgi?pass=$FORM{pass}&mode=del&mode2=del&$userpass=check">削除</a></td>
</tr>
_EOF_
}
closedir(DEL);

print  <<"_EOF_";
</table>
<input type=hidden name=mode value=del>
<input type=hidden name=mode2 value=del>
<input type=hidden name=pass value=$FORM{pass}>
<input type=submit name=submit value=削除する>
<input type=reset name=reset value=リセット>
</form>
_EOF_
}




##################################################
###############☆(15)板作成☆##################
##################################################
sub itamake{

########作成実行
if($FORM{mode2} eq "jikkou"){
my(@tagok)=("setumei","nanasi","bodybo","rogo","table","table6","table2","table3","table4","koukoku","rogosita","headtablebo");
foreach(@tagok){
$FORM{$_} =~ s/&amp;/\&/g;
$FORM{$_} =~ s/&lt;/</g;
$FORM{$_} =~ s/&gt;/>/g;
$FORM{$_}=~tr/\x0D\x0A//d;
}


if($name eq ""){&error("板の名前を指定してください","no");}
unless($board=~/^[\w\d]+$/){&error("板のフォルダ名がおかしいです半角英数字でお願いします。","no");}
if(-e "./board/${board}.txt" || -e "$htmlpath/$board/."){&error("そのフォルダ名は既に使われています。","no");}
if($board eq "board" || $board eq "lock" || $board eq "cap" || $board eq "del" || $board eq "dellist" || $board eq "count"){
&error("「cap」「lock」「board」「del」「dellist」「count」はシステムフォルダで使われているので板のフォルダ名に使えません。","no");
}
if($board=~/_/){&error("フォルダ名に\"_\"は使えません","no");}


$listfile = "$htmlpath/$board/${board}_newb.txt";
$boardfile="./board/$board.txt";
mkdir "$htmlpath/$board",0777;
mkdir "$htmlpath/$board/html",0777;
mkdir "$htmlpath/$board/log",0777;
mkdir "$htmlpath/$board/txt",0777;
if($FORM{oekaki} eq "yes"){mkdir "$htmlpath/$board/png",0777;}

open(LOG,"> $boardfile");
print LOG "$name<>$FORM{setumei}<>$FORM{nanasi}<>$FORM{bodybo}<>$FORM{oekaki}<>$FORM{sureddosuu}<>$FORM{menusureddosuu}<>$FORM{resusuubo}<>$FORM{sureseigenbo}<>$FORM{hostrecbo}<>$FORM{trescheckbo}<>$FORM{wrescheckbo}<>$FORM{rogo}<>$FORM{table}<>$FORM{table6}<>$FORM{table2}<>$FORM{table3}<>$FORM{table4}<>$FORM{koukoku}<>$FORM{rogosita}<>$FORM{newbo}<>$FORM{ibo}<>$FORM{nanashiita}<>$FORM{menuhyouji}<>$FORM{rankingbo}<>$FORM{headbo}<>$FORM{headsuubo}<>$FORM{headtablebo}<>";
close(LOG);

open(LOG,">>./board.txt");
print LOG"$board<>$name<>$FORM{oekaki}<>\n";
close(LOG);

$location="$cgizpath/megabbs.cgi?board=$board";
if($meta eq "はい"){
print "Content-type: text/html\n\n";
print<<"_EOF_";
<html>
<head>
<META HTTP-EQUIV="Refresh" CONTENT="0;URL=$location">
<title>自動ページ移動</title>
</head>
<body bgcolor=white>
<a href=http://www.megabbs.com>自動ページ移動中です。<br>
移動しない場合はこの文字列をクリックしてください。</a>
</body></html>
_EOF_
}else{
print "Content-type: text/html\n";
print "Location: $location\n\n";
}


}

#######デフォルト表示
if($new eq "はい"){$newcheck="CHECKED"}
if($imode eq "はい"){$icheck="CHECKED"}
if($ranking eq "はい"){$rankingcheck="CHECKED"}
if($head eq "はい"){$headcheck="CHECKED"}
$menuhyoujicheck="CHECKED";
if($trescheck eq "はい"){$trescheckcheck="CHECKED";}
if($hostrec eq "はい"){$hostreccheck="CHECKED";}
if($trescheck eq "はい"){$trescheckcheck="CHECKED";}
if($wrescheck eq "はい"){$wrescheckcheck="CHECKED";}
print <<"EOF";
<center><b>新規掲示板作成</b></center>
<form action="kanri.cgi" method="post" target="_blank">
  <input type=submit value="送信する" name="submit"><br><br>
掲示板タイプ
<select name=oekaki>
<option value=no>通常掲示板
<option value=yes>お絵かき掲示板
</select>
<br>
書き込み制限
<select name=nanashiita>
<option value=no>通常掲示板（固定あり名無しあり）
<option value=nanashi>名無しさん限定板（名前欄がなくなります）
<option value=kotei>名無しさんダメ板（名前記入しないとエラー）
<option value=cap>キャップのみ板（キャップ記入しないとエラー）
</select>
<br><br>
  板のフォルダ名
  <input type="text" name="board" size="30">
  <br>
  板の名前
  <input type="text" name="name" size="30">
  <br><br>
<font size=4><b>ここから下は設定しなくても支障ありません。</b></font><br><br>
    板の説明(タグ可)<br>
<textarea name=setumei cols="70" rows="5" wrap=off></textarea>
  <br>
  名前欄未記入時の名前(タグ可)（ex.名無しさん<br>
<textarea name=nanasi cols="50" rows="1">$nanashiname</textarea>
  <br>
  この板のbodyタグ(タグ可)<br>
  <textarea name=bodybo cols="50" rows="3">$body</textarea>
<br>
  投稿欄の上に挿入するタグ（たとえばロゴ、バナーなどを挿入すればいいです）<br>
<textarea name=rogo cols="100" rows="3">$rogo</textarea>
<br>
  投稿部分のtableタグ設定<br>
<textarea name=table cols="100" rows="3">$table</textarea>
<br>
  板メニュー\表\示部分のtableタグ設定<br>
<textarea name=table6 cols="100" rows="3">$table6</textarea>
<br>
  スレッド一覧部分のtableタグ設定<br>
<textarea name=table2 cols="100" rows="3">$table2</textarea>
<br>
  スレッド\表\示部分のtableタグ設定<br>
<textarea name=table3 cols="100" rows="3">$table3</textarea>
<br>
  次のページを見る\表\示部分のtableタグ設定<br>
<textarea name=table4 cols="100" rows="3">$table4</textarea>
<br>
  板メニューとスレッドメニューの間のタグ<br>
<textarea name=koukoku cols="100" rows="5">$koukoku</textarea>
<br>
  一番したに入れるタグ（広告とか？）<br>
<textarea name=rogosita cols="100" rows="3">$rogosita</textarea>
<br>
  一画面に\表\示するスレッド数
  <input type="text" name=sureddosuu value="$suresuu">
<br>
  メニューに\表\示するスレッド数
  <input type="text" name=menusureddosuu value="$menusuu">
<br>
  １スレッドのレス数
  <input type="text" name=resusuubo value="$resusuu">
<br>
  スレッド数制限
  <input type="text" name=sureseigenbo value="$sureseigen">
<br>
板メニューを\表\示するかどうか
<input type=checkbox name=menuhyouji value="はい" $menuhyoujicheck><br>
最新20件参加板にするかどうか
<input type=checkbox name=newbo value="はい" $newcheck><br>
imode版を作成するかどうか
<input type=checkbox name=ibo value="はい" $icheck><br>
板別ランキングに参加するかどうか
<input type=checkbox name=rankingbo value="はい" $rankingcheck><br>
ヘッドラインに参加するかどうか
<input type=checkbox name=headbo value="はい" $headcheck><br>
 ヘッドラインで\表\示するスレ数
  <input type="text" name=headsuubo value="$headsuu">
<br>
  ヘッドライン中のこの板のtableタグ設定<br>
<textarea name=headtablebo cols="100" rows="3">$headtable</textarea>
<br>
スレ立て時のホスト記録＆チェック（二重投稿チェック）をするかどうか
<input type=checkbox name=hostrecbo value="はい" $hostreccheck><br>
レス時の二重投稿チェックをするかどうか
<input type=checkbox name=wrescheckbo value="はい" $wrescheckcheck><br>
レス時の多重投稿チェックをするかどうか（スレッドの垣根を越えます
<input type=checkbox name=trescheckbo value="はい" $trescheckcheck><br>

    <input type=hidden name=mode value=itamake>
    <input type=hidden name=mode2 value=jikkou>
  <input type=hidden name=pass value=$FORM{pass}>
  <input type=submit value="送信する" name="submit">
  <input type=reset name=reset value=リセット>
  <br>
</form>
EOF

}

##################################################
#############☆(16)すべてを終了☆#################
##################################################
sub last{
if($FORM{mode2} eq ""){
print <<"_EOF_";
まじで終了しちゃうの？
<form action="kanri.cgi" method="post">
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=deldel>
<input type=hidden name=mode2 value=2>
<input type=submit value="まじまじ">
</form>
<form action="./kanri.cgi" method=post>
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=board>
<input type=submit value="冗談だよ、、、">
</form>
_EOF_
}
elsif($FORM{mode2} eq "2"){
print <<"_EOF_";
全部消えちゃうよ？
<form action="kanri.cgi" method="post">
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=deldel>
<input type=hidden name=mode2 value=3>
<input type=submit value="かまわないって">
</form>
<form action="./kanri.cgi" method=post>
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=board>
<input type=submit value="まじで！？やめるよ">
</form>
_EOF_
}
elsif($FORM{mode2} eq "3"){
if($cgizpath ne $htmlzpath){$zenbu="$cgizpathと$htmlzpath";}
else{$zenbu="$htmlzpath";}
print <<"_EOF_";
全部っていったって$zenbuの中だけだけどねでもキャップ情報とかもなくなるよ
<form action="kanri.cgi" method="post">
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=deldel>
<input type=hidden name=mode2 value=4>
<input type=submit value="　　うん　　">
</form>
<form action="./kanri.cgi" method=post>
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=board>
<input type=submit value="やばっ、、、エロ画像おいてたよそのフォルダに、、、">
</form>
_EOF_
}
elsif($FORM{mode2} eq "4"){
print <<"_EOF_";
このcgiも消えちゃうよログも消えちゃうよ本当にいいの？
<form action="kanri.cgi" method="post">
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=deldel>
<input type=hidden name=mode2 value=5>
<input type=submit value="いいっつってんだろ">
</form>
<form action="./kanri.cgi" method=post>
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=board>
<input type=submit value="あっログ保存するの忘れた！">
</form>
_EOF_
}

elsif($FORM{mode2} eq "5"){
if($cgizpath ne $htmlzpath){$zenbu="$cgizpathと$htmlzpath";}
else{$zenbu="$htmlzpath";}
print <<"_EOF_";
んじゃ本当に消すよ
<form action="kanri.cgi" method="post">
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=deldel>
<input type=hidden name=mode2 value=6>
<input type=submit value="消去！！">
</form>
<form action="./kanri.cgi" method=post>
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=board>
<input type=submit value="直前逃亡">
</form>
_EOF_
}
elsif($FORM{mode2} eq "6"){
&alldel(".");
&alldel("$htmlpath");
print "削除完了";
}


}



##################################################
################☆(17)各種設定☆##################
##################################################
sub config{
if($FORM{mode2} eq "jikkou"){
my(@tagok)=("subtitle","nanashiname","delmessage","ngword","rogo","table","table2","table3","table4","table6","readresbody","koukoku","readtitlebody","body","itenmessage","rogosita","headbody","headtable");
foreach(@tagok){
$FORM{$_} =~ s/&amp;/\&/g;
$FORM{$_} =~ s/&lt;/</g;
$FORM{$_} =~ s/&gt;/>/g;
$FORM{$_} =~tr/\x0D\x0A//d;
}
my(@suuji)=("resusuu","suresuu","menusuu","sureseigen","kaigyouseigen","shouryakuseigen","headsuu","jst");
foreach(@suuji){
if($FORM{$_}!~/^\d*$/){&error("数字で入力するところはきちんと数字で入力してください","no");}
}



$FORM{boardmenu} =~ s/&amp;/\&/g;
$FORM{boardmenu} =~ s/&lt;/</g;
$FORM{boardmenu} =~ s/&gt;/>/g;
$FORM{boardmenu} =~ s/\x0D\x0A/\n/g;
$FORM{boardmenu} =~ tr/\r/\n/;

#時間の計算
	if($FORM{jstmp} eq "+"){
		$formjst=$jst+($FORM{jstjikan}*60*60+$FORM{jsthun}*60);
	}else{
		$formjst=$jst-($FORM{jstjikan}*60*60+$FORM{jsthun}*60);
	}



	# 日時の取得
	$ENV{'TZ'} = "JST-9";
	($sec,$min,$hour,$mday,$mon,$year,$wday) = localtime($formjst+time);

	# 日時のフォーマット
	$date = sprintf("%04d/%02d/%02d(%s) %02d:%02d",
			$year+1900,$mon+1,$mday,('Sun','Mon','Tue','Wed','Thu','Fri','Sat')[$wday],$hour,$min);



if($version eq "1.6"){
                      srand();
                      $xx = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
               . "abcdefghijklmnopqrstuvwxyz"
               . "0123456789./";
           $salt = substr($xx, int(rand(64)), 1);
           $salt .= substr($xx, int(rand(64)), 1);
           $cpass = crypt($FORM{password}, $salt);
           }
           else{$cpass=$FORM{password};}
           
open(CONF,">./config.cgi")|| &error("config.cgiが開けません。","no");
print CONF "$FORM{sitename}\n$FORM{subtitle}\n$FORM{nanashiname}\n$FORM{delmessage}\n$FORM{resusuu}\n$FORM{suresuu}\n$FORM{menusuu}\n$FORM{sureseigen}\n$FORM{hostrec}\n$FORM{wrescheck}\n$FORM{trescheck}\n$FORM{new}\n$FORM{lockkey}\n$FORM{delcheck}\n$FORM{mailing}\n$FORM{mailto}\n$FORM{sendmail}\n$FORM{ng}\n$FORM{ngword}\n$FORM{namecolor}\n$FORM{capcolor}\n$FORM{sagecolor}\n$FORM{titlecolor}\n$FORM{body}\n$FORM{rogo}\n$FORM{table}\n$FORM{table2}\n$FORM{table3}\n$FORM{table4}\n$FORM{table6}\n$FORM{readresbody}\n$FORM{koukoku}\n$FORM{readtitlebody}\n$FORM{itenmessage}\n$cpass\n$FORM{htmlpath}\n$FORM{htmlzpath}\n$FORM{cgizpath}\n$FORM{kaigyouseigen}\n$FORM{shouryakuseigen}\n$FORM{countzpath}\n$FORM{rogosita}\n$version\n$FORM{imode}\n$FORM{ranking}\n$FORM{ipath}\n$FORM{head}\n$FORM{headsuu}\n$FORM{headbody}\n$FORM{headtable}\n$formjst\n$FORM{meta}\n";
close(CONF);

open(BOARD,">./boardmenu.txt")|| &error("boardmenu.txtが開けません。","no");
print BOARD "$FORM{boardmenu}";
close(BOARD);
}
open(CONF,"./config.cgi")|| &error("config.cgiが開けません。","no");
@conf=<CONF>;
close(CONF);
foreach(@conf){tr/\x0D\x0A//d;}
($sitename,$subtitle,$nanashiname,$delmessage,$resusuu,$suresuu,$menusuu,$sureseigen,$hostrec,$wrescheck,$trescheck,$new,$lockkey,$delcheck,$mailing,$mailto,$sendmail,$ng,$ngword,$namecolor,$capcolor,$sagecolor,$titlecolor,$body,$rogo,$table,$table2,$table3,$table4,$table6,$readresbody,$koukoku,$readtitlebody,$itenmessage,$pass,$htmlpath,$htmlzpath,$cgizpath,$kaigyouseigen,$shouryakuseigen,$countzpath,$rogosita,$version,$imode,$ranking,$ipath,$head,$headsuu,$headbody,$headtable,$jst,$meta)=@conf;

if($meta eq "はい"){$metacheck="CHECKED";}
else{$metanocheck="CHECKED";}
if($new eq "はい"){$newcheck="CHECKED";}
else{$newnocheck="CHECKED";}
if($hostrec eq "はい"){$hostreccheck="CHECKED";}
else{$hostrecnocheck="CHECKED";}
if($wrescheck eq "はい"){$wrescheckcheck="CHECKED";}
else{$wresnocheck="CHECKED";}
if($trescheck eq "はい"){$trescheckcheck="CHECKED";}
else{$tresnocheck="CHECKED";}
if($mailing eq "はい"){$mailcheck="CHECKED";}
else{$mailnocheck="CHECKED";}
if($lockkey eq "symlink"){$symcheck="CHECKED";}
elsif($lockkey eq "open"){$opencheck="CHECKED";}
else{$nocheck="CHECKED";}
if($delcheck eq "all"){$delcheckcheck="CHECKED";}
elsif($delcheck eq "cgi"){$delreadcheck="CHECKED";}
else{$delnocheck="CHECKED";}
if($mailing eq "はい"){$mailcheck="CHECKED";}
else{$mailnocheck="CHECKED";}
if($ranking eq "はい"){$rankcheck="CHECKED";}
else{$ranknocheck="CHECKED";}
if($imode eq "はい"){$icheck="CHECKED";}
else{$inocheck="CHECKED";}
if($head eq "はい"){$headcheck="CHECKED";}
else{$headnocheck="CHECKED";}


print <<"_EOF_";
<center><b>各種設定変更</b></center>
<form action="kanri.cgi" method="post">
  <input type=submit value="　変更　" name="submit">
  <input type=reset  value="リセット" name=reset>
<br><br>
☆パスワード<br>
  <input value="$FORM{pass}" name=password size=50><br><br>

☆スクリプトを置くフォルダからボードのindex.htmlをおくフォルダへの相対パス（相対パス）<br>
（通常は"."のままでいいです)(最後に/はいらないぞゴルァ)<br>
  <input value="$htmlpath" name=htmlpath size=50><br><br>

☆ボードのHTMLを作成する場所(絶対パス(最後に/はいらないぞゴルァ)）<br>
  <input value="$htmlzpath" name=htmlzpath size=50><br><br>

☆スクリプトを置く場所(絶対パス）(最後に/はいらないぞゴルァ)<br>
  <input value="$cgizpath" name=cgizpath size=50><br><br>

☆アクセスカウントスクリプト(count.cgi)を置く場所(絶対パス）(最後に/はいらないぞゴルァ)<br>
この設定がなぜあるかというとサーバーを二つで動かしているとき<br>
一つのアクセスカウントスクリプトでまとめる時に役立つ。（というか弐ch編者（俺）自身が使うので入れた）<br>
  <input value="$countzpath" name=countzpath size=50><br><br>

☆i-mode用のホームのアドレス<br>
  <input value="$ipath" name=ipath size=50><br><br>

☆サイト名<br>
  <input value="$sitename" name=sitename size=50><br><br>

☆時間設定<br>
現在の設定での現在の時間:$date<br>
  <select name=jstmp><option>-<option>+</select>
<input name=jstjikan size=3>時間
<input name=jsthun size=3>分<br><br>

☆locationヘッダーではなくMETAタグ吐き出しによるページ移動<br>
NTサーバーなどでlocationがうまく作動しない場合に”はい”にしてください<br>
  はい<INPUT TYPE=radio VALUE="はい" NAME="meta" $metacheck>　いいえ<INPUT TYPE=radio VALUE="いいえ" NAME="meta" $metanocheck><br><br>

☆板のサブタイトル(全板共通）（タグ可）<br>
  <textarea name=subtitle cols="50" rows="3">$subtitle</textarea><br><br>

☆名前欄未記入者ネーム（タグ可）（デフォルトです板ごとにも変えられます）<br>
  <textarea name=nanashiname cols="50" rows="1">$nanashiname</textarea><br><br>

☆削除メッセージ（タグ可）<br>
 <textarea name=delmessage cols="50" rows="1">$delmessage</textarea><br><br>

☆移転メッセージ（タグ可）<br>
 <textarea name=itenmessage cols="50" rows="1">$itenmessage</textarea><br><br>

☆スレッドが省略\表\示するときのレス数（index.html&readnextpage.cgi）<br>
  <input   value="$resusuu" name=resusuu><br><br>

☆1画面のスレッド数（index.html&readnextpage.cgi）<br>
（デフォルト）<br>
  <input   value="$suresuu" name=suresuu><br><br>

☆メニューに\表\示するスレッド数（index.html）<br>
（デフォルト）<br>
  <input   value="$menusuu" name=menusuu><br><br>

☆スレッド数制限<br><font size=2>
この数を超えるとlogディレクトリに一番下のログが移転されて<br>
logディレクトリの中にindex.htmlがつくられリスト化されます<br>
ご自分でログをDLして保存してください。（その際はindex.htmlを消してね<br></font>
（デフォルト）<br>
  <input   value="$sureseigen" name=sureseigen><br><br>

☆エラーの出る改行数（ここで設定した以上の改行数のレスをするとエラーがでます）<br>
  <input   value="$kaigyouseigen" name=kaigyouseigen><br><br>

☆省略する改行数<br>
（ここで設定した以上の改行数のレスをすると板ごとのトップのhtmlで省略されてしまいます。<br>
 しかしレスを全部読む部分ではきちんとすべて\表\示されます）<br>
  <input   value="$shouryakuseigen" name=shouryakuseigen><br><br>

☆スレ立て時のホスト記録＆チェック（二重投稿チェック）をするかどうか<br>
（デフォルト）<br>
はい<INPUT TYPE=radio VALUE="はい" NAME="hostrec" $hostreccheck>　いいえ<INPUT TYPE=radio VALUE="いいえ" NAME="hostrec" $hostrecnocheck><br><br>

☆レス時の二重投稿チェックをするかどうか<br>
（デフォルト）<br>
はい<INPUT TYPE=radio VALUE="はい" NAME="wrescheck" $wrescheckcheck>　いいえ<INPUT TYPE=radio VALUE="いいえ" NAME="wrescheck" $wresnocheck><br><br>

☆レス時の多重投稿チェックをするかどうか（スレッドの垣根を越えます<br>
（デフォルト）<br>
はい<INPUT TYPE=radio VALUE="はい" NAME="trescheck" $trescheckcheck>　いいえ<INPUT TYPE=radio VALUE="いいえ" NAME="trescheck" $tresnocheck><br><br>

☆最新20件を使うかどうか。(使わない場合はnew.cgiはサーバーにあげなくてもいいです。)<br>
  はい<INPUT TYPE=radio VALUE="はい" NAME="new" $newcheck>　いいえ<INPUT TYPE=radio VALUE="いいえ" NAME="new" $newnocheck><br><br>

☆i-mode版を使うかどうか。<br>
  はい<INPUT TYPE=radio VALUE="はい" NAME="imode" $icheck>　いいえ<INPUT TYPE=radio VALUE="いいえ" NAME="imode" $inocheck><br><br>

☆板別ランキングを使うかどうか。(使わない場合はcount.cgiはサーバーにあげなくてもいいです。)<br>
  はい<INPUT TYPE=radio VALUE="はい" NAME="ranking" $rankcheck>　いいえ<INPUT TYPE=radio VALUE="いいえ" NAME="ranking" $ranknocheck><br><br>

☆ヘッドラインを使うかどうか。<br>
  はい<INPUT TYPE=radio VALUE="はい" NAME="head" $headcheck>　いいえ<INPUT TYPE=radio VALUE="いいえ" NAME="head" $headnocheck><br><br>

☆ヘッドラインでの各板で\表\示するスレッド数（デフォルト）<br>
  <input value="$headsuu" name=headsuu><br><br>

☆ヘッドラインのbodyタグ設定<br>
<textarea name=headbody cols="100" rows="3">$headbody</textarea><br><br>

☆ヘッドラインのtableタグ設定（デフォルト）<br>
<textarea name=headtable cols="100" rows="3">$headtable</textarea><br><br>

☆ロックファイル（おかしいときは使わないにしてみてください）<br>
  symlink関数<INPUT TYPE=radio VALUE="symlink" NAME="lockkey" $symcheck>open関数<INPUT TYPE=radio VALUE="open" NAME="lockkey" $opencheck>　使用しない<INPUT TYPE=radio VALUE="no" NAME="lockkey" $nocheck><br><br>

☆削除チェックボックスをつけるかどうか<br>
すべてにつける<INPUT TYPE=radio VALUE="all" NAME="delcheck" $delcheckcheck><br>
readres.cgiのみにつける<INPUT TYPE=radio VALUE="cgi" NAME="delcheck" $delreadcheck><br>
つけない（allview.cgiからのみ）<INPUT TYPE=radio VALUE="no" NAME="delcheck" $delnocheck><br>
<br>

☆メールを転送するかどうか<br>
スレッドやレスがつけられるとメールが送られてきます。<br>
はい<INPUT TYPE=radio VALUE="はい" NAME="mailing" $mailcheck>　いいえ<INPUT TYPE=radio VALUE="いいえ" NAME="mailing" $mailnocheck><br><br>

☆メール転送先(メールを転送する場合）<br>
<INPUT  VALUE="$mailto" NAME="mailto" size=45><br><br>

☆sendmailパス(メールを転送する場合）<br>
<INPUT  VALUE="$sendmail" NAME="sendmail" size=70><br><br>

☆NGワード。コンマ(,)で区切ってください<br>
<INPUT  VALUE="$ng" NAME="ng" size="70"><br><br>

☆NGワードを伏せる文字列。（タグ可）<br>
<textarea name=ngword cols="50" rows="1">$ngword</textarea><br><br>

##########デザイン設定#########<br><br>

☆通常の名前の色<br>
<INPUT  VALUE="$namecolor" NAME="namecolor"><br><br>

☆キャップの色<br>
<INPUT  VALUE="$capcolor" NAME="capcolor"><br><br>

☆上げない書き込みのときの名前の色<br>
<INPUT  VALUE="$sagecolor" NAME="sagecolor"><br><br>

☆スレッドのタイトル色<br>
<INPUT  VALUE="$titlecolor" NAME="titlecolor"><br><br>

☆bodyタグ設定(デフォルト)<br>
<textarea name=body cols="100" rows="3">$body</textarea><br><br>

☆投稿欄の上に挿入するタグ（たとえばロゴ、バナーなどを挿入すればいいです）(デフォルト)<br>
<textarea name=rogo cols="100" rows="3">$rogo</textarea><br><br>

☆投稿部分のtableタグ設定(デフォルト)<br>
<textarea name=table cols="100" rows="3">$table</textarea><br><br>

☆板メニュー\表\示部分のtableタグ設定(デフォルト)<br>
<textarea name=table6 cols="100" rows="3">$table6</textarea><br><br>

☆スレッド一覧部分のtableタグ設定(デフォルト)<br>
<textarea name=table2 cols="100" rows="3">$table2</textarea><br><br>

☆スレッド\表\示部分のtableタグ設定(デフォルト)<br>
<textarea name=table3 cols="100" rows="3">$table3</textarea><br><br>

☆次のページを見る\表\示部分のtableタグ設定(デフォルト)<br>
<textarea name=table4 cols="100" rows="3">$table4</textarea><br><br>

☆レス全部読む(readres.cgi)のbodyタグ<br>
<textarea name=readresbody cols="100" rows="3">$readresbody</textarea><br><br>

☆過去ログメニュー(readtitle.cgi)のbodyタグ<br>
<textarea name=readtitlebody cols="100" rows="3">$readtitlebody</textarea><br><br>

☆板メニューとスレッドメニューの間のタグ(デフォルト)<br>
<textarea name=koukoku cols="100" rows="5">$koukoku</textarea><br><br>

☆一番したに入れるタグ（広告とか？）(デフォルト)<br>
<textarea name=rogosita cols="100" rows="3">$rogosita</textarea><br><br>

☆板メニューの中のタグ<br>
<textarea name=boardmenu cols="100" rows="30">
_EOF_
open(BOARD,"./boardmenu.txt");
while(<BOARD>){print;}
close(BOARD);

print <<"_EOF_";
</textarea><br><br>
<br>
<input type=hidden name=mode value=config>
<input type=hidden name=mode2 value=jikkou>
<input type=hidden name=pass value=$FORM{pass}>
  <input type=submit value="　変更　" name="submit">
  <input type=reset  value="リセット" name=reset>
_EOF_


}


##################################################
################☆(18)削除リスト☆################
##################################################
sub dellist{

if($FORM{mode2} eq "sure"){
open(LOG,"./dellist/$FORM{bo}_$FORM{time}a$FORM{mode3}.txt");
($datea,$name,$title,$msg,$no,$email)=split(/<>/,<LOG>);
close(LOG);
chomp($email);
if ($email ne "") {$name = "<a href=\"mailto\:$email\">$name</a>";}
print <<"EOF";
<DT>$no</a> 名前：<B>$name</B>投稿日：$datea<BR><DD>$msg<br><br>
EOF
open(LOG,"./dellist/$FORM{bo}_$FORM{time}b$FORM{mode3}.txt");
while(<LOG>){
chomp;
($datea,$name,$msg,$no,$email) = split /<>/;
if ($email ne "") {$name = "<a href=\"mailto\:$email\">$name</a>";}
print <<"EOF";
<DT>$no</a> 名前：<B>$name</B>投稿日：$datea<BR><DD>$msg<br><br>
EOF
}
close(LOG);

}
elsif($FORM{mode2} eq "resu"){
if($FORM{res} eq "1"){
open(LOG,"./dellist/$FORM{bo}_$FORM{time}a.txt");
($datea,$name,$title,$msg,$no,$email)=split(/<>/,<LOG>);
close(LOG);
chomp($email);
if ($email ne "") {$name = "<a href=\"mailto\:$email\">$name</a>";}
print <<"EOF";
<DT>$no</a> 名前：<B>$name</B>投稿日：$datea<BR><DD>$msg<br><br>
EOF
}
else{
open(LOG,"./dellist/$FORM{bo}_$FORM{time}b.txt");
while(<LOG>){
chomp;
($datea,$name,$msg,$no,$email) = split(/<>/,$_);
if($no eq $FORM{res}){
if ($email ne "") {$name = "<a href=\"mailto\:$email\">$name</a>";}
print <<"EOF";
<DT>$no</a> 名前：<B>$name</B>投稿日：$datea<BR><DD>$msg<br><br>
EOF
last;
}
}
close(LOG);
}

}


elsif($FORM{all} eq "すべて削除リストから削除"){

open(OEKAKI,"./del.lst");
while(<OEKAKI>){
my ($oekakiboard,$shurui,$oekakiresno,$oekakino)=(split /<>/)[0,6,8,10];
if($shurui eq "suredel"){unlink("$htmlpath//$oekakiboard/png/$oekakino.png");}
if($shurui eq "resudel"){unlink("$htmlpath//$oekakiboard/png/$oekakiresno.png");}
}
close(OEKAKI);
unlink("./del.lst");
opendir(DIR,"./dellist/");
foreach (grep !/(?:^\.\.?$|index.html)/,readdir DIR){unlink("./dellist/$_");}
closedir (DIR);
}
elsif($FORM{delete} eq "削除リストから削除"){
foreach(@del){
@delist=split /_/;
if($delist[0] eq "sure"){
open(LIST,"./del.lst");
open(TMP,">$tmpfile");
while(<LIST>){
($listbo,$listtime,$oekakino)=(split(/<>/))[0,1,10];
if($listtime ne $delist[2] || $listbo ne $delist[1]){print TMP;}
else{$oekakisinno=$oekakino;}
}
close(TMP);
close(LIST);
rename($tmpfile,"./del.lst")|| system("mv", $tmpfile,"./del.lst")|| &error("Rename error","no");
unlink("./dellist/$delist[1]_$delist[2]a$delist[3].txt");
unlink("./dellist/$delist[1]_$delist[2]b$delist[3].txt");
unlink("$htmlpath/$delist[1]/png/$oekakisinno.png");
}
elsif($delist[0] eq "resu"){
open(LIST,"./del.lst");
open(TMP,">$tmpfile");
while(<LIST>){
chomp;
($listbo,$listtime,$listno,$oekakino)=(split(/<>/))[0,1,2,8];
if($listtime ne $delist[2] || $listbo ne $delist[1] || $listno ne $delist[3]){print TMP "$_\n";}
else{$oekakisinno=$oekakino;}
}
close(TMP);
close(LIST);
rename($tmpfile,"./del.lst")|| system("mv", $tmpfile,"./del.lst")|| &error("Rename error","no");

if($delist[3] eq "1"){
unlink("./dellist/$delist[1]_$delist[2]a.txt");
unlink("$htmlpath/$delist[1]/png/$oekakisinno.png");
}
else{
open(LIST,"./dellist/$delist[1]_$delist[2]b.txt");
open(TMP,">$tmpfile");
$check=0;
while(<LIST>){
$listno=(split(/<>/))[3];
if($listno ne $delist[3]){print TMP;$check=1;}
}
close(TMP);
close(LIST);
rename($tmpfile,"./dellist/$delist[1]_$delist[2]b.txt")|| system("mv", $tmpfile,"./dellist/$delist[1]_$delist[2]b.txt")|| &error("Rename error","no");
if($check ne "1"){unlink("./dellist/$delist[1]_$delist[2]b.txt");}
}

}
elsif($delist[0] eq "iten"){
open(LIST,"./del.lst");
open(TMP,">$tmpfile");
while(<LIST>){
($listtime,$listbo)=(split(/<>/))[1,5];
if($listtime ne $delist[2] || $listbo ne $delist[1]){print TMP;}
}
close(TMP);
close(LIST);
rename($tmpfile,"./del.lst")|| system("mv", $tmpfile,"./del.lst")|| &error("Rename error","no");
}
}
}


elsif($FORM{remake} eq "元板に復旧する"){
foreach(@del){
@delist=split /_/;

if($delist[0] eq "sure"){
unless(-e "./board/$delist[1].txt"){push(@error,"すでに$delist[1]という板はありません。");}
else{
if($delist[3] eq "k"){$kokuchi="kanzen"}
else{$kokuchi="tuujou";}
open(LIST,"./del.lst");
open(TMP,">$tmpfile");
while(<LIST>){
($listbo,$listtime,$housiki,$kokuchit)=(split(/<>/))[0,1,6,8];
if($listtime ne $delist[2] || $listbo ne $delist[1] || $housiki ne "suredel" ||$kokuchit ne $kokuchi){print TMP;}
}
close(TMP);
close(LIST);
rename($tmpfile,"del.lst")|| system("mv", $tmpfile,"del.lst")|| &error("Rename error","no");


$sureapath="./dellist/$delist[1]_$delist[2]a$delist[3].txt";
$surebpath="./dellist/$delist[1]_$delist[2]b$delist[3].txt";
open(LOG,"$surebpath");
my($res)=0;
while(read LOG, $_, 1024) { 
    $resu += tr/\n//; 
}
close(LOG);
$resu++;
open(LOG,"$sureapath");
$sub=(split(/<>/,<LOG>))[2];
close(LOG);

@lockfile=("./lock/$delist[1].lock");
# ロック処理1
if ($lockkey eq 'symlink') { &lock1; }
elsif ($lockkey eq 'open') { &lock2; }

rename("$sureapath","$htmlpath/$delist[1]/txt/${delist[1]}_$delist[2]a.txt") ||  system("mv", "$sureapath", "$htmlpath/$delist[1]/txt/${delist[1]}_$delist[2]a.txt") || &error("Rename Error","lock");
rename("$surebpath","$htmlpath/$delist[1]/txt/${delist[1]}_$delist[2]b.txt") ||  system("mv", "$surebpath", "$htmlpath/$delist[1]/txt/${delist[1]}_$delist[2]b.txt") || &error("Rename Error","lock");

chmod("0666","$htmlpath/$delist[1]/txt/${delist[1]}_$delist[2]a.txt");
chmod("0666","$htmlpath/$delist[1]/txt/${delist[1]}_$delist[2]b.txt");
open(TMP,">$tmpfile")|| &error("$tmpfileが開けません。","lock");
open(NEW,"$htmlpath/$delist[1]/$delist[1]_newb.txt")|| &error("$htmlpath/$delist[1]/$delist[1]_newb.txtが開けません。","lock");
print TMP "$delist[2]\n$delist[2]<>$sub<>$resu\n";
while(<NEW>){
if(/^(.*)<>.*<>.*$/){
if($1 ne $delist[2] ){print TMP "$_";}
}
}
close(NEW);
print TMP "$delist[2]\n";
close(TMP);
rename($tmpfile,"$htmlpath/$delist[1]/$delist[1]_newb.txt")|| system("mv", $tmpfile, "$htmlpath/$delist[1]/$delist[1]_newb.txt") || &error("Rename Error","lock");
	# ロック解除
	foreach $lockfiles (@lockfile){
	if (-e "$lockfiles") { unlink($lockfiles); }
	}
}}


elsif($delist[0] eq "resu"){
if(!-e "./board/$delist[1].txt"){push(@error,"すでに$delist[1]という板はありません。");}
else{
open(LIST,"./del.lst");
open(TMP,">$tmpfile");
while(<LIST>){
chomp;
($listbo,$listtime,$listno)=(split(/<>/))[0,1,2];
if($listtime ne $delist[2] || $listbo ne $delist[1] || $listno ne $delist[3]){print TMP "$_\n";}
}
close(TMP);
close(LIST);
$sureapath="./dellist/$delist[1]_$delist[2]a.txt";
$rsureapath="$htmlpath/$delist[1]/txt/$delist[1]_$delist[2]a.txt";
$surebpath="./dellist/$delist[1]_$delist[2]b.txt";
$rsurebpath="$htmlpath/$delist[1]/txt/$delist[1]_$delist[2]b.txt";
if(!-e "$rsureapath"){push(@error,"すでに$delist[1]板の$oldtimeのスレッドはありません。");}
rename($tmpfile,"./del.lst")|| system("mv", $tmpfile,"./del.lst")|| &error("Rename error","no");


if($delist[3] eq "1"){
rename($sureapath,"$rsureapath")|| system("mv", $sureapath, "$rsureapath") || &error("Rename Error","lock");
}
else{

open(LIST,"./dellist/$delist[1]_$delist[2]b.txt");
open(TMP,">$tmpfile");
$check=0;
while(<LIST>){
$listno=(split(/<>/))[3];
if($listno ne $delist[3]){print TMP;$check=1;}
else{$oldcom=$_;}
}
close(TMP);
close(LIST);
rename($tmpfile,"./dellist/$delist[1]_$delist[2]b.txt")|| system("mv", $tmpfile,"./dellist/$delist[1]_$delist[2]b.txt")|| &error("Rename error","no");
if($check ne "1"){unlink("./dellist/$delist[1]_$delist[2]b.txt");}

@lockfile=("./lock/$delist[1].lock");
# ロック処理1
if ($lockkey eq 'symlink') { &lock1; }
elsif ($lockkey eq 'open') { &lock2; }

open(TMP,">$tmpfile");
open(SUREB,"$rsurebpath");
while(<SUREB>){
$oldno=(split(/<>/))[3];
if($oldno eq $delist[3]){print TMP "$oldcom";}
else{print TMP;}
}
close(SUREB);
close(TMP);
rename($tmpfile,"$rsurebpath")|| system("mv", $tmpfile,"$rsurebpath")|| &error("Rename error","lock");
	# ロック解除
	foreach $lockfiles (@lockfile){
	if (-e "$lockfiles") { unlink($lockfiles); }
	}
}

}
}

elsif($delist[0] eq "iten"){
open(LIST,"./del.lst");
open(TMP,">$tmpfile");
while(<LIST>){
($listbo,$listtime,$housiki)=(split(/<>/))[0,1,6];
if($listtime ne $delist[2] || $listbo ne $delist[1] || $housiki ne "sureiten"){print TMP;}
}
close(TMP);
close(LIST);
rename($tmpfile,"./del.lst")|| system("mv", $tmpfile,"./del.lst")|| &error("Rename error","no");


$sureapath="$htmlpath/$delist[3]/txt/$delist[3]_$delist[4]a.txt";
$surebpath="$htmlpath/$delist[3]/txt/$delist[3]_$delist[4]b.txt";
$rsureapath="$htmlpath/$delist[1]/txt/$delist[1]_$delist[2]a.txt";
$rsurebpath="$htmlpath/$delist[1]/txt/$delist[1]_$delist[2]b.txt";
$htmlpath="$htmlpath/$delist[3]/html/$delist[3]_$delist[4].html";
$tohtml="$htmlpath/$delist[1]/html/$delist[1]_$delist[2].html";
open(LOG,"$surebpath");
my($res)=0;
while(read LOG, $_, 1024) { 
    $resu += tr/\n//; 
}
close(LOG);
$resu++;
open(LOG,"$sureapath");
$sub=(split(/<>/,<LOG>))[2];
close(LOG);

@lockfile=("./lock/$delist[1].lock","./lock/$delist[3].lock");
# ロック処理1
if ($lockkey eq 'symlink') { &lock1; }
elsif ($lockkey eq 'open') { &lock2; }

rename("$sureapath","$rsureapath") ||  system("mv", "$sureapath", "$rsureapath") || &error("Rename Error","lock");
rename("$surebpath","$rsurebpath") ||  system("mv", "$surebpath", "$rsurebpath") || &error("Rename Error","lock");
rename("$htmlpath","$tohtml") || system("mv", "$htmlpath", "$tohtml") || &error("Rename Error","lock");

open(TMP,">$tmpfile")|| &error("$tmpfileが開けません。","lock");
open(NEW,"$htmlpath/$delist[1]/$delist[1]_newb.txt")|| &error("$htmlpath/$delist[1]/$delist[1]_newb.txtが開けません。","lock");
print TMP "$delist[2]\n$delist[2]<>$sub<>$resu\n";
while(<NEW>){
if(/^(.*)<>.*<>.*$/){
if($1 ne $delist[2] ){print TMP "$_";}
}
}
close(NEW);
print TMP "$delist[2]\n";
close(TMP);
rename($tmpfile,"$htmlpath/$delist[1]/${delist[1]}_newb.txt")|| system("mv", $tmpfile, "$htmlpath/$delist[1]/$delist[1]_newb.txt") || &error("Rename Error","lock");

open(TMP,">$tmpfile")|| &error("$tmpfileが開けません。","lock");
open(NEW,"$htmlpath/$delist[3]/$delist[3]_newb.txt")|| &error("$htmlpath/$delist[3]/$delist[3]_newb.txtが開けません。","lock");
print TMP "0001\n";
while(<NEW>){
if(/^(.*)<>.*<>.*$/){
if($1 ne $delist[4] ){print TMP;}
}
}
close(NEW);
print TMP "0001\n";
close(TMP);
rename($tmpfile,"$htmlpath/$delist[3]/$delist[3]_newb.txt")|| system("mv", $tmpfile, "$htmlpath/$delist[3]/$delist[3]_newb.txt") || &error("Rename Error","lock");
	# ロック解除
	foreach $lockfiles (@lockfile){
	if (-e "$lockfiles") { unlink($lockfiles); }
	}

}


}

}


foreach(@error){
print "$_<br>\n";
}

print <<"_EOF_";
<center><b>削除済みリスト</b></center><br>
<font size=2><center>
レス削除の場合は元のスレッドがスレッド削除されていなければ復旧。<br>
スレッド削除されていた場合はスレッドを復活してから復旧させてください。
</center></font>
<form action="kanri.cgi" method="post">
_EOF_
open(LIST,"./del.lst");
@alllist=<LIST>;
close(LIST);
foreach $list (sort @alllist){
@list=split /<>/,$list;

if($list[0] ne $oldboard){
open(BO,"./board/$list[0].txt");
$boardname=(split(/<>/,<BO>))[0];
close(BO);
print <<"_EOF_";
</table>
<b><font size=3>$boardname</font></b>
<table border=1>
<tr><th>スレッド名</th><th>チェック</th><th>削除日時</th><th>削除人</th><th>削除種類</th><th>NO.</th><th>削除メッセージ</th></tr>
_EOF_
}
if($list[1] ne $oldres){
print <<"_EOF_";
<tr><th><a href=./readres.cgi?bo=$list[0]&vi=$list[1] target=_blank>$list[7]</a></th>
_EOF_
}
else{print"<tr><td></td>";}
$oldres=$list[1];

$oldboard=$list[0];
if($list[6] eq "suredel"){
if($list[8] eq "tuujou"){$kokuchi="<br>通常告知";$k="s";}
else{$kokuchi="<br>告知無し";$k="k";}
if($list[9] eq "on"){$title="<br>タイトル残し";}
print"<td><input type=checkbox name=sure_$list[0]_$list[1]_$k value=check></td><td>$list[3]</td><td>$list[4]</td><td>スレッド削除$kokuchi</td><td></td><td>$list[5]</td><td><a href=\"./kanri.cgi?pass=$FORM{pass}&mode=dellist&mode2=sure&mode3=$k&bo=$list[0]&time=$list[1]\">見る</a></td></tr>\n";
}

elsif($list[6] eq "resudel"){
if($list[9] eq "tuujou"){$kokuchi="レス告知削除";}
else{$kokuchi="レス完全削除";}
print"<td><input type=checkbox name=resu_$list[0]_$list[1]_$list[2] value=check></td><td>$list[3]</td><td>$list[4]</td><td>$kokuchi</td><td>$list[2]</td><td>$list[5]</td><td><a href=\"./kanri.cgi?pass=$FORM{pass}&mode=dellist&mode2=resu&bo=$list[0]&time=$list[1]&res=$list[2]\">見る</a></td></tr>\n";
}


elsif($list[6] eq "sureiten"){
if($list[10] eq "tuujou"){$kokuchi="<br>通常告知";}
else{$kokuchi="<br>告知無し";}
if($list[11] eq "on"){$title="<br>タイトル残し";}
print"<td><input type=checkbox name=iten_$list[0]_$list[1]_$list[8]_$list[9] value=check></td><td>$list[3]</td><td>$list[4]</td><td>スレッド移転<br>$list[8]へ$kokuchi</td><td></td><td>$list[5]</td><td><a href=\"./readres.cgi?bo=$list[8]&vi=$list[9]\" target=\"_blank\">見る</a></td></tr>\n";
}

}





print <<"_EOF_";
</table>
<input type=submit name=delete value="削除リストから削除">
　　
<input type=submit name=all value="すべて削除リストから削除">
　　
<input type=submit name=remake value="元板に復旧する">
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=mode value=dellist>
</form>

_EOF_

}



##################################################
################☆(19)各種ツール☆################
##################################################
sub tool{

#カウントクリアー1.5
if($FORM{mode2} eq "countclear15"){alldel("./count","no");}

#設定変更
elsif($FORM{mode2} eq "settei"){
unless($FORM{mode3} eq ""){

my(@tagok)=("nanashiname","body","rogo","table","table6","table2","table3","table4","koukoku","rogosita","headtablebo");
foreach(@tagok){
$FORM{$_} =~ s/&amp;/\&/g;
$FORM{$_} =~ s/&lt;/</g;
$FORM{$_} =~ s/&gt;/>/g;
$FORM{$_}=~tr/\x0D\x0A//d;
}

opendir (DIR,"./board");
foreach $file (grep !/^\.\.?$/,readdir DIR) {
open(BOARD,"./board/$file");
($bbstitle,$setumei,$nanashiname,$body,$oekaki,$suresuu,$menusuu,$resusuu,$sureseigen,$hostrec,$trescheck,$wrescheck,$rogo,$table,$table6,$table2,$table3,$table4,$koukoku,$rogosita,$newbo,$ibo,$nanashiita,$menuhyouji,$rankingbo,$headbo,$headsuubo,$headtablebo)=split(/<>/,<BOARD>);
close(BOARD);
${$FORM{mode3}}=$FORM{$FORM{mode3}};


open(BBS,">./board/$file")|| &error("./board/$fileが開けません。","no");
print BBS "$bbstitle<>$setumei<>$nanashiname<>$body<>$oekaki<>$suresuu<>$menusuu<>$resusuu<>$sureseigen<>$hostrec<>$trescheck<>$wrescheck<>$rogo<>$table<>$table6<>$table2<>$table3<>$table4<>$koukoku<>$rogosita<>$newbo<>$ibo<>$nanashiita<>$menuhyouji<>$rankingbo<>$headbo<>$headsuubo<>$headtablebo<>";
close(BBS);
}
closedir(DIR);

open(CONF,"./config.cgi");
@conf=<CONF>;
close(CONF);
foreach(@conf){tr/\x0D\x0A//d;}
($sitename,$subtitle,$nanashiname,$delmessage,$resusuu,$suresuu,$menusuu,$sureseigen,$hostrec,$wrescheck,$trescheck,$new,$lockkey,$delcheck,$mailing,$mailto,$sendmail,$ng,$ngword,$namecolor,$capcolor,$sagecolor,$titlecolor,$body,$rogo,$table,$table2,$table3,$table4,$table6,$readresbody,$koukoku,$readtitlebody,$itenmessage,$pass,$htmlpath,$htmlzpath,$cgizpath,$kaigyouseigen,$shouryakuseigen,$countzpath,$rogosita,$version,$imode,$ranking,$ipath,$head,$headsuu,$headbody,$headtable,$jst,$meta)=@conf;
}

if($new eq "はい"){$newcheck="CHECKED"}
if($imode eq "はい"){$icheck="CHECKED"}
if($ranking eq "はい"){$rankingcheck="CHECKED"}
if($hostrec eq "はい"){$hostreccheck="CHECKED"}
if($trescheck eq "はい"){$trescheckcheck="CHECKED"}
if($wrescheck eq "はい"){$wrescheckcheck="CHECKED"}
if($head eq "はい"){$headcheck="CHECKED"}

print <<"_EOF_";
<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="nanasi">
<input type=hidden name=pass value=$FORM{pass}>
  名前欄未記入時の名前(タグ可)（ex.名無しさん
<br>
<textarea name=nanasi cols="50" rows="1">$nanashiname</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="body">
<input type=hidden name=pass value=$FORM{pass}>
  bodyタグ(タグ可)
<br>
  <textarea name=body cols="50" rows="3">$body</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="rogo">
<input type=hidden name=pass value=$FORM{pass}>
 投稿欄の上に挿入するタグ（たとえばロゴ、バナーなどを挿入すればいいです）
<br>
<textarea name=rogo cols="100" rows="3">$rogo</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="table">
<input type=hidden name=pass value=$FORM{pass}>
  投稿部分のtableタグ設定
<br>
<textarea name=table cols="100" rows="3">$table</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="table6">
<input type=hidden name=pass value=$FORM{pass}>
  板メニュー\表\示部分のtableタグ設定
<br>
<textarea name=table6 cols="100" rows="3">$table6</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="table2">
<input type=hidden name=pass value=$FORM{pass}>
  スレッド一覧部分のtableタグ設定
<br>
<textarea name=table2 cols="100" rows="3">$table2</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="table3">
<input type=hidden name=pass value=$FORM{pass}>
  スレッド\表\示部分のtableタグ設定
<br>
<textarea name=table3 cols="100" rows="3">$table3</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="table4">
<input type=hidden name=pass value=$FORM{pass}>
  次のページを見る\表\示部分のtableタグ設定
<br>
<textarea name=table4 cols="100" rows="3">$table4</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="koukoku">
<input type=hidden name=pass value=$FORM{pass}>
  板メニューとスレッドメニューの間のタグ
<br>
<textarea name=koukoku cols="100" rows="5">$koukoku</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="rogosita">
<input type=hidden name=pass value=$FORM{pass}>
  一番したに入れるタグ（広告とか？）
<br>
<textarea name=rogosita cols="100" rows="3">$rogosita</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="suresuu">
<input type=hidden name=pass value=$FORM{pass}>
  一画面に\表\示するスレッド数
<br>
  <input type="text" name=suresuu value="$suresuu">
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="menusuu">
<input type=hidden name=pass value=$FORM{pass}>
  メニューに\表\示するスレッド数
<br>
  <input type="text" name=menusuu value="$menusuu">
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="resusuu">
<input type=hidden name=pass value=$FORM{pass}>
  １スレッドのレス数
<br>
  <input type="text" name=resusuu value="$resusuu">
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="sureseigen">
<input type=hidden name=pass value=$FORM{pass}>
  スレッド数制限
<br>
  <input type="text" name=sureseigen value="$sureseigen">
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="menuhyouji">
<input type=hidden name=pass value=$FORM{pass}>
板メニューを\表\示するかどうか
<input type=checkbox name=menuhyouji value="はい" checked><br>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="newbo">
<input type=hidden name=pass value=$FORM{pass}>
最新20件参加板にするかどうか
<input type=checkbox name=newbo value="はい" $newcheck><br>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="ibo">
<input type=hidden name=pass value=$FORM{pass}>
imode版を作成するかどうか
<input type=checkbox name=ibo value="はい" $icheck><br>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="rankingbo">
<input type=hidden name=pass value=$FORM{pass}>
板別ランキングに参加するかどうか
<input type=checkbox name=rankingbo value="はい" $rankingcheck><br>
<input type=submit value="変更" name="submit">
</form>

<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="headbo">
<input type=hidden name=pass value=$FORM{pass}>
ヘッドラインに参加するかどうか
<input type=checkbox name=headbo value="はい" $headcheck><br>
<input type=submit value="変更" name="submit">
</form>

<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="headsuubo">
<input type=hidden name=pass value=$FORM{pass}>
ヘッドラインに\表\示するスレ数
<input type="text" name=headsuubo value="$headsuu">
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="headtablebo">
<input type=hidden name=pass value=$FORM{pass}>
ヘッドライン中に\表\示するtableタグ設定<br>
<textarea name=headtablebo cols="100" rows="3">$headtable</textarea>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="hostrec">
<input type=hidden name=pass value=$FORM{pass}>
スレ立て時のホスト記録＆チェック（二重投稿チェック）をするかどうか
<input type=checkbox name=hostrec value="はい" $hostreccheck>
<input type=submit value="変更" name="submit">
</form>


<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="wrescheck">
<input type=hidden name=pass value=$FORM{pass}>
レス時の二重投稿チェックをするかどうか
<input type=checkbox name=wrescheck value="はい" $wrescheckcheck>
<input type=submit value="変更" name="submit">
</form>

<form action="kanri.cgi" method="post">
<input type=hidden name=mode value="tool">
<input type=hidden name=mode2 value="settei">
<input type=hidden name=mode3 value="trescheck">
<input type=hidden name=pass value=$FORM{pass}>
レス時の多重投稿チェックをするかどうか（スレッドの垣根を越えます
<input type=checkbox name=trescheck value="はい" $trescheckcheck>
<input type=submit value="変更" name="submit">
</form>

_EOF_
}
#png見る
elsif($FORM{mode2} eq "png"){

if($FORM{delete} eq "削除"){
foreach(@del){
unlink("$htmlpath/$FORM{board}/png/$_.png");
}
}
elsif($FORM{toukou} eq "代理投稿"){
if($FORM{mode3} eq "toukou"){&toukou;}
else{
print<<"_EOF_";
複数選択した場合すべてのコメントは同じになります<br>
異なるコメントを出したい場合は一つずつ選択してください。<br>
<form action=kanri.cgi method=post target="_blank">
<input type=hidden name=mode value=tool>
<input type=hidden name=mode2 value=png>
<input type=hidden name=mode3 value=toukou>
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=board value=$FORM{board}>
コメントを絵の　上に<input type=radio name=jouge value="ue" CHECKED>　下に<input type=radio name=jouge value="sita">つける
<br>
題名：    <input  name=sub size="50" value="">
<br>
名前：<INPUT  NAME=name SIZE=20 VALUE="">
メール：<INPUT  NAME=email SIZE=20 VALUE="">
<input type=submit name=toukou value="代理投稿"><br>
<TEXTAREA NAME="com" COLS="80" ROWS="8" wrap="soft"></TEXTAREA>
<br>
_EOF_
foreach(@del){
print<<"_EOF_";
<img src="$htmlzpath/$FORM{board}/png/$_.png">
<input type=hidden name="$_" value="check">
_EOF_
}
print<<"_EOF_";

</form>
_EOF_
}
}else{
opendir(DIR,"$htmlpath/$FORM{board}/png/");
foreach $pngfile (grep !/^\.\.?$/,readdir DIR) {
$pngfile=~/^(.*)\.png$/;
$png{$1}="$pngfile";
}
closedir (DIR);

opendir(DIR,"$htmlpath/$FORM{board}/txt/");
foreach (grep !/^(?:\.\.?|.*b.txt)$/,readdir DIR) {
open(LOG,"$htmlpath/$FORM{board}/txt/$_");
$logno=(split /<>/,<LOG>)[7];
close(LOG);
delete $png{$logno};
}
closedir (DIR);

print<<"_EOF_";
<form action=kanri.cgi method=post>
<input type=hidden name=mode value=tool>
<input type=hidden name=mode2 value=png>
<input type=hidden name=pass value=$FORM{pass}>
<input type=hidden name=board value=$FORM{board}>

<center>
_EOF_

while(($key,$value)=each(%png)){
print<<"_EOF_";
<input type=checkbox name="$key" value="check"><br>
<img src="$htmlzpath/$FORM{board}/png/$value"><br><br>
_EOF_
}
print<<"_EOF_";
<input type=submit name="delete" value="削除">　
<input type=submit name=toukou value="代理投稿">
</center>
</form>
_EOF_
}
}

#パス暗号化
elsif($FORM{mode2} eq "angouka"){
if($version eq "1.6"){&error("すでに暗号化されています","no");}
           srand();
           $xx = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789./";
           $salt = substr($xx, int(rand(64)), 1);
           $salt .= substr($xx, int(rand(64)), 1);
           $cpass = crypt($pass, $salt);
open(CONF,">./config.cgi")|| &error("config.cgiが開けません。","no");
print CONF "$sitename\n$subtitle\n$nanashiname\n$delmessage\n$resusuu\n$suresuu\n$menusuu\n$sureseigen\n$hostrec\n$wrescheck\n$trescheck\n$new\n$lockkey\n$delcheck\n$mailing\n$mailto\n$sendmail\n$ng\n$ngword\n$namecolor\n$capcolor\n$sagecolor\n$titlecolor\n$body\n$rogo\n$table\n$table2\n$table3\n$table4\n$table6\n$readresbody\n$koukoku\n$readtitlebody\n$itenmessage\n$cpass\n$htmlpath\n$htmlzpath\n$cgizpath\n$kaigyouseigen\n$shouryakuseigen\n$countzpath\n$rogosita\n1.6\n$imode\n$ranking\n$ipath\n$head\n$head\n$headsuu\n$headbody\n$headtable\n$jst\n$meta\n";
close(CONF);
}

#バージョンアップ
elsif($FORM{mode2} eq "version"){
	if($htmlzpath ne $cgizpath){
		open BOARD,"./board.txt";
			while (<BOARD>){
				($board)=split /<>/;
				mkdir "$htmlpath/$board/txt",0777;
				mkdir "$htmlpath/$board/log",0777;
				mkdir "$htmlpath/$board/html",0777;
				rename ("new.txt","$htmlpath/new.txt") || &error("renameエラー","no");
				while(<$board/*>){rename ("$_","$htmlpath/$_") || &error("renameエラー","no") if not -d}
				while(<$board/txt//*>){rename ("$_","$htmlpath/$_") || &error("renameエラー","no") if not -d}
				while(<$board/log/*>){rename ("$_","$htmlpath/$_") || &error("renameエラー","no") if not -d}
				while(<$board/html/*>){rename ("$_","$htmlpath/$_") || &error("renameエラー","no") if not -d}
				alldel("$board");
			}
		close BOARD;
	}
}


print <<"_EOF_";
☆カウントデータのクリアー<br>
→→→→<a href="./kanri.cgi?pass=$FORM{pass}&mode=tool&mode2=countclear15">クリアー</a>
<br><br>

☆すべての板のリメイク＆リロード<br>
→→→→<a href="./allremake.cgi?pass=$FORM{pass}">allreload&allremake</a><br>
→→→→<a href="./allremake.cgi?pass=$FORM{pass}&remake=no">allreload</a>
<br><br>

☆すべての板の設定変更<br>
→→→→<a href="./kanri.cgi?pass=$FORM{pass}&mode=tool&mode2=settei">設定変更</a>
<br><br>

☆エラーなどで投稿されなかったpngデータを見る<br>
_EOF_
open(BOARD,"./board.txt");
while(<BOARD>){
($board,$bbstitle,$oekakiyes)=split/<>/;
if($oekakiyes eq "yes"){
print <<"_EOF_";
→→→→<a href="./kanri.cgi?pass=$FORM{pass}&mode=tool&mode2=png&board=$board">$bbstitle</a>
<br><br>
_EOF_
}
}
close(BOARD);
print <<"_EOF_";
☆バージョンアップコンバート<br>
→→→→<a href="./kanri.cgi?pass=$FORM{pass}&mode=tool&mode2=version">1.6x-1.7</a>
<br><br>

☆パスワードの暗号化<br>
→→→→<a href="./kanri.cgi?pass=$FORM{pass}&mode=tool&mode2=angouka">暗号化</a><br>
<font size="2">補足：一度暗号化したらもう元にもどせません。失敗したときのためにconfig.cgiをバックアップしときましょう。</font>
<br>
_EOF_




}


##################################################
#############☆(20)お絵かき投稿☆#################
##################################################
sub toukou{
        $name  = $FORM{'name'};
	$email = $FORM{'email'};
	$com   = $FORM{'com'};
	$board = $FORM{'board'};
	$sub   = $FORM{'sub'};
$com=~s/\x0D\x0A/<BR>/g;
$com=~s/\x0D/<BR>/g;
$com=~s/\x0A/<BR>/g;

#名前変換処理
if ($name eq ""){$name=$nanashiname;}
if($name=~/nanashisan/){
$namei = $name;
($name,$iro) = split(/,/,$namei,2);
	if ( 7 < length $iro  ) {&error("色指定が長すぎます","no");}
$name ="\<font color=$iro\>$nanashiname<\/font\>";
}

#キャップ処理
elsif ($name=~/^([^#]*)?#([^#]+)#?(.*)?$/)
{
open(USER,"./cap/$2.cgi")|| &error("キャップ使用方を確認してください.","no");
$name=<USER>;
close(USER);
$name ="\<font color=$capcolor\>$name\<\/font\>";
$name="$1$name$3";
}

@lockfile = ("./lock/$board.lock");
$lognewfile="$htmlpath/$board/${board}_newb.txt";
	# ロック処理
         if($lockkey eq 'symlink'){&lock1;}
         elsif($lockkey eq 'open'){&lock2;}

open(LOG,$lognewfile) || &error("$lognewfileが開けません","lock");
eval{flock(LOG,1);};
while(<LOG>) {$lognewsuu++;}
close(LOG);


	if ($sub eq "") {&error("タイトルが記入されていません","lock");}
        if(length $sub > 60){&error("タイトルが長すぎます","lock"); }


$loge=time;
foreach $pngno (@del){

while(-e "$htmlpath/$board/txt/${board}_${loge}a.txt"){$loge++;}

$writefile="$htmlpath/$board/txt/${board}_${loge}a.txt";
	open(OUTR,">$tmpfile") || &error("$tmpfileが開けません","lock");
	print OUTR "$loge\n";
	print OUTR "$loge<>$sub<>1\n";
	my ($count)=0;
	open(LOGNEW,$lognewfile) || &error("$lognewfileが開けません","lock");
	eval{flock(LOGNEW,1);};
        while(<LOGNEW>) {
	if($count >0 && $count < $lognewsuu-1){print OUTR "$_";}
	$count++;
			}
	close(LOGNEW);
        print OUTR "$loge\n";
	close(OUTR);

	chmod (0666,$tmpfile);
	rename ($tmpfile,$lognewfile) || system("mv", $tmpfile, $lognewfile)|| &error("Rename error","lock");
	if (-e $tmpfile) { unlink($tmpfile); }
$lognewsuu++;

if($FORM{jouge} eq "ue"){$toukoucom="$com<br>"."<img src=\"$htmlzpath/$FORM{board}/png/$pngno.png\" BORDER=0>";}
else{$toukoucom="<img src=\"$htmlzpath/$FORM{board}/png/$pngno.png\" BORDER=0><br>"."$com";}

open(LOCK,$lockfile[0]);
eval{flock(LOCK,2);};
	open(OUT,">$writefile") || &error("$writefileが開けません","lock");
	eval{flock(OUT,2);};
	print OUT "$date<>$name<>$sub<>$toukoucom<>1<>$email<><>$pngno<>\n";
	close(OUT);
close(LOCK);


###------html作成
$htm="$htmlpath/$board/html/${board}_${loge}.html";
if ($email ne "") {$name = "<a href=\"mailto\:$email\">$name</a>";}
open(HHH,">$htm");
eval{flock(HHH,2);};
if($delcheck eq "はい"){$checkbox="\<input type=checkbox name=1 value=del\>";}
print HHH<<"EOF";
<DT><a href="$cgizpath/readres.cgi?bo=$board&vi=$loge&rs=1&re=1&fi=no" target="_new">1</a><FONT color=$namecolor><B>　 $name</B></FONT>　 $date$checkbox<br>
<DD>$toukoucom
<hr>
EOF
close(HHH);
####-----html作成ここまで

}
$location = "$cgizpath/megabbs.cgi?board=$board";
	# ロック解除
	foreach $lockfiles (@lockfile){
	if (-e "$lockfiles") { unlink($lockfiles); }
	}
if($meta eq "はい"){
print "Content-type: text/html\n\n";
print<<"_EOF_";
<html>
<head>
<META HTTP-EQUIV="Refresh" CONTENT="0;URL=$location">
<title>自動ページ移動</title>
</head>
<body bgcolor=white>
<a href=http://www.megabbs.com>自動ページ移動中です。<br>
移動しない場合はこの文字列をクリックしてください。</a>
</body></html>
_EOF_
}else{
print "Content-type: text/html\n";
print "Location: $location\n\n";
}
}



##################################################
#############☆(21)ディレクトリ削除☆#############
##################################################
sub alldel {
	my($dir) = $_[0];
opendir(DIR,"$dir");
foreach (grep !/^\.\.?$/,readdir DIR) {
if(-e "$dir/$_/."){alldel("$dir/$_");}
unlink("$dir/$_");
}
closedir (DIR);
if($_[1] ne "no"){rmdir("$dir");}
}


##################################################
#####☆(21)ロックファイル（symlink関数）☆########
##################################################
sub lock1 {
	foreach $lockfiles (@lockfile){
	local($retry) = 5;
	while (!symlink(".",$lockfiles)) {
		if (--$retry <= 0) { &error("LOCK is BUSY","lock"); }
		sleep(1);
	}
}
}



##################################################
#####☆(22)ロックファイル（open関数）☆###########
##################################################
sub lock2 {
foreach $lockfiles (@lockfile){
	local($flag) = 0;
	foreach (1 .. 5) {
		if (-e $lockfiles) { sleep(1); }
		else {
			open(LOCK,">$lockfiles") || &error("Write Error : $lockfiles","lock");
			close(LOCK);
			$flag = 1;
			last;
		}
	}
	if ($flag == 0) { &error("LOCK is BUSY","lock"); }
}
}


##################################################
###############☆(23)エラー処理☆#################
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
#########################################################
####################------終了-------####################
#########################################################
exit;
