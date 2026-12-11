#!/usr/bin/perl
#↑サーバーの設定に合わせてね

#等幅でみてちょ（笑 (重要)
#デザイン崩れてても文句いわないでね(^_^;)
##############################################################
#                                                            #
#                readres.cgi ver1.69β1 by chiba                #
#                    <レスを全部読む部分>                    #
#                                                            #
##############################################################

$cgi="readres.cgi";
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
#(03)レスプリント                                  (&resprint)
#(04)レスプリント（名前検索                        (&nameprint)
#(05)エラー処理                                    (&error)
#(06)クッキーの取得                                (&get_cookie)




##################################################
############☆(02)メインルーチン☆################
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

if($FORM{res}){$FORM{rs}=$FORM{re}=$FORM{res};$FORM{fi}="no";}
$logg=$FORM{vi};
$resmiru=$FORM{rm};
$resstart=$FORM{rs}-2;
$resend=$FORM{re}-2;
$readfirst=$FORM{fi};
$a1stfile="$htmlpath/$FORM{bo}/txt/$FORM{bo}_$FORM{vi}a.txt";
$b1stfile="$htmlpath/$FORM{bo}/txt/$FORM{bo}_$FORM{vi}b.txt";
$article="$FORM{bo} $FORM{vi}";
if ($FORM{rs} == 1){$readfirst="yes";}

if($FORM{i} eq "on" && $FORM{rs} eq "" && $FORM{re} eq "" && $FORM{rm} eq ""){$resmiru=4;}

open(LOG,$a1stfile) || &error("ログファイルが開けません！","no");
 ($date,$name,$sub,$msg,$no,$email,$delmes) = split(/<>/, <LOG>);
 close(LOG);
chomp($email);


open(BBS,"./board/$FORM{bo}.txt");
($bbstitle,$setumei,$nanasi,$bodybo,$oekaki,$sureddosuu,$menusureddosuu,$resusuubo,$sureseigenbo,$hostrec,$trescheck,$wrescheck,$rogobo,$tablebo,$table6bo,$table2bo,$table3bo,$table4bo,$koukokubo,$rogositabo,$newbo,$ibo,$nanashiita)=split(/<>/,<BBS>);
close(BBS);

open CRYPT,"$htmlpath/$FORM{bo}/crypt.txt";
$boardcry=<CRYPT>;
close CRYPT;
$boardcry=~tr/\n//d;

if($FORM{i} ne "on"){
print <<"EOF";
<html><head>
<meta http-equiv=Content-Type content="text/html; charset=x-sjis">
<META HTTP-EQUIV="pragma" CONTENT="no-cache">
<META HTTP-EQUIV="Cache-Control" CONTENT="no-cache">
<title>$sub</title></head>
$readresbody
<a name=top></a>
<a href="$htmlzpath/$FORM{bo}/index.html">■$bbstitleに戻る■</a>
　<a href=#last>最後のレスまで飛ぶ</a>
<font size=-1>
　<a href=./readres.cgi?bo=$FORM{bo}&vi=$logg>レスを全部見る</a>
　<a href=./readres.cgi?bo=$FORM{bo}&vi=$logg&rm=100>最新レス100件を見る</a>
</font>
<DL><B><FONT color=#BF00BF size=+1>$sub</FONT></B>
<BASE target=_blank>
EOF
if($delcheck ne "no"){
print <<"EOF";
<form action="./delete.cgi" method="post" target=_self>
<input type=hidden name=res value=$logg>
<input type=hidden name=$logg value=del>
<input type=hidden name=board value="$FORM{bo}">
EOF
}
}else{
print <<"EOF";
<html><head><title>$sub</title></head><body>
<a href=$htmlzpath/$FORM{bo}/i/>戻る</a>
<a href=readres.cgi?i=on&bo=$FORM{bo}&vi=$logg&rs=1&re=5>レスを初めから見る</a><br>
<B>$sub</B><br>
EOF
}




if($FORM{name} ne ""){
$fname=$FORM{name};
&jcode'convert(*fname,'euc');
$name2=$name;
&jcode'convert(*name2,'euc');
unless($name2=~/$fname/){$dummy="1";}
}

