#!/usr/bin/perl
#↑サーバーの設定に合わせてね

#等幅でみてちょ（笑 (重要)
#デザイン崩れてても文句いわないでね(^_^;)
##############################################################
#                                                            #
#                allremake.cgi ver1.69β1 by chiba              #
#                      <allhtml更新部分>                     #
#                                                            #
##############################################################


$cgi="allremake.cgi";
$ver="1.69β1";


###########目次###########
#(01)目次
#(02)メインルーチン                                     (本筋)
#(03)フォームのデコード                                 (&decode)
#(04)投稿部分＆メニューのhtml作成                       (&makehtmlhead)
#(05)スレッドのhtml作成                                 (&makehtmlbody)
#(06)ロックファイル（symlink関数）                      (&lock1)
#(07)ロックファイル（open関数）                         (&lock2)
#(08)エラー処理                                         (&error)
#(09)リメイク処理                                       (&remake)
#(10)スレッドのhtmlのリメイク                           (&remakehtml)
#(11)i-mode                                             (&imode)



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

&decode;#----------------------------------------フォームのデコード
$st=$FORM{st}+5;
           $salt = substr($pass, 0, 2);
if (($version eq "1.6") && ($pass ne crypt($FORM{pass}, $salt)) || ($version ne "1.6") && ($pass ne $FORM{pass})){&error("パスワードが違います","no"); }
open(ALLBOARD,"board.txt");

while(<ALLBOARD>){
($board,$itenyes)=(split /<>/)[0,3];
if($itenyes eq "yes"){$countbo--;}
if($FORM{st} <= $countbo && $st > $countbo && $itenyes ne "yes"){


# ロックファイル名
@lockfile = ("./lock/$board.lock");
$lognewfile="$htmlpath/$board/${board}_newb.txt";
	# ロック処理
         if($lockkey eq 'symlink'){&lock1;}
         elsif($lockkey eq 'open'){&lock2;}

if($FORM{remake} ne "no"){&remake;}
else{
open(LOG,"$htmlpath/$board/${board}_newb.txt") || &error("$htmlpath/$board/${board}_newb.txtが開けません","lock");
eval{flock(LOG,1);};
while(<LOG>) {$lognewsuu++;}
close(LOG);
}

#板の設定ファイルを開く
open(BOARD,"./board/$board.txt")|| &error("./board/$board.txtが開けません","no");
($bbstitle,$setumei,$nanashiname,$bodybo,$oekaki,$sureddosuu,$menusureddosuu,$resusuubo,$sureseigenbo,$hostrec,$trescheck,$wrescheck,$rogobo,$tablebo,$table6bo,$table2bo,$table3bo,$table4bo,$koukokubo,$rogositabo,$newbo,$ibo,$nanashiita,$menuhyouji,$rankingbo,$headbo,$headsuubo,$headtablebo)=split(/<>/,<BOARD>);
close(BOARD);

$resusuu=$resusuubo || $resusuu;
$suresuu=$sureddosuu || $suresuu;
$menusuu=$menusureddosuu || $menusuu;
$sureseigen=$sureseigenbo || $sureseigen;
$body=$bodybo || $body;
$table=$tablebo || $table;
$table6=$table6bo || $table6;
$table2=$table2bo || $table2;
$table3=$table3bo || $table3;
$table4=$table4bo || $table4;


&makehtmlhead;#-----------------------------------投稿部分とかのHTML作成
&makehtmlbody;#-----------------------------------スレッドの内容のHTML作成
if($imode eq "はい"){&imode;}
	# ロック解除
	foreach $lockfiles (@lockfile){
	if (-e "$lockfiles") { unlink($lockfiles); }
	}
push(@board,"${board}_$bbstitle");
}
elsif($st < $countbo){
print "Content-type: text/html;charset=x-sjis\n\n";
foreach(@board){
($board,$bbstitle)=split /_/;
print "<a href=\"$htmlzpath/$board/index.html\" target=\"_blank\">$bbstitle</a><BR>";
}

print <<"_EOF_";
上記の板をリロード&リメイクしました
<a href="./allremake.cgi?pass=$FORM{pass}&st=$st&remake=$FORM{remake}">次に進む</a>
_EOF_
close(ALLBOARD);
exit;
}

$countbo++;
}
close(ALLBOARD);
$location="$cgizpath/kanri.cgi?mode=tool&pass=$FORM{pass}";
if($meta eq "はい"){
print "Content-type: text/html;charset=x-sjis\n\n";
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
print "Content-type: text/html;charset=x-sjis\n";
print "Location: $location\n\n";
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
		$FORM{$name} = $value;
	}
	# 一時ファイルを定義
	$temp = "$$";
	if ($temp eq '') {
		srand;
		$temp = 1000000000000000 * rand;
	}
	$tmpfile = "$temp" . '.tmp';
}






