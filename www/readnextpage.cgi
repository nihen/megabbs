#!/usr/bin/perl
#↑サーバーの設定に合わせてね

#等幅でみてちょ（笑 (重要)
#デザイン崩れてても文句いわないでね(^_^;)
##############################################################
#                                                            #
#                readnextpage.cgi ver1.69β1 by chiba           #
#                    <次のページを見る部分>                  #
#                                                            #
##############################################################

$cgi="readnextpage.cgi";
$ver="1.69β1";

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
###########目次###########
#(01)目次
#(02)メインルーチン                                (本筋)
#(03)エラー処理                                    (&error)
#(04)クッキーの取得                                (&get_cookie)




##################################################
############☆(02)メインルーチン☆################
##################################################
&get_cookie;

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

#クエリー表示・解析
if ($ENV{'REQUEST_METHOD'} eq "POST") {read(STDIN, $query_string, $ENV{'CONTENT_LENGTH'});}
else {$query_string = $ENV{'QUERY_STRING'};}
@a = split(/&/, $query_string);
foreach $a (@a) {
($name, $value) = split(/=/, $a);
$value =~ tr/+/ /;
$value =~ s/%([0-9a-fA-F][0-9a-fA-F])/pack('H2',$1)/eg;
$FORM{$name} = $value;
}

$board=$FORM{bo};

#板の設定ファイルを開く
open(BOARD,"./board/$FORM{bo}.txt")|| &error("./board/$board.txtが開けません","no");
($bbstitle,$setumei,$nanasi,$bodybo,$oekaki,$sureddosuu,$menusureddosuu,$resusuubo,$sureseigenbo,$hostrec,$trescheck,$wrescheck)=split(/<>/,<BOARD>);
close(BOARD);
$resusuu=$resusuubo || $resusuu;
$body=$bodybo || $body;

open CRYPT,"$htmlpath/$FORM{bo}/crypt.txt";
$boardcry=<CRYPT>;
close CRYPT;
$boardcry=~tr/\n//d;

print <<"EOF";
<html>
<head>
<meta http-equiv="Content-Type" content="text/html; charset=x-sjis">
<title>$bbstitle</title>
<meta http-equiv="pragma" content="no-cache">
<meta http-equiv="Cache-Control" content="no-cache">
</head>


$body
<a name="pagetop">
$table2  <TR>
    <TD WIDTH="100%">
<font color=green>
EOF




$lognewfile="$htmlpath/$FORM{bo}/$FORM{bo}_newb.txt";
open(LOG,$lognewfile) || &error("open Error : $lognewfile","no");
@lognew = <LOG>;
close(LOG);
$lognewsuu=@lognew-3;
if($FORM{ED} >= $lognewsuu){$edd=$lognewsuu+1;}
else{$edd=$FORM{ED};}
for ($FORM{ST}..$edd) {



($logg,$sub,$nototal)=split(/<>/,$lognew[$_]);
chop($nototal);
print <<"EOF";


<a href="./readres.cgi?bo=$FORM{bo}\&vi=$logg&rm=75" target="_blank"><b>$_</b>-</a><a href="#$_">$sub($nototal)</a>
／
EOF

}
$sa=$FORM{ED}-$FORM{ST};
$sttd=$FORM{ED}+1;
$eddd=$sttd+$sa;
print"</font><br><br>\n";
if($FORM{ED}<=$lognewsuu){print "<a href=\"./readnextpage.cgi?ST=$sttd&ED=$eddd&bo=$FORM{bo}\"><b>次のページを見る</a>\n";}
print <<"EOF";
<hr>
<a href="$cgizpath/readtitle.cgi?bo=$FORM{bo}&br=on" target="_blank">過去ログメニュ</a><a href="$cgizpath/readtitle.cgi?bo=$FORM{bo}" target="_blank">ー</a>
<a href="./readnextpage.cgi?ST=$FORM{ST}&ED=$FORM{ED}&bo=$FORM{bo}">リロード</a>　<a href="$htmlzpath/$FORM{bo}/index.html">この掲示板のトップへ戻る</a></b></font>
</TD>
  </TR>
</TABLE>
<br>
EOF