if ($readfirst ne "no" && $dummy ne "1"){

if ($email ne "") {$name = "<a href=\"mailto\:$email\">$name</a>";}
if ($delcheck ne "no" && $delmes !~/del/){$checkbox="\<input type=checkbox name=1 value=del\>";}
else{$checkbox="";}
if($FORM{i} ne "on"){
print <<"EOF";
<DT><a href=readres.cgi?bo=$FORM{bo}&vi=$logg&res=1 target=_blank>1</a>　 <B>$name</B>　 $date$checkbox<BR>
<DD>$msg<hr size=5>
EOF
}else{
print <<"EOF";
<a href=readres.cgi?bo=$FORM{bo}&vi=$logg&res=1&i=on>1</a>\　 <B>$name</B>\　 $date<BR>
$msg<BR>
EOF
}


}

if($FORM{res} ne "1"){
if($FORM{i} eq "on"){$printmode="iprint";}
elsif($FORM{name}){$printmode='nameprint';}
else{$printmode='resprint';}
&$printmode;
}


if($FORM{i} ne "on"){
if($delcheck ne "no"){
print <<"EOF";
<SELECT name="mode" >
<OPTION value="sakujo">削除
<OPTION value="iten">スレッド移転
<OPTION value="tobasu">スレッド削除
</SELECT>
<input type=submit value="実行" name="submit">
</form>
EOF
}
print <<"EOF";
<BASE target=_self>
<form action="megabbs.cgi" method="post">
<input type=hidden name=mode value="res">
<input type=hidden name=crypt value=$boardcry>
sage<input type="checkbox" name="sage" value="on">　
pre<input type="checkbox" name="pre" value="on">　
等幅<input type="checkbox" name="touhaba" value="on">
書き込み後もこのスレッドに留まる<input type=checkbox name=vires value="on">
<br>
EOF
if($nanashiita ne "nanashi"){
print <<"EOF";
名前： 
<INPUT  NAME=name SIZE=20 VALUE="$COOKIE{NAME}">
メール：<INPUT  NAME=email SIZE=20 VALUE="$COOKIE{EMAIL}">
<br>
EOF
}
print <<"EOF";
<textarea name=com cols="70" rows="5" wrap=off></textarea><br><input type=hidden name=cook value="on" checked>
<input type=hidden name=board value="$FORM{bo}">

<input type=hidden name=res value="$logg">
<input type=submit value="書き込む" name="submit"></form>
<DT>
<a name=last></a>
<a href=$htmlzpath/$FORM{bo}/index.html>■$bbstitleに戻る■</a>
　<a href=#top>ページの先頭まで飛ぶ</a>
<font size=-1>
　<a href=./readres.cgi?bo=$FORM{bo}&vi=$logg>レスを全部見る</a>
　<a href=./readres.cgi?bo=$FORM{bo}&vi=$logg&rm=100>最新レス100件を見る</a>
</font><br><br>
<a href="http://www.megabbs.com/megabbs/index.html">$cgi ver.$ver<br>
  (c)megabbs</a> (<a href="http://around.tripod.co.jp/">original</a>)
</BODY>
</html>
EOF
}else{
print <<"EOF";
<form action=megabbs.cgi method=post>
<input type=hidden name=crypt value=$boardcry>
<input type=hidden name=mode value=res>
<input type=hidden name=i value=on>
EOF
if($nanashiita ne "nanashi"){
print <<"EOF";
名前：
<INPUT  NAME=name SIZE=20 VALUE="$COOKIE{NAME}">
メール：<INPUT  NAME=email SIZE=20 VALUE="$COOKIE{EMAIL}">
<br>
EOF
}
print <<"EOF";
<textarea name=com cols="70" rows="5" wrap=off></textarea><br><input type=hidden name=cook value="on" checked>
<input type=hidden name=board value="$FORM{bo}">
<input type=hidden name=res value="$logg">
<input type=submit value="書き込む" name="submit">
</form>
<a href=$htmlzpath/$FORM{bo}/i/>戻る</a>
<a href=readres.cgi?i=on&bo=$FORM{bo}&vi=$logg&rs=1&re=5>レスを初めから見る</a>
</BODY>
</html>
EOF
}



##################################################
##############☆(03)レスプリント☆################
##################################################
sub resprint {
	if (open(LOG,$b1stfile)){
	while(read LOG, $_, 1024) { 
 	$resukazu += tr/\n//; 
	}
	if($resmiru){$resstart=$resukazu-$resmiru;}
	if($resstart < 0){$resstart=0;}
	if($resend < 0){$resend=$resukazu;}
	seek(LOG,0,0);
	my($count)=0;
	while(<LOG>){
tr/\n//d;
if($count >= $resstart && $count <= $resend){

($dater,$namer,$msg,$nor,$emailr,$delmes) = split /<>/;
if($delmes eq "toumeidel"){next;}
$printres=$nor;
if ($emailr ne "") {$namer = "<a href=\"mailto\:$emailr \">$namer</a>"}
if ($delcheck ne "no" && $delmes ne "del"){$checkbox="\<input type=checkbox name=\"$printres\" value=del\>";}
else{$checkbox="";}
print <<"EOF";
<DT><a href="./readres.cgi?bo=$FORM{bo}&vi=$logg&res=$nor&fi=no" target="_new">$nor</a>　 <B>$namer</B>　 $dater$checkbox<BR>
<DD>$msg<hr>
EOF

}
$count++;
}

}
close(LOG);
}



