#!/usr/bin/perl
#↑サーバーの設定に合わせてね

#等幅でみてちょ（笑 (重要)
#デザイン崩れてても文句いわないでね(^_^;)
##############################################################
#                                                            #
#                  count.cgi ver1.69β1 by chiba                #
#                 <板別書き込みランキングCGI>                #
#                                                            #
##############################################################

$cgi="count.cgi";
$ver="1.69β1";


#gzip圧縮送信を使う（管理CGIとかが真っ白に表示されたらこれを0にしてください）
#(1=圧縮する、0=圧縮しない）
$gzip=0;

#gzip圧縮するときのgzipのパス
$gzippath='/bin/gzip';
########目次########
#(01)目次
#(02)メインルーチン                          (本筋)
#(03)表示                                    (&hyouji)
#(04)カウント                                (&count)
#(05)フォームのデコード                      (&decode)
#(06)エラー処理                              (&error)
#(07)ロックファイル（symlink関数）           (&lock1)
#(08)ロックファイル（open関数）              (&lock2)




##################################################
#############☆(02)メインルーチン☆###############
##################################################

#config.cgiの読み込み。
open(CONF,"./config.cgi")|| &error("config.cgiが開けません","no");
@conf=<CONF>;
close(CONF);
foreach(@conf){tr/\x0D\x0A//d;}
($sitename,$subtitle,$nanashiname,$delmessage,$resusuu,$suresuu,$menusuu,$sureseigen,$hostrec,$wrescheck,$trescheck,$new,$lockkey,$delcheck,$mailing,$mailto,$sendmail,$ng,$ngword,$namecolor,$capcolor,$sagecolor,$titlecolor,$body,$rogo,$table,$table2,$table3,$table4,$table6,$readresbody,$koukoku,$readtitlebody,$itenmessage,$pass,$htmlpath,$htmlzpath,$cgizpath,$kaigyouseigen,$shouryakuseigen,$countzpath,$rogosita,$version,$imode,$ranking,$ipath,$head,$headsuu,$headbody,$headtable,$jst,$meta)=@conf;

# jcode.plのパス
require './jcode.pl';
$|=1;


&decode;
if($FORM{board} eq ""){&hyouji;}
else{&count;}
exit;
##################################################
################☆(03)表示☆######################
##################################################
sub hyouji{
if($ENV{'HTTP_ACCEPT_ENCODING'}=~/gzip/ && $gzip == 1){
	print "Content-type: text/html\n";
	print "Content-encoding: gzip\n\n";
	open(STDOUT,"| $gzippath -1 -c");
}else{
	print "Content-type: text/html\n\n";
}

print <<"_EOF_";
<html><head>
<meta http-equiv="Content-Type" content="text/html; charset=x-sjis">
<title>板別Ranking on $sitename</title>
</head>
<body bgcolor=white>
_EOF_
if($FORM{mode} eq "today"){open(COUNT,"./count/$countdate.txt");print"<b>今日のRanking結果($year/$mon/$mday)</b>";}
elsif($FORM{mode} eq "kako" && $FORM{mode2} eq "pv"){open(COUNT,"./count/$FORM{year}$FORM{month}$FORM{day}.txt");print"<b>$FORM{year}年$FORM{month}月$FORM{day}日のRanking結果</b>";}
elsif($FORM{mode} eq "res"){open(COUNT,"./count/resall.txt");print"<b>書き込みRanking結果</b>";}
elsif($FORM{mode} eq "kako" && $FORM{mode2} eq "res"){open(COUNT,"./count/res$FORM{year}$FORM{month}$FORM{day}.txt");print"<b>$FORM{year}年$FORM{month}月$FORM{day}日の書き込みRanking結果</b>";}
elsif($FORM{mode} eq "restoday"){open(COUNT,"./count/res$countdate.txt");print"<b>今日の書き込みRanking結果($year/$mon/$mday)</b>";}
else{open(COUNT,"./count/all.txt");print"<b>総合Ranking結果</b>";}

print <<"_EOF_";
<form action=count.cgi method=post>
<a href="count.cgi">総合Ranking</a>　<a href="count.cgi?mode=today">今日のRanking</a>
<br>
<a href="count.cgi?mode=res">総合書き込みRanking</a>　<a href="count.cgi?mode=restoday">今日の書き込みRanking</a>
<br>過去のRanking→
<SELECT name="year" >
<OPTION value="2000">2000年
<OPTION value="2001">2001年
<OPTION value="2002">2002年
<OPTION value="2003">2003年
</SELECT>
<SELECT name="month" >
<OPTION value="01">1月
<OPTION value="02">2月
<OPTION value="03">3月
<OPTION value="04">4月
<OPTION value="05">5月
<OPTION value="06">6月
<OPTION value="07">7月
<OPTION value="08">8月
<OPTION value="09">9月
<OPTION value="10">10月
<OPTION value="11">11月
<OPTION value="12">12月
</SELECT>
<SELECT name="day" >
<OPTION value="01">1日
<OPTION value="02">2日
<OPTION value="03">3日
<OPTION value="04">4日
<OPTION value="05">5日
<OPTION value="06">6日
<OPTION value="07">7日
<OPTION value="08">8日
<OPTION value="09">9日
<OPTION value="10">10日
<OPTION value="11">11日
<OPTION value="12">12日
<OPTION value="13">13日
<OPTION value="14">14日
<OPTION value="15">15日
<OPTION value="16">16日
<OPTION value="17">17日
<OPTION value="18">18日
<OPTION value="19">19日
<OPTION value="20">20日
<OPTION value="21">21日
<OPTION value="22">22日
<OPTION value="23">23日
<OPTION value="24">24日
<OPTION value="25">25日
<OPTION value="26">26日
<OPTION value="27">27日
<OPTION value="28">28日
<OPTION value="29">29日
<OPTION value="30">30日
<OPTION value="31">31日
</SELECT>
アクセスRanking<input type=radio name=mode2 value=pv checked>
書き込みRanking<input type=radio name=mode2 value=res>
<input type=hidden name=mode value="kako">
<input type=submit value="見る">
</form>
<table border=1><tr><td colspan=4><center><b>板別Ranking</b></center>
_EOF_

while(<COUNT>){
if(($countb%40) == 0){print"</td></tr><tr><td valign=\"top\">";}
elsif(($countb%10) == 0){print"</td><td valign=\"top\">";}
($count,$board,$bbstitle,$htmlzpathbo)=split /<>/;
$juni=$countb+1;
print <<"_EOF_";
$juni位:<a href="$htmlzpathbo/$board/index.html" target="_blank">$bbstitle</a>(<b>$count</b>)<br>
_EOF_
$countb++;
$allpv+=$count;
}
print <<"_EOF_";
</td></tr>
<tr><th colspan=4>総合カウント：$allpv</th></tr>
</table>

<p align="right"><a href="http://www.megabbs.com/megabbs/index.html">$cgi ver.$ver<br>
  (c)megabbs</a> (<a href="http://around.tripod.co.jp/">original</a>)</p>
</body></html>
_EOF_
close(COUNT);
}
##################################################
################☆(04)カウント☆#################
##################################################
sub count{
if($FORM{board}){
#カウント
@lockfile=("./lock/count.lock");
	# ロック処理
         if($lockkey eq 'symlink'){&lock1;}
         elsif($lockkey eq 'open'){&lock2;}
@countlog=("all","$countdate");
foreach $countlog (@countlog){

$countok=0;
open(COUNT,"./count/$countlog.txt");
while(<COUNT>){
($countsuu,$boardcount)=(split /<>/)[0,1];
if($boardcount eq $FORM{board}){$countok=1;last;}
}
if($countok ne "1"){$countsuu=0;}
$countok=0;
$countsuu++;
seek(COUNT,0,0);
open(TMP,">$tmpfile");
while(<COUNT>){
chomp;
($countsuun,$boardcount,$boardnamecount,$htmlzpathbo)=split /<>/;
if($boardcount ne $FORM{board}){
if($countsuu >= $countsuun){
print TMP "$countsuu<>$FORM{board}<>$FORM{bbstitle}<>$FORM{htmlzpath}<>\n$countsuun<>$boardcount<>$boardnamecount<>$htmlzpathbo<>\n";$countok="1";last;}
else{print TMP "$_\n";}
}
}
if($countok eq "1"){
while(<COUNT>){
$boardcount=(split /<>/)[1];
if($boardcount ne $FORM{board}){print TMP;}
}
}
else{print TMP "$countsuu<>$FORM{board}<>$FORM{bbstitle}<>$FORM{htmlzpath}<>\n";}
close(COUNT);

close(TMP);
rename("$tmpfile","./count/$countlog.txt");
}

	# ロック解除
	foreach $lockfiles (@lockfile){
	if (-e "$lockfiles") { unlink($lockfiles); }
	}

#カウント終わり
}

#GIFの表示
print "Content-type: image/gif\n\n";
open(GIF,"ranking.gif");
binmode(GIF);
while(<GIF>){print;}
close(GIF);
}
##################################################
###########☆(05)フォームのデコード☆#############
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

	# 日時の取得
	$ENV{'TZ'} = "JST-9";
	($mday,$mon,$year) = (localtime($jst+time))[3,4,5];
	$year+=1900;
	$mon++;
	# 日時のフォーマット
	$countdate=sprintf("%04d%02d%02d",$year,$mon,$mday);

	# 一時ファイルを定義
	$temp = "$$";
	if ($temp eq '') {
		srand;
		$temp = 1000000000000000 * rand;
	}
	$tmpfile = "$temp" . '.tmp';
}


##################################################
###############☆(06)エラー処理☆#################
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
#####☆(07)ロックファイル（symlink関数）☆########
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
#####☆(08)ロックファイル（open関数）☆###########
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
#########################################################
####################------終了-------####################
#########################################################
exit;
