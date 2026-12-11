#!/usr/bin/perl
#↑サーバーの設定に合わせてね

#等幅でみてちょ（笑 (重要)
#デザイン崩れてても文句いわないでね(^_^;)
##############################################################
#                                                            #
#                search.cgi ver1.69β1 by chiba                 #
#                       <投稿検索CGI>                        #
#                                                            #
##############################################################

$cgi="search.cgi";
$ver="1.69β1";

#gzip圧縮送信を使う（管理CGIとかが真っ白に表示されたらこれを0にしてください）
#(1=圧縮する、0=圧縮しない）
$gzip=0;

#gzip圧縮するときのgzipのパス
$gzippath='/bin/gzip';
###########目次###########
#(01)目次
#(02)メインルーチン                                (本筋)
#(03)エラー処理                                    (&error)



##################################################
###############☆(02)メインルーチン☆#############
##################################################
#config.cgiの読み込み。
open(CONF,"./config.cgi")|| &error("config.cgiが開けません","no");
@conf=<CONF>;
close(CONF);
foreach(@conf){tr/\x0D\x0A//d;}
($sitename,$subtitle,$nanashiname,$delmessage,$resusuu,$suresuu,$menusuu,$sureseigen,$hostrec,$wrescheck,$trescheck,$new,$lockkey,$delcheck,$mailing,$mailto,$sendmail,$ng,$ngword,$namecolor,$capcolor,$sagecolor,$titlecolor,$body,$rogo,$table,$table2,$table3,$table4,$table6,$readresbody,$koukoku,$readtitlebody,$itenmessage,$pass,$htmlpath,$htmlzpath,$cgizpath,$kaigyouseigen,$shouryakuseigen,$countzpath,$rogosita,$version,$imode,$ranking,$ipath,$head,$headsuu,$headbody,$headtable,$jst,$meta)=@conf;

# jcode.plのパス
require './jcode.pl';
	if ($ENV{'REQUEST_METHOD'} eq "POST") {
		read(STDIN, $buffer, $ENV{'CONTENT_LENGTH'});
	} else { $buffer = $ENV{'QUERY_STRING'}; }
	@pairs = split(/&/,$buffer);
	foreach $pair (@pairs) {
		($key, $value) = split(/=/, $pair);
		$value =~ tr/+/ /;
		$value =~ s/%([a-fA-F0-9][a-fA-F0-9])/pack('H2',$1)/eg;
		$value=~tr/\x0D\x0A//d;
		&jcode'convert(*value,'sjis');
		$FORM{$key} = $value;
				}


$word=$FORM{word};
$board=$FORM{board};
$word =~ s/(　|\s)/ /g;
@word=split(/\s/,$word);


if($ENV{'HTTP_ACCEPT_ENCODING'}=~/gzip/ && $gzip == 1){
	print "Content-type: text/html\n";
	print "Content-encoding: gzip\n\n";
	open(STDOUT,"| $gzippath -1 -c");
}else{
	print "Content-type: text/html\n\n";
}
$HEAD=1;
print <<"_EOF_";
<html>
<head>
<meta http-equiv="Content-Type" content="text/html; charset=x-sjis">
<title>$wordの結果</title></head>
<body bgcolor=white>
_EOF_


###########--------------検索処理
$lognewfile="$htmlpath/$board/${board}_newb.txt";
open(LOGNEW,$lognewfile);

while($lognew=<LOGNEW>) {
if($lognew=~/<>/){
($res,$title,$ressuu)=split(/<>/,$lognew);

#ファイルaの検索
$cou=0;
open LOGA,"$htmlpath/$board/txt/${board}_${res}a.txt";
$loga=<LOGA>;
close(LOGA);
foreach $wor (@word){
if(index($loga,$wor) >= 0){$cou++;}
}


if($cou > 0){
$no++;
($hiduke,$name,$title2,$com,$resno,$mail)=split(/<>/,$loga);
chomp($mail);
if($mail){$name="<a href=\"mailto:$mail\">$name<\/a>";}
foreach $wor (@word){
$com=~s/$wor/<font color=red>$wor<\/font>/g;
$name=~s/$wor/<font color=red>$wor<\/font>/g;
$title2=~s/$wor/<font color=red>$wor<\/font>/g;
}
print <<"_EOF_";
<a href="$cgizpath/readres.cgi\?bo=$board&vi=$res&res=1" target="_blank">$no</a>：  <b><a href="$cgizpath/readres.cgi\?bo=$board&vi=$res&res=1&fi=no">$title</a></b><br>
<font size="2">$cgizpath/readres.cgi\?bo=$board&vi=$res&res=1</font><br>
<b>レスナンバー<\/b>　： $resno<br>
<b>投稿者</b>　： $name<br>
<b>投稿日時</b> ： $hiduke<br>
$com<br><br>
_EOF_

}


#ファイルbの検索
if(-e "$htmlpath/$board/txt/${board}_${res}b.txt"){
$count2=0;
open LOGB,"$htmlpath/$board/txt/${board}_${res}b.txt";
while($logb=<LOGB>){
$count3=$count2+2;
$cou=0;
foreach(@word){
if(index($logb,$_) >= 0){$cou++;}
}
if($cou > 0){
$no++;
($hiduke,$name,$com,$resno,$mail)=split /<>/,$logb;
chomp($mail);
if($mail){$name="<a href=\"mailto:$mail\">$name<\/a>";}
foreach $wor (@word){
$com=~s/$wor/<font color=red>$wor<\/font>/g;
$name=~s/$wor/<font color=red>$wor<\/font>/g;
$title2=~s/$wor/<font color=red>$wor<\/font>/g;
}
print <<"_EOF_";
<a href="$cgizpath/readres.cgi\?bo=$board&vi=$res&res=$count3&fi=no" target="_blank">$no</a>：  <b><a href="$cgizpath/readres.cgi\?bo=$board&vi=$res&res=$count3&fi=no">$title</a></b><br>
<font size="2">$cgizpath/readres.cgi\?bo=$board&vi=$res&res=$count3&fi=no</font><br>
<b>レスナンバー<\/b>　： $resno<br>
<b>投稿者</b>　： $name<br>
<b>投稿日時</b> ： $hiduke<br>
$com<br><br>
_EOF_
}
$count2++;
}
close(LOGB);
}
}
}
close(LOGNEW);

print <<"_EOF_";
<p align="right"><a href="http://www.megabbs.com/megabbs/index.html">$cgi ver.$ver<br>
  (c)megabbs</a></p>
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
#########################################################
####################------終了-------####################
#########################################################
exit;