##################################################
############☆(04)レスプリント（名前検索☆########
##################################################
sub nameprint {
	if (open(LOG,$b1stfile)){
	while(read LOG, $_, 1024) { 
 	$resukazu += tr/\n//; 
	}
	if($resmiru){$resstart=$resukazu-$resmiru;}
	if($resstart < 0){$resstart=0;}
	if($resend < 0){$resend=$resukazu;}
	seek(LOG,0,0);
	my($count)=0;
	while(<LOG>){
tr/\n//d;
if($count >= $resstart && $count <= $resend){
($dater,$namer,$msg,$nor,$emailr,$delmes) = split(/<>/,$_);
if($delmes eq "toumeidel"){next;}
$namer2=$namer;
&jcode'convert(*namer2,'euc');
&jcode'convert(*emailr,'euc');
if(index($namer2,$fname) > -1){
$printres=$nor;
if ($emailr ne "") {$namer = "<a href=\"mailto\:$emailr \">$namer</a>"}
if ($delcheck ne "no" && $delmes ne "del"){$checkbox="\<input type=checkbox name=\"$printres\" value=del\>";}
else{$checkbox="";}
print <<"EOF";
<DT><a href="./readres.cgi?bo=$FORM{bo}&vi=$logg&res=$nor&fi=no" target="_new">$nor</a>　 <B>$namer</B>　 $dater$checkbox<BR><DD>$msg<hr>
EOF
}
}
$count++;
}
}
}


##################################################
##############☆(05)iレスプリント☆###############
##################################################
sub iprint {
$linkcheck=0;
	if (open(LOG,$b1stfile)){
	while(read LOG, $_, 1024) { 
 	$resukazu += tr/\n//; 
	}
	if($resmiru){$resstart=$resukazu-$resmiru;}
	if($resstart < 0){$resstart=0;}
	if($resend < 0){$resend=$resukazu;}
	seek(LOG,0,0);
	my($count)=0;
	while(<LOG>){
tr/\n//d;
if($count >= $resstart && $count <= $resend){

($dater,$namer,$msg,$nor,$emailr,$delmes) = split /<>/;
if($delmes eq "toumeidel"){next;}
$emailr=~tr/\x0D\x0A//d;
$printres=$nor;
if ($emailr ne "") {$namer = "<a href=mailto\:$emailr>$namer</a>"}
print <<"EOF";
<a href="./readres.cgi?bo=$FORM{bo}&vi=$logg&res=$nor&fi=no&i=on" target="_new">$nor</a>\　 <B>$namer</B>\　  $dater<br>
$msg<br>
EOF
}
elsif($count > $resend && $resstart > 0){
$btore=$resstart+1;
$btors=$btore-3;
$tors=$resend+3;
$tore=$tors+3;
print <<"EOF";
<br>
<a href=$cgizpath/readres.cgi?i=on&vi=$logg&rs=$btors&re=$btore&bo=$FORM{bo}&fi=no>前の5件</a>
<a href=$cgizpath/readres.cgi?i=on&vi=$logg&rs=$tors&re=$tore&bo=$FORM{bo}&fi=no>次の5件</a>
EOF
$linkcheck=1;
last;
}
elsif($count > $resend){
$tors=$resend+3;
$tore=$tors+3;
print <<"EOF";
<br>
<a href=$cgizpath/readres.cgi?i=on&vi=$logg&rs=$tors&re=$tore&bo=$FORM{bo}&fi=no>次の5件</a>
EOF
$linkcheck=1;
last;
}
$count++;
}
}
if($linkcheck ne "1" && $resend > 4){
$btore=$resstart+1;
$btors=$btore-3;
print <<"EOF";
<br>
<a href=$cgizpath/readres.cgi?i=on&vi=$logg&rs=$btors&re=$btore&bo=$FORM{bo}&fi=no>前の5件</a>
EOF
}
close(LOG);
}



##################################################
###############☆(05)エラー処理☆#################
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
#############☆(06)クッキーの取得☆###############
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