##################################################
######☆(06)投稿部分＆メニューのhtml作成☆########
##################################################
sub makehtmlhead{
open CRYPT,"$htmlpath/$board/crypt.txt";
$boardcry=<CRYPT>;
close CRYPT;
$boardcry=~tr/\n//d;

$write_html="$htmlpath/$board/index.html";
$ST=$suresuu+1;
$ED=$suresuu+$suresuu;

open(HTML,">$write_html");

eval{flock(HTML,2);};

print HTML<<"_EOF_";
<html><head>
<meta http-equiv="Content-Type" content="text/html; charset=x-sjis">
<META HTTP-EQUIV="Cache-Control" CONTENT="no-cache">
<META HTTP-EQUIV="Pragma" CONTENT="no-cache">
<SCRIPT LANGUAGE="JavaScript">
<!--
Name = getCookie("NAME");
Mail = getCookie("EMAIL");
function getCookie(key,	 tmp1, tmp2, xx1, xx2, xx3) {
	tmp1 = " " + document.cookie + ";";
	xx1 = xx2 = 0;
	len = tmp1.length;
	while (xx1 < len) {
		xx2 = tmp1.indexOf(";", xx1);
		tmp2 = tmp1.substring(xx1 + 1, xx2);
		xx3 = tmp2.indexOf("=");
		if (tmp2.substring(0, xx3) == key) {
			return(unescape(tmp2.substring(xx3 + 1, xx2 - xx1 - 1)));
		}
		xx1 = xx2 + 1;
	}
	return("");
}
// -->
</SCRIPT>
<title>$bbstitle</title>
</head>
$body
_EOF_
if ($imode eq "はい" && $ibo eq "はい"){
print HTML<<"_EOF_";
<a href=$htmlzpath/$board/i/>i-mode</a>
_EOF_
}
print HTML<<"_EOF_";
$rogobo
$table<tbody><tr>
<td>
<table width=100% border=0>
  <tr>
    <td valign=top nowrap><a name=#top></a><A href=#20>▲</A>00<A href=#1>▼</A><a name=0><a name=21><b>$bbstitle</b>$subtitle<br>
 $setumei
</font></td>
    <td valign=top align=right nowrap> <a href=./index.html>リロード</a>　<A href=#20>▲</A>00<A href=#1>▼</A><a name=pagetop><a name=0><a name=21>
</td>
  </tr>
</table>
<BASEFONT SIZE=3 FACE="ＭＳ ゴシック">
_EOF_
if($oekaki eq "yes"){
print HTML <<"_EOF_";
<font size=6>
<center><a href=$cgizpath/oekakimega.cgi?board=$board&mode=oekaki><b>お絵かきする</b></a>
</center></font>
<br>
_EOF_
}
else{
print HTML <<"_EOF_";
<form action=$cgizpath/megabbs.cgi method="POST">
<input type=hidden name=crypt value=$boardcry>
<input type=hidden name=mode value=regist>
<input type=hidden name=board value=$board>
pre<input type=checkbox name=pre value=on>　
等幅<input type=checkbox name=touhaba value=on>
<br>
題名：    <input name=sub size=50>
<br>
_EOF_
if($nanashiita ne "nanashi"){
print HTML <<"_EOF_";
名前：
<SCRIPT Language="JavaScript">
<!--
document.write("<INPUT NAME=name SIZE=20 VALUE=",Name , ">メール：<INPUT  NAME=email SIZE=20 VALUE=",Mail , ">");
// --></SCRIPT>
<NOSCRIPT><INPUT  NAME=name SIZE=20 >メール：<INPUT  NAME=email SIZE=20 ></NOSCRIPT>
<br>
_EOF_
}
print HTML <<"_EOF_";
    <TEXTAREA NAME=com COLS=80 ROWS=8 wrap=soft></TEXTAREA><br>
<input type=submit value=スレッドを立てる name=submit>
<hr><b>

_EOF_
}
$bbstitleb=$bbstitle;
$htmlzpathb=$htmlzpath;
$bbstitleb =~ s/([^\w ])/'%' . unpack('H2', $1)/eg;
$bbstitleb =~ tr/ /+/;
$htmlzpathb =~ s/([^\w ])/'%' . unpack('H2', $1)/eg;
$htmlzpathb =~ tr/ /+/;
print HTML<<"_EOF_";
<font size=2>板が壊れているときなどは<a href=$cgizpath/megabbs.cgi?board=$board&remake=no>ここ</a>をクリックしてください
_EOF_
if ($ranking eq "はい" && $rankingbo eq "はい"){
print HTML<<"_EOF_";
<img src=$countzpath/count.cgi?board=$board&bbstitle=$bbstitleb&htmlzpath=$htmlzpathb><br>
<a href=$countzpath/count.cgi>板別Ranking</a>
_EOF_
}
else{print HTML "<br>";}
if($new eq "はい" && $newbo eq "はい"){
print HTML<<"_EOF_";
<a href=$cgizpath/new.cgi>最新20件 on $sitename</a><a href=$cgizpath/new.cgi?i=on>(i)</a>　
_EOF_
}
print HTML<<"_EOF_";
<a href=$cgizpath/readnextpage.cgi?ST=$ST&ED=$ED&bo=$board>次のページを見る</a>　
<a href=$cgizpath/readtitle.cgi?bo=$board&br=on target=_blank>過去ログメニュ</a><a href=$cgizpath/readtitle.cgi?bo=$board target=_blank>ー</a>
　<a href=./index.html>リロード</a></b>
</TD>
  </TR>

</TABLE>
</font>

</form>
_EOF_
if($menuhyouji eq "はい"){
print HTML<<"_EOF_";
$table6
  <TR>
    <TD>

_EOF_

open(MENU,"./boardmenu.txt");
while(<MENU>){print HTML;}
close(MENU);

print HTML<<"_EOF_";
</TD>
  </TR>
</TABLE>
<center>
<script language=JavaScript1.2
src=http://www.maido3click.com/2ch/code.cgi?bbs=$FORM{board}_mega></script>
</center>
_EOF_
}
print HTML<<"_EOF_";
$koukokubo
$table2
  <TR>
    <TD WIDTH="100%">
_EOF_


my($count)=0;

open(LOGNEW,$lognewfile) || &error("$lognewfileが開けません","lock");
eval{flock(LOGNEW,1);};
if($lognewsuu-2 > $menusuu){$fileend=$menusuu;}
else{$fileend=$lognewsuu-2;}
while($logfile=<LOGNEW>) {
if($count > 0 && $count <= $fileend){
$logfile=~tr/\x0D\x0A//d;
($logg,$sub,$nototal)=split(/<>/,$logfile);

if ($count < $suresuu){

print HTML<<"_EOF_";
<a href=$cgizpath/readres.cgi?bo=$board\&vi=$logg&rm=100 target=_blank><b>$count</b>-</a><a href=#$count>$sub($nototal)</a>/
_EOF_
}

elsif ($count == $suresuu){

print HTML<<"_EOF_";
<a href=$cgizpath/readres.cgi?bo=$board\&vi=$logg&rm=100 target=_blank><b>$count</b>-</a><a href=#$count>$sub($nototal)</a>
<hr>
<font size=-1>
<base target=_blank>
_EOF_
}



else{
print HTML<<"_EOF_";
<a href=$cgizpath/readres.cgi?bo=$board\&vi=$logg&rm=100>$count-$sub($nototal)</a>/
_EOF_
}
}
$count++;
}

print HTML<<"_EOF_";
</font>
<base target=_self>
<form action=$cgizpath/search.cgi method=POST>
<hr><b>
<font size=2>
<a href=$cgizpath/readnextpage.cgi?ST=$ST&ED=$ED&bo=$board>次のページを見る</a>　
<a href=$cgizpath/readtitle.cgi?bo=$board&br=on target=_blank>過去ログメニュ</a><a href=$cgizpath/readtitle.cgi?bo=$board target=_blank>ー</a>　
<a href=./index.html>リロード</a></b>
　全文検索
<input name=word>
<input type=hidden name=board value=$board>
<input type=submit value=検索する name=submit>
</font>
</TD>
  </TR>
</TABLE>
</form>
<br>


_EOF_

}








