#!/usr/bin/perl
#↑サーバーの設定に合わせてね

#等幅でみてちょ（笑 (重要)
#デザイン崩れてても文句いわないでね(^_^;)
##############################################################
#                                                            #
#                allview.cgi ver1.69β1 by chiba                #
#                      <全部板表示部分>                      #
#                                                            #
##############################################################


$cgi="allview.cgi";
$ver="1.69β1
";


#gzip圧縮送信を使う（管理CGIとかが真っ白に表示されたらこれを0にしてください）
#(1=圧縮する、0=圧縮しない）
$gzip=0;

#gzip圧縮するときのgzipのパス
$gzippath='/bin/gzip';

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

if($ENV{'HTTP_ACCEPT_ENCODING'}=~/gzip/ && $gzip == 1){
	print "Content-type: text/html\n";
	print "Content-encoding: gzip\n\n";
	open(STDOUT,"| $gzippath -1 -c");
}else{
	print "Content-type: text/html\n\n";
}
$HEAD=1;
&decode;#----------------------------------------フォームのデコード

if($FORM{mode} eq ""){&allview;}
elsif($FORM{mode} eq "ita"){&itaview;}
elsif($FORM{mode} eq "sure"){&sureview;}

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
}


##################################################
################☆(04)全板表示☆##################
##################################################
sub allview{
open(BOARD,"./board.txt");
print <<"_EOF_";
<table border=1><tr>
_EOF_
$count=0;
	while(<BOARD>){
		($board,$bbstitle,$oekakiyes,$itenyes)=split(/<>/);
		if($itenyes ne "yes"){
		if($count != 0 && $count%4 == 0){print "</tr><tr>";}
		$count++;
		print <<"_EOF_";
		<td><a href="allview.cgi?mode=ita&bo=$board">$bbstitle</a></td>
_EOF_
	}}
print "</tr></table>";
close(BOARD);
&footer;

}

##################################################
##################☆(05)板表示☆##################
##################################################
sub itaview{
open(LOGNEW,"$htmlpath/$FORM{bo}/$FORM{bo}_newb.txt");
print <<"_EOF_";
<a href=allview.cgi>戻る</a>
<form action=delete.cgi method=post>

_EOF_
	while(<LOGNEW>){
if(/<>/){
($logg,$sub,$nototal)=split /<>/;
chomp($nototal);
		print <<"_EOF_";
		<input type=checkbox name=$logg value=del><a href="allview.cgi?mode=sure&bo=$FORM{bo}&vi=$logg">$sub($nototal)</a><br>
_EOF_
}}
close(LOGNEW);
print <<"_EOF_";
<input type=hidden name=board value=$FORM{bo}>
<SELECT name="mode" >
<OPTION value="iten">スレッド移転
<OPTION value="tobasu">スレッド削除
</SELECT>
<input type=submit value="実行" name="submit">
</form>
<a href=allview.cgi>戻る</a>
_EOF_
&footer;

}


##################################################
################☆(06)スレ表示☆##################
##################################################
sub sureview{
print <<"_EOF_";
<a href=allview.cgi?mode=ita&bo=$FORM{bo}>戻る</a>
<form action=delete.cgi method=post>
<input type=hidden name=board value=$FORM{bo}>
<input type=hidden name=res value=$FORM{vi}>
<input type=hidden name=$FORM{vi} value=del>
<base target=_blank>
_EOF_

open(LOGNEW,"$htmlpath/$FORM{bo}/txt/$FORM{bo}_$FORM{vi}a.txt")|| &error("ログファイルが開けません！","no");
 ($date,$name,$sub,$msg,$no,$email,$delmes) = split(/<>/, <LOGNEW>);
close(LOGNEW);

$email=~tr/\x0D\x0A//d;
if ($email ne "") {$name = "<a href=mailto\:$email>$name</a>";}
print <<"_EOF_";
<DL><b>$sub</b><br><br>
<input type=checkbox name=1 value=del>&nbsp;1&nbsp;<B>$name</B>&nbsp;$date<BR>
<DD>$msg<BR><BR>
_EOF_

$count=0;
open(LOG,"$htmlpath/$FORM{bo}/txt/$FORM{bo}_$FORM{vi}b.txt");
	while(<LOG>){
if(/<>/){
$count++;
($dater,$namer,$msg,$nor,$emailr,$delmes) = split /<>/;
$emailr=~tr/\x0D\x0A//d;
$printres=$count+1;
if ($emailr ne "") {$namer = "<a href=\"mailto\:$emailr \">$namer</a>";}
print <<"_EOF_";
<DT><input type=checkbox name=$printres value=del>$nor&nbsp;<B>$namer</B>&nbsp;$dater<BR>
<DD>$msg<br><br>
_EOF_
}}
close(LOG);
print <<"_EOF_";
</DL>
<SELECT name="mode" >
<OPTION value="sakujo">削除
<OPTION value="iten">スレッド移転
<OPTION value="tobasu">スレッド削除
</SELECT>
<input type=submit value="実行" name="submit">
</form>
<a href=allview.cgi?mode=ita&bo=$FORM{bo} target=_self>戻る</a>
_EOF_
&footer;

}


##################################################
###############☆(07)フッダー表示☆###############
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



#########################################################
####################------終了-------####################
#########################################################
exit;
