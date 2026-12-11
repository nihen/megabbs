#!/usr/bin/perl
#↑サーバーの設定に合わせてね

#等幅でみてちょ（笑 (重要)
#デザイン崩れてても文句いわないでね(^_^;)
##############################################################
#                                                            #
#                readtitle.cgi ver1.69β1 by chiba              #
#                  <過去ログメニュー部分>                    #
#                                                            #
##############################################################

$cgi="readtitle.cgi";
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


open(BOA,"./board/$FORM{bo}.txt");
($bbstitle)=split /<>/,<BOA>;
close(BOA);


print <<"EOF";
<html><head>
<meta http-equiv="Content-Type" content="text/html; charset=x-sjis">
<title>$bbstitle＠過去ログメニュー</title>
<meta http-equiv="pragma" content="no-cache">
<meta http-equiv="Cache-Control" content="no-cache">
</head>
$readtitlebody
<font size=2>
EOF

if ($FORM{br} eq "on"){$br="<br>";}
open(LOG,"$htmlpath/$FORM{bo}/$FORM{bo}_newb.txt");
while(<LOG>) {
if(/<>/){
$count++;
chomp;
($logg,$sub,$nototal)=split /<>/;
print <<"EOF";
<a href="readres.cgi?bo=$FORM{bo}\&vi=$logg"><b>$count</b>: $sub($nototal)</a>$br
EOF
}
}
close(LOG);

print <<"EOF";
<br><br>
<a href="$htmlzpath/$FORM{bo}/index.html"><b>最初のページを見る</b></a>　
</font>
<p align="right"><a href="http://www.megabbs.com/megabbs/index.html">$cgi ver.$ver<br>
  (c)megabbs</a> (<a href="http://around.tripod.co.jp/">original</a>)</p>
</body></html>
EOF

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
exit;