##################################################
#########☆(07)スレッドのhtml作成☆###############
##################################################
sub makehtmlbody {
seek(LOGNEW,0,0);
my($count)=0;
if($lognewsuu-2 > $suresuu-1){$fileend=$suresuu;}
else{$fileend=$lognewsuu-2;}
while(<LOGNEW>){
if($count > 0 && $count <= $fileend){
tr/\x0D\x0A//d;
($logg,$suba,$nototal)=split /<>/;

$article="${board}_${logg}";
$ahtml="$htmlpath/$board/html/${board}_${logg}.html";
unless(-e "$ahtml"){&remakehtml;}

$count2=$count-1;
$count3=$count+1;
$count4=sprintf("%02d",$count);
if($delcheck eq "all"){
print HTML<<"_EOF_";
<form action=$cgizpath/delete.cgi method=post>
<input type=hidden name=res value=$logg>
<input type=hidden name=$logg value=del>
<input type=hidden name=board value=$board>
_EOF_
}
print HTML<<"_EOF_";
$table3<TR><TD>
<DL>
<A name=$count></A>
<table width=100% cellpadding=1><tr valign=top>
<td nowrap><A href=#$count2>▲</A>$count4<A href=#$count3>▼</A>
<B><FONT color=$titlecolor size=+1>$suba</FONT></B>

</td>
    <td nowrap align=right><a href=$cgizpath/readres.cgi?bo=$board\&vi=$logg target=_blank>全レス</a>　<a href=$cgizpath/readres.cgi?bo=$board\&vi=$logg\&rm=50 target=_blank>最新50件</a>　<a href=index.html>リロード</a>　<A href=#pagetop>トップ</A>  <A href=#$count2>▲</A>$count4<A href=#$count3>▼</A></td></tr></table>
<base target=_blank>
_EOF_

open(HHM,"$ahtml");
while(<HHM>){print HTML;}
close(HHM);

if($delcheck eq "all"){
print HTML<<"_EOF_";
<br>
<SELECT name=mode>
<OPTION value=sakujo>削除
<OPTION value=iten>スレッド移転
<OPTION value=tobasu>スレッド削除
</SELECT>
<input type=submit value=実行 name=submit>
</form>
_EOF_
}
print HTML<<"_EOF_";
<base target=_self>
<dd>
<form action=$cgizpath/megabbs.cgi method=post>
<input type=hidden name=crypt value=$boardcry>
<input type=hidden name=mode value=res>
sage<input type=checkbox name=sage value=on>　
pre<input type=checkbox name=pre value=on>　
等幅<input type=checkbox name=touhaba value=on>
_EOF_

if($nanashiita ne "nanashi"){
print HTML <<"_EOF_";
<br>
名前
<SCRIPT Language="JavaScript">
<!--
document.write("<INPUT NAME=name SIZE=20 VALUE=",Name , ">メール：<INPUT  NAME=email SIZE=20 VALUE=",Mail , ">");
// --></SCRIPT>
<NOSCRIPT><INPUT NAME=name SIZE=20 >メール：<INPUT  NAME=email SIZE=20 ></NOSCRIPT>
_EOF_
}
print HTML <<"_EOF_";
<br><textarea name=com cols=70 rows=5 wrap=off>
</textarea><br>
<input type=hidden name=board value=$board><input type=hidden name=res value=$logg>
<input type=hidden name=file value=index.html>
<input type=submit value=書き込む name=submit>
　<a href=$cgizpath/readres.cgi?bo=$board\&vi=$logg target=_blank>レスを全部見る</a>
　<a href=$cgizpath/readres.cgi?bo=$board\&vi=$logg\&rm=100 target=_blank>最新レス100件</a>
　<a href=index.html>リロード</a>
　<a href=#pagetop>トップに戻る</A>
  <font size=-1>($article)</font>
</TD></TR></table></TD></TR></table></form><br>
_EOF_
}
$count++;
}




print HTML<<"_EOF_";
$table4
  <TR>
    <TD WIDTH=100%><a href=$cgizpath/readnextpage.cgi?ST=$ST&ED=$ED&bo=$board><b>次のページを見る</b></a></TD>
  </TR>
</TABLE>
$rogositabo
<p align=right><a href=http://www.megabbs.com/megabbs/index.html>$cgi ver.$ver<br>
  (c)megabbs</a> (<a href=http://around.tripod.co.jp/>original</a>)
_EOF_
if($oekaki eq "yes"){
print HTML <<"_EOF_";
  <TABLE align=right>
        <TR>
          <TH COLSPAN=2>
            お絵かきしぃ掲示板PaintBBS
            </DIV>
          </TH>
        </TR>
        <TR>
          <TD>
            Client Program
          </TD>
          <TD>
            <A href=http://www1.harenet.ne.jp/~shirato/>しぃちゃん</A>
          <TD>
        </TR>
        <TR>
          <TD>
            Server Program
          </TD>
          <TD>
            <A href=http://www.ax.sakura.ne.jp/~aotama/>藍珠</A>
          </TD>
        </TR>
      </TABLE>
_EOF_
}
print HTML<<"_EOF_";
</p></BODY>
</html>
_EOF_


close(HTML);


}



##################################################
#####☆(06)ロックファイル（symlink関数）☆########
##################################################
sub lock1 {
	foreach $lockfiles (@lockfile){
	local($retry) = 10;
	while (!symlink(".",$lockfiles)) {
		if (--$retry <= 0) { &error("LOCK is BUSY","lock"); }
		sleep(1);
	}
}
}



##################################################
#####☆(07)ロックファイル（open関数）☆###########
##################################################
sub lock2 {
foreach $lockfiles (@lockfile){
	local($flag) = 0;
	foreach (1 .. 10) {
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
###############☆(08)エラー処理☆#################
##################################################
sub error {
	if ($_[1] eq "lock"){foreach $lockfiles (@lockfile){if( -e $lockfiles){ unlink($lockfiles); }}} 
	if (-e $tmpfile) { unlink($tmpfile); }

	if ($HEAD eq "") { print "Content-type: text/html\n\n";}
print <<"_EOF_";
<center>
<font size="4" color="red">エラー</font>
<hr width="60%" size="0" noshade color=red>
$_[0]<br>$com
<center>
</body></html>
_EOF_
exit;
}


##################################################
#############☆(09)リメイク処理☆#################
##################################################
sub remake{

opendir(DIR,"./$board/txt");
#↓ここで作るハッシュは、「時間 . キー」をキーにして、中にはキーがセットしてあるにょ。
foreach $files (grep!/^..?$/,readdir DIR){
$files=~tr/\x0D\x0A//d;
$files=~/^${board}_(.*)(a|b)\.txt$/;
	if($2 eq 'a'){
        if (! -e "$htmlpath/$board/txt/${board}_${1}b.txt"){
	my($mtime) = (stat("$htmlpath/$board/txt/$files"))[10];
	$time{"$mtime"."$files"}="$files";
         }
	}
        elsif($2 eq 'b'){
	my($mtime) = (stat("$htmlpath/$board/txt/$files"))[10];
	$time{"$mtime"."$files"}="$files";
         }
	
}
closedir (DIR);
#さっき作ったハッシュのキーだけを取り出して配列を作ってるにょ
@mtime = keys(%time);

#で、その配列をソート関数使ってソートするにょ
@sorting = sort {$b <=> $a} @mtime;
$lognewsuu=2;
open(TMP,">$tmpfile");
print TMP "00001\n";
foreach $key (@sorting){
my($files)=$time{$key};
$files=~/^${board}_(.*)(?:a|b)\.txt$/;
my($logapath)="$htmlpath/$board/txt/${board}_${1}a.txt";
my($logbpath)="$htmlpath/$board/txt/${board}_${1}b.txt";
open(LOG,"$logapath");
my($title)=(split(/<>/,<LOG>))[2];
close(LOG);
open(LOG,"$logbpath");
my($count)=0;
while(read LOG, $_, 1024) { 
    $count += tr/\n//; 
}
close(LOG);
$count++;
if($files=~/^${board}_(.*)(?:a|b)\.txt$/){
print TMP "$1<>$title<>$count\n";
$lognewsuu++;
}
}
print TMP "00001\n";
close (TMP);
rename($tmpfile,$lognewfile);
}





##################################################
##########☆(10)スレッドのhtmlのリメイク☆########
##################################################
sub remakehtml{

$ahtml="$htmlpath/$board/html/${board}_${logg}.html";
$a1stfile="$htmlpath/$board/txt/${board}_${logg}a.txt";
$b1stfile="$htmlpath/$board/txt/${board}_${logg}b.txt";
$article="${board}_${logg}";
open(LOG,$a1stfile);
 ($date,$name,$sub,$msg,$no,$email,$delmes) = split(/<>/,<LOG>);
close(LOG);
$email=~tr/\x0D\x0A//d;
if ($email ne "") {$name = "<a href=\"mailto\:$email\">$name</a>";}
if($namecolor){$fontname="<FONT color=$namecolor><B>　 $name</B></FONT>";}
else{$fontname="<B>　 $name</B>";}

open(HTM,">$ahtml");
eval{flock(HTM,2);};
if($delcheck eq "all" && $delmes!~/del/){$checkbox="\<input type=checkbox name=1 value=del\>";}
else{$checkbox="";}
print HTM<<"_EOF_";
<DT><a href="$cgizpath/readres.cgi?bo=$board&vi=$logg&res=1" target="_new">1</a>$fontname　 $date$checkbox<BR>
<DD>$msg
<hr size=5>
_EOF_
my($resukazu)=0;
open(LOG,$b1stfile);
while(read LOG, $_, 1024) { 
    $resukazu += tr/\n//; 
}
seek(LOG,0,0);
my($count)=0;
if(($resukazu-1) < $resusuu){$printing=0;}
else{$printing = $resukazu - $resusuu;}
while(<LOG>){
$count++;
if($count > $printing){
tr/\x0D\x0A//d;
($dater,$namer,$msg,$nor,$emailr,$delmes,$shouryakuyes) = split /<>/;
$printres=$nor;
if($delmes eq "toumeidel"){$count--;next;}
$printres=$count+1;
$shouryaku="";
if($shouryakuyes=~/yes/){
@msg=split(/<BR>/,$msg);
$msg="";
for(0..$shouryakuseigen){
$msg.="$msg[$_]<BR>";
}
$shouryaku=<<"_EOF_";
<br>
<a href="$cgizpath/readres.cgi?bo=$board&vi=$logg&res=$printres" target="_new">
省略されました全文を見る
</a>
_EOF_
if($shouryakuyes=~/pre/){$shouryaku="</pre>$shouryaku";}
if($shouryakuyes=~/tt/){$shouryaku="</tt>$shouryaku";}
}
if ($emailr ne "") {$namer = "<a href=\"mailto\:$emailr\">$namer</a>";}
if($namecolor){$fontname="<FONT color=$namecolor><B>　 $namer</B></FONT>";}
else{$fontname="<B>　 $namer</B>";}
if($delcheck eq "all" && $delmes ne "del"){$checkbox="\<input type=checkbox name=\"$printres\" value=del\>";}
else{$checkbox="";}
print HTM<<"_EOF_";
<DT>
<a href="$cgizpath/readres.cgi?bo=$board&vi=$logg&res=$printres">
$printres</a>$fontname　 $dater$checkbox<BR>
<DD>$msg$shouryaku
<hr>
_EOF_
}}
close(LOG);
close(HTM);
}




##################################################
##################☆(11)i-mode☆##################
##################################################
sub imode{
if(! -e "$htmlpath/$board/i/."){mkdir "$htmlpath/$board/i",0777;}
open(LOGNEW,"$htmlpath/$board/${board}_newb.txt");
$nonolog=<LOGNEW>;

open(TMP,">$tmpfile");
print TMP <<"_EOF_";
<html><head><title>$bbstitle</title></head><body>
<b>$bbstitle＠i</b><br>
<a href=$ipath>戻る</a><br>
<a href=$cgizpath/megabbs.cgi?imode=i&board=$board>新規スレ</a><br>
<hr>
_EOF_
$count=0;
while(<LOGNEW>){
$count++;
if($count < 50 && $lognewsuu-1 > $count){
chomp;
($isureno,$isuresub,$iressuu)=split /<>/;
print TMP "<a href=$cgizpath/readres.cgi?i=on&vi=$isureno&bo=$board>$isuresub($iressuu)</a><br>";
}
else{last;}
}
close(LOGNEW);
print TMP <<"_EOF_";
<hr>
<a href=$ipath>戻る</a>
</body></html>
_EOF_
close(TMP);
rename($tmpfile,"$htmlpath/$board/i/index.html");
}



#########################################################
####################------終了-------####################
#########################################################
exit;
