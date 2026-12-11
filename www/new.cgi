#!/usr/bin/perl
#↑サーバーの設定に合わせてね

#等幅でみてちょ（笑 (重要)
#デザイン崩れてても文句いわないでね(^_^;)
##############################################################
#                                                            #
#                  new.cgi ver1.69β1 by chiba                  #
#                      <最新20件CGI>                         #
#                                                            #
##############################################################

$cgi="new.cgi";
$ver="1.69β1";
#↑いじらないでね

######クレジット##################################################
# <ベース>                                                       #
# 2ch-Type BBS 2.1 build 2 Home: http://around.tripod.co.jp/     #
#                          Mail: mono@nihen.on.arena.ne.jp       #
##################################################################

#gzip圧縮送信を使う（管理CGIとかが真っ白に表示されたらこれを0にしてください）
#(1=圧縮する、0=圧縮しない）
$gzip=0;

#gzip圧縮するときのgzipのパス
$gzippath='/bin/gzip';
########目次########
#(01)目次
#(02)メインルーチン                          (本筋)
#(03)フォームのデコード                      (&decode)
#(04)投稿部分＆メニューのhtml作成            (&makehtmlhead)
#(05)スレッドのhtml作成                      (&makehtmlbody)
#(06)エラー処理                              (&error)
#(07)クッキーの取得                          (&get_cookie)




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
if($ENV{'HTTP_ACCEPT_ENCODING'}=~/gzip/ && $gzip == 1){
	print "Content-type: text/html\n";
	print "Content-encoding: gzip\n\n";
	open(STDOUT,"| $gzippath -1 -c");
}else{
	print "Content-type: text/html\n\n";
}
$HEAD=1;
# jcode.plのパス
require './jcode.pl';
&get_cookie;
&decode; #----------------------------------------フォームのデコード
if($FORM{i} eq "on"){&imode;}
else{
&makehtmlhead;#-----------------------------------投稿部分とかのHTML表示
&makehtmlbody;#-----------------------------------スレッドの内容のHTML表示
}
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
		$FORM{$name} = $value;
	}
}




##################################################
######☆(04)投稿部分＆メニューのhtml作成☆########
##################################################
sub makehtmlhead{
print <<"_EOF_";
<html><head>
<meta http-equiv="Content-Type" content="text/html; charset=x-sjis">
<title>最新20件 on $sitename</title>
<META HTTP-EQUIV="Cache-Control" CONTENT="no-cache">
<META HTTP-EQUIV="Pragma" CONTENT="no-cache">
</head>

$body
$rogo
$table<tbody><tr>
<td>
<table width="100%"  border="0" cellspacing="0" cellpadding="0">
  <tr>
    <td valign="top"><A href="#20">▲</A>00<A href="#1">▼</A><a name="0"><a name="21"><b>最新20件 on $sitename</b>$subtitle
</font></td>
    <td valign="top" align="right"> <a href="./new.cgi">リロード</a>　<A href="#20">▲</A>00<A href="#1">▼</A><a name="0"><a name="21"></td>
  </tr>
</table>
<BASEFONT SIZE=3 FACE="ＭＳ ゴシック">
</TD>
  </TR>

</TABLE>
</font>

$table6
  <TR>
    <TD colspan=2>
<font size=-1 color=$menufont>
_EOF_

open(MENU,"./boardmenu.txt");
while(<MENU>){print;}
close(MENU);

print <<"_EOF_";
</TD>
  </TR>
</TABLE>
</font>


$koukoku
_EOF_






print <<"_EOF_";
$table2
  <TR>
    <TD WIDTH="100%">
_EOF_





$lognewfile="$htmlpath/new.txt";
open(LOG,$lognewfile) || &error("Open Error : $lognewfile","lock");
while (<LOG>) {
chomp;
($board,$logg,$sub,$nototal,$cryptbo)=split /<>/;
$count++;

print <<"_EOF_";
<a href="./readres.cgi?bo=$board\&vi=$logg&rm=75" target="_blank"><b>$count</b>-</a><a href="#$count">$sub($nototal)</a>
／
_EOF_
}
close(LOG);

print <<"_EOF_";
<hr>
<a href="./new.cgi">リロード</a></b></font>
</TD>
  </TR>
</TABLE>
<br>


_EOF_

}