if($FORM{ED} >= $lognewsuu){$edd=$lognewsuu+1;}
else{$edd=$FORM{ED};}
for ($FORM{ST}..$edd){

($logg,$suba,$nototal)=split(/<>/,$lognew[$_]);
chomp($nototal);
$article="$FORM{bo}_$logg";
$ahtml="$htmlpath/$FORM{bo}/html/$FORM{bo}_$logg.html";
$_2=$_-1;$_3=$_+1;
$_b=$_;
$_b=sprintf("%02d",$_);

print <<"EOF";
$table3<TR><TD>
<DL>
<font color=black>
<A name=$_></A>

<table width="100%" border="0" cellspacing="0" cellpadding="1"><tr valign="top">
<td height="0"><A href="#$_2">▲</A>$_b<A href="#$_3">▼</A>
<B><FONT color="$titlecolor" size=+1>$suba</FONT></B></td>
EOF
if($delcheck eq "all"){
print <<"EOF";
<form action="./delete.cgi" method="post">
<input type=hidden name=$logg value=del>
<input type=hidden name=res value=$logg>
<input type=hidden name=board value="$board">
EOF
}
print <<"EOF";
    <td height="0" align="right"><a href="./readres.cgi?bo=$FORM{bo}\&vi=$logg" target="_blank">全レス</a>　<a href="./readres.cgi?bo=$FORM{bo}\&vi=$logg\&rm=50" target="_blank">最新50件</a>　<a href="index.html">リロード</a>　<A href="#pagetop">トップ</A>  <A href="#$_2">▲</A>$_b<A href="#$_3">▼</A></td></tr></table>
EOF

open(HHM,"$ahtml");
while(<HHM>){print;}
close(HHM);

if($delcheck eq "all"){
print <<"EOF";
<dd><SELECT name="mode" >
<OPTION value="sakujo">削除
<OPTION value="iten">スレッド移転
<OPTION value="tobasu">スレッド削除
</SELECT>
<input type=submit value="実行" name="submit">
</form>
EOF
}
print <<"EOF";
<br><form action="./megabbs.cgi" method="post">
<input type=hidden name=mode value="res">
<input type=hidden name=crypt value=$boardcry>
<br>
名前<INPUT  NAME=name SIZE=20 VALUE="$COOKIE{NAME}">
メール<INPUT  NAME=email SIZE=20 VALUE="$COOKIE{EMAIL}">
sage <input type="checkbox" name="sage" value="on">
PRE <input type="checkbox" name="pre" value="on">

<br><textarea name=com cols="70" rows="5" wrap=off>
</textarea><br>
<input type=hidden name=board value="$FORM{bo}"><input type=hidden name=res value="$logg">
<input type=hidden name=file value="index.html"><input type=submit value="書き込む" name="submit">
　<a href="./readres.cgi?bo=$FORM{bo}\&vi=$logg"target="_blank">レスを全部見る</a>
　<a href="./readres.cgi?bo=$FORM{bo}\&vi=$logg\&rm=100"target="_blank">最新レス100件</a>
　<a href="./readnextpage.cgi?ST=$FORM{ST}&ED=$FORM{ED}&bo=$FORM{bo}">リロード</a>
　<a href="#pagetop">トップに戻る</A>  <font size=-1>($article)</font>
　<a href="$htmlzpath/$FORM{bo}/index.html">この掲示板のトップへ戻る</a>
</font></TD></TR></table>
</form>
EOF
}

if($FORM{ED}<=$lognewsuu){
print<<"_EOF_";
$table4
<tr><td><a href="./readnextpage.cgi?ST=$sttd&ED=$eddd&bo=$FORM{bo}"><b>次のページを見る</a></TD></TR></TABLE>
<br>
_EOF_
}
print<<"_EOF_";
<p align="right"><a href="http://www.megabbs.com/megabbs/index.html">$cgi ver.$ver<br>
  (c)megabbs</a> (<a href="http://around.tripod.co.jp/">original</a>)</p>
</body></html>
_EOF_





##################################################
###############☆(03)エラー処理☆#################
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
#############☆(04)クッキーの取得☆###############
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
