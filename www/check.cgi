#!/usr/bin/perl
$cgi="check.cgi";
$ver="1.0";




$form = $ENV{'QUERY_STRING'};

if($form){
print <<"_EOF_";
Content-type: text/html

<HTML><HEAD>
<TITLE>MegaBBSスクリプトチェッカー</TITLE>
</HEAD>
<BODY BGCOLOR=white>
_EOF_


    if (!eval { require "${form}.cgi"; } ) {
    $@ =~ s/</&lt;/g;
    $@ =~ s/>/&gt;/g;
    $@ =~ s/\r\n/<BR>/g;
    $@ =~ s/\r|\n/<BR>/g;
    $@ =~ s/line/<FONT color=red><B>行番号<\/B><\/FONT>/g;
print "$@<br>";
}

print <<"_EOF_";
</body></html>
_EOF_

}

else{
@cgi=(
"megabbs",
"kanri",
"delete",
"allremake",
"allview",
"count",
"new",
"oekakimega",
"readnextpage",
"readtitle",
"readres",
"search",
);

print <<"_EOF_";
Content-type: text/html

<HTML><HEAD>
<TITLE>MegaBBSスクリプトチェッカー</TITLE>
</HEAD>
<BODY BGCOLOR=white>
チェックするCGIを選んでください。<br>
_EOF_

foreach $cgi (@cgi){print "<a href=check.cgi?$cgi>${cgi}.cgi</a><br>";}
print <<"_EOF_";
<p align=right><a href=http://www.megabbs.com/megabbs/index.html>$cgi.cgi ver.$ver<br>
  (c)megabbs</a> (<a href=http://around.tripod.co.jp/>original</a>)
</body></html>
_EOF_


}