##################################################
#########☆(05)スレッドのhtml作成☆###############
##################################################
sub makehtmlbody {
$count=0;
open(LOG,$lognewfile) || &error("Open Error : $lognewfile","lock");
while(<LOG>){
chomp;
($board,$logg,$suba,$nototal,$cryptbo)=split /<>/;
$article="${board}_${logg}";
$count++;
$count2=$count-1;
$count3=$count+1;
$count4=sprintf("%02d","$count");
$ahtml="$htmlpath/$board/html/${board}_${logg}.html";
if(!$BBS{$board}){
	open BBS,"./board/$board.txt";
	($BBS{$board})=split(/<>/,<BBS>);
	close(BBS);
}
if(!$CRY{$board}){
	$CRY{$board}=$cryptbo;
}

if($delcheck eq "all"){
print <<"_EOF_";
<form action=./delete.cgi method=post>
<input type=hidden name=$logg value=del>
<input type=hidden name=res value=$logg>
<input type=hidden name=board value="$board">
_EOF_
}
print <<"_EOF_";
$table3<TR><TD>
<DL>
<A name=$count></A>
<table width="100%"cellpadding="1"><tr valign="top">
<td height="0"><A href="#$count2">▲</A>$count4<A href="#$count3">▼</A>
<B><FONT color="$titlecolor" size=+1>$suba</FONT></B>　($BBS{$board})
</td>
    <td height="0" align="right"><a href="./readres.cgi?bo=$board\&vi=$logg" target="_blank">全レス</a>　<a href="./readres.cgi?bo=$board\&vi=$logg\&rm=50" target="_blank">最新50件</a>　<a href="new.cgi">リロード</a>　<A href="#pagetop">トップ</A>  <A href="#$count2">▲</A>$count4<A href="#$count3">▼</A></td></tr></table>
<BASE target=_blank>
_EOF_

open(HHM,"$ahtml");
while(<HHM>){print;}
close(HHM);
if($delcheck eq "all"){
print <<"_EOF_";
<SELECT name="mode" >
<OPTION value="sakujo">削除
<OPTION value="iten">スレッド移転
<OPTION value="tobasu">スレッド削除
</SELECT>
<input type=submit value="実行" name="submit">
</form>
_EOF_
}
print <<"_EOF_";
<BASE target=_self>
<dd>
</form>
<form action="./megabbs.cgi" method="post">
<input type=hidden name=crypt value="$CRY{$board}">
<input type=hidden name=mode value="res">
<input type=hidden name=new value="on">
sage<input type="checkbox" name="sage" value="on">　
pre<input type="checkbox" name="pre" value="on">　
等幅<input type="checkbox" name="touhaba" value="on">　
書き込み後飛ぶ<input type="checkbox" name="jump" value="on">
<br>
名前<INPUT  NAME=name SIZE=20 VALUE="$COOKIE{NAME}">
メール：<INPUT  NAME=email SIZE=20 VALUE="$COOKIE{EMAIL}">

<br><textarea name=com cols="70" rows="5" wrap=off>
</textarea><br>
<input type=hidden name=board value="$board"><input type=hidden name=res value="$logg">
<input type=hidden name=file value="index.html"><input type=submit value="書き込む" name="submit">
　<a href=./readres.cgi?bo=$board\&vi=$logg target=_blank>レスを全部見る</a>
　<a href=./readres.cgi?bo=$board\&vi=$logg\&rm=100 target=_blank>最新レス100件</a>
　<a href=new.cgi>リロード</a>
　<a href=#pagetop>トップに戻る</A>
  <font size=-1>($article)</font>
<br><a href=$htmlzpath/$board/index.html target=_blank>$BBS{$board}に行く</a>
</TD></TR></table></form><br>
_EOF_
}
close(LOG);




print <<"_EOF_";
<p align="right"><a href="http://www.megabbs.com/megabbs/index.html">$cgi ver.$ver<br>
  (c)megabbs</a> (<a href="http://around.tripod.co.jp/">original</a>)</p>
</BODY>
</html>
_EOF_
}


##################################################
##################☆(06)i-mode☆##################
##################################################
sub imode{
open(LOGNEW,"new.txt");
print <<"_EOF_";
<html><head><title>$bbstitle</title></head><body>
<b>最新20件＠i</b><br>
<a href=$ipath>戻る</a>
<hr>
_EOF_
$count=0;
while(<LOGNEW>){
$count++;
chomp;
($iboard,$isureno,$isuresub,$iressuu)=split /<>/;
print  "<a href=$cgizpath/readres.cgi?i=on&vi=$isureno&bo=$iboard>$isuresub($iressuu)</a><br>";
}
close(LOGNEW);
print <<"_EOF_";
<hr>
<a href=$ipath>戻る</a>
</body></html>
_EOF_
}


##################################################
###############☆(07)エラー処理☆#################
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

##################################################
#############☆(08)クッキーの取得☆###############
##################################################
sub get_cookie {
    local($xx, $name, $value);
    for $xx (split(/; */, $ENV{'HTTP_COOKIE'})) {
        ($name, $value) = split(/=/, $xx);
        $COOKIE{$name} = $value;
    }
}
#########################################################
####################------終了-------####################
#########################################################
exit;
