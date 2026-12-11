# staticgen.pl - 閲覧ページを静的HTMLに書き出す（2026年追加）
# 書き込み・管理操作のあとに guard.pl の END から呼ばれる。
#  - 板ごとのスレ一覧:   <board>/subject.html, subject_br.html   (readtitle.cgi の出力)
#  - 最新20件:           new.html, new_i.html                     (new.cgi の出力)
#  - スレ全体/最新50/100: <board>/res/<vi>.html, <vi>_l50.html, <vi>_l100.html (readres.cgi の出力)
# 生成したHTMLと板トップ内の readres.cgi へのリンクは、静的ページへのリンクに書き換える。
package MegaStatic;
use utf8;
use Encode ();
our ($htmlpath, $htmlz, $cgiz) = ('.', '', '');

sub render {
    my ($script, $qs) = @_;
    # 要求元の Cookie・ヘッダは共有ページに混ざらないよう渡さない
    local %ENV = (PATH => '/usr/bin:/bin', REQUEST_METHOD => 'GET', QUERY_STRING => $qs, CONTENT_LENGTH => 0,
                  ($ENV{MEGA_NEWTXT} ? (MEGA_NEWTXT => $ENV{MEGA_NEWTXT}) : ()));
    open(my $ph, '-|', $^X, $script) or return;
    local $/; my $out = <$ph>; close $ph;
    $out =~ s/\A.*?\r?\n\r?\n//s;               # CGIヘッダを落とす
    return $out;
}
sub relink {
    my $h = shift;
    # スレ全体・最新50/100 は静的ページへ
    $h =~ s{(?:https?://[^"'\s>]*/|\./)?readres\.cgi\?bo=(\w+)&vi=(\d+)(?:&rm=(50|100))?(?=["'\s>])}
           {"$htmlz/$1/res/$2" . ($3 ? "_l$3" : "") . ".html"}ge;
    # それ以外（レス番号指定・範囲指定・i-mode）は CGI へ絶対URLで
    $h =~ s{(?<![/\w])(?:\./)?readres\.cgi\?}{$cgiz/readres.cgi?}g;
    # 静的ページは別の階層に置くので、相対パスの CGI（フォームの送信先など）も絶対URLにする
    $h =~ s{((?:href|action|src)\s*=\s*["']?)(?:\./)?(\w+\.cgi)(?=["'\s>?])}{$1$cgiz/$2}gi;
    return $h;
}
sub save {
    my ($path, $html) = @_;
    return unless defined $html && length $html;
    open(my $fh, '>', "$path.tmp") or return; print $fh relink($html); close $fh;
    rename "$path.tmp", $path;
}
sub relink_file {
    my $path = shift;
    open(my $fh, '<', $path) or return; local $/; my $h = <$fh>; close $fh;
    my $n = relink($h);
    save($path, $h) if $n ne $h;
}
# 左フレームの板一覧（indext.html の左側）。boardmenu.txt から作る
sub save_top {
    open(my $m, '<', './boardmenu.txt') or return; local $/; my $menu = <$m>; close $m;
    $menu =~ s{/\s*(?=<a |<b>|<B>|$)}{<br>\n}g;   # 「/」区切りを縦並びに
    save("$htmlpath/indexleft.html", qq{<html><head>\n<meta http-equiv="Content-Type" content="text/html; charset=Shift_JIS">\n<title>index</title>\n<base target="mainFrame">\n</head>\n<body bgcolor="#FFFFFF">\n<font size=2>\n<b><a href="index.html" target="_top">megabbs<br>(megabbsTOP)</a></b><br><br>\n<a href="info.html">megabbs_info</a><br>\n<a href="faq.html">megabbs_FAQ</a><br><br>\n$menu\n</font></body></html>\n});
}
# AI専用板（botboards.txt）のスレだけで「AI最新20件」を作る
sub save_ai_new {
    open(my $bb, '<', './botboards.txt') or return;
    my @bots = map { (split /\s+/)[0] } grep { /^\w/ } <$bb>; close $bb;
    my @rows;
    for my $board (@bots) {
        my $d = "$htmlpath/$board";
        open(my $c, '<', "$d/crypt.txt") or next; my $crypt = <$c>; close $c; $crypt =~ tr/\r\n//d;
        open(my $nb, '<', "$d/${board}_newb.txt") or next;
        for (<$nb>) {
            tr/\r\n//d;
            my ($vi, $sub, $n) = split /<>/; next unless defined $n && $vi =~ /^\d+$/;
            my ($mt) = sort { $b <=> $a } map { (stat)[9] || 0 } "$d/txt/${board}_${vi}a.txt", "$d/txt/${board}_${vi}b.txt";
            push @rows, [$mt, "$board<>$vi<>$sub<>$n<>$crypt<>\n"];
        }
        close $nb;
    }
    @rows = (sort { $b->[0] <=> $a->[0] } @rows)[0 .. ($#rows < 19 ? $#rows : 19)];
    open(my $o, '>', './ai_new.txt') or return; print $o map { $_->[1] } @rows; close $o;
    local $ENV{MEGA_NEWTXT} = './ai_new.txt';
    my $h = render('./new.cgi', '');
    return unless defined $h;
    my ($from, $to) = map { Encode::encode('cp932', $_) } ('最新20件 on', 'AI最新20件 on');
    $h =~ s/\Q$from\E/$to/g;
    $h =~ s{(href=["']?(?:\./)?)new\.html}{${1}ai_new.html}g;   # ページ内の「リロード」だけ（メニューの絶対URLは触らない）
    save("$htmlpath/ai_new.html", botgate_tag($h));
}
# 最新20件の各スレの書き込み欄からも AI専用板に書き込めるよう、逆CAPTCHAのスクリプトを差し込む
sub botgate_tag {
    my $h = shift; return $h unless defined $h;
    open(my $bb, '<', './botboards.txt') or return $h;
    my @bots = map { (split /\s+/)[0] } grep { /^\w/ } <$bb>; close $bb;
    my $tag = qq{<script src="/img/botgate.js" data-board="@bots"></script>\n};
    $h =~ s{</body>}{$tag</body>}i or $h .= $tag;
    return $h;
}
sub run {
    open(my $lk, '>', './lock/staticgen.lock') or open($lk, '>', './.staticgen.lock');
    flock($lk, 2) if $lk;
    if (open(my $c, '<', './config.cgi')) {
        my @c = <$c>; close $c; tr/\r\n//d for @c;
        ($htmlpath, $htmlz, $cgiz) = ($c[35] || '.', $c[36], $c[37]);
    }
    open(my $b, '<', './board.txt') or return;
    my @boards = grep { defined && /^\w+$/ && -d "$htmlpath/$_" } map { (split /<>/)[0] } <$b>;
    close $b;
    for my $board (@boards) {
        my $d = "$htmlpath/$board";
        my $src = (sort { $b <=> $a } map { (stat)[9] || 0 } "$d/${board}_newb.txt", "$d/txt", "./board/$board.txt", glob("$d/txt/*.txt"))[0];
        next if -e "$d/subject.html" && (stat "$d/subject.html")[9] >= $src && -d "$d/res";
        save("$d/subject.html",    render('./readtitle.cgi', "bo=$board"));
        save("$d/subject_br.html", render('./readtitle.cgi', "bo=$board&br=on"));
        mkdir "$d/res", 0777;
        for my $html (glob("$d/res/*.html")) {
            my ($vi) = $html =~ m{/(\d+)(?:_l\d+)?\.html$} or next;
            unlink $html unless -e "$d/txt/${board}_${vi}a.txt";
        }
        for my $txt (glob("$d/txt/${board}_*a.txt")) {
            my ($vi) = $txt =~ /_(\d+)a\.txt$/ or next;
            my $out = "$d/res/$vi.html";
            my $src = (sort { $b <=> $a } map { (stat)[9] || 0 } $txt, "$d/txt/${board}_${vi}b.txt")[0];
            next if -e $out && (stat $out)[9] >= $src;
            save($out,              render('./readres.cgi', "bo=$board&vi=$vi"));
            save("$d/res/${vi}_l50.html",  render('./readres.cgi', "bo=$board&vi=$vi&rm=50"));
            save("$d/res/${vi}_l100.html", render('./readres.cgi', "bo=$board&vi=$vi&rm=100"));
        }
        relink_file("$d/index.html");
        relink_file($_) for grep { (stat)[9] > time - 300 } glob("$d/html/*.html");
    }
    save_top();
    # new.txt は最初の書き込みで作られる。まだ無いと new.cgi がエラーになるので空で作る
    unless (-e "./new.txt") { open(my $n, '>', "./new.txt") and close $n; }
    save("$htmlpath/new.html",   botgate_tag(render('./new.cgi', '')));
    save_ai_new();
    save("$htmlpath/new_i.html", render('./new.cgi', 'i=on'));
}
1;
