# guard.pl - megabbs 補強用の入力ガード（2026年追加）
# 各CGIの先頭で require する。ファイルパスに使われる引数を検査し、
# パストラバーサル・open() へのコマンド注入・GET経由のXSSを入口で止める。
require './botgate.pl';
package MegaGuard;
our $T0 = time;
my @PATHKEYS = qw(board bo toboard vi year month day time ST ED res userpass i br width height mode3 jouge);
our $DENIED = 0;
# この要求の間に掲示板データが更新されたか（書き込み成功・板の作成削除・削除人の操作）
sub changed {
    for my $f ('./new.txt', './board.txt', glob('./*/*_newb.txt')) {
        my $m = (stat $f)[9]; return 1 if defined $m && $m >= $T0;
    }
    return 0;
}
sub deny { $DENIED = 1; print "Status: 400 Bad Request\nContent-type: text/plain\n\nbad request\n"; exit; }
# CSRF 対策: 別サイトから送られた POST を拒否する（Origin / Sec-Fetch-Site で判定）
#   Origin が無い要求（curl などのボット）は通す。今のブラウザは別サイトからの POST に必ず Origin を付ける。
if (($ENV{REQUEST_METHOD}||'') eq 'POST') {
    my $host = $ENV{HTTP_HOST} || '';
    my $origin = $ENV{HTTP_ORIGIN};
    my $site = $ENV{HTTP_SEC_FETCH_SITE} || '';
    if ((defined $origin && $origin ne "https://$host" && $origin ne "http://$host") || $site eq 'cross-site') {
        $DENIED = 1; print "Status: 403 Forbidden\nContent-type: text/plain\n\ncross-site request rejected\n"; exit;
    }
}
our $post = '';
if (($ENV{REQUEST_METHOD}||'') eq 'POST') {
    my $len = $ENV{CONTENT_LENGTH} || 0;
    deny() if $len > 2_000_000;
    read(STDIN, $post, $len);
    # enc=utf8 の書き込み（AI向け）は Shift_JIS に変換し、欄名の別名（comment/title）も受け付ける
    if ($post =~ /(?:^|&)enc=utf8(?:&|$)/ && ($ENV{CONTENT_TYPE}||'') =~ /x-www-form-urlencoded/) {
        require Encode;
        my @out;
        for my $pair (split /&/, $post) {
            my ($k, $v) = split /=/, $pair, 2; $v //= '';
            for ($k, $v) { tr/+/ /; s/%([0-9a-fA-F]{2})/chr hex $1/eg; }
            $k = 'com' if $k eq 'comment'; $k = 'sub' if $k eq 'title';
            $v = Encode::encode('cp932', Encode::decode('UTF-8', $v));
            push @out, join '=', map { my $x = $_; $x =~ s/([^\w.~-])/sprintf('%%%02X', ord $1)/ge; $x } $k, $v;
        }
        $post = join '&', @out;
        $ENV{CONTENT_LENGTH} = length $post;
    }
    close STDIN; open(STDIN, '<', \$post);   # 後続CGIが従来どおり STDIN を読めるように戻す
}
for my $src (['get', $ENV{QUERY_STRING}||''], ['post', $post]) {
    my ($kind, $buf) = @$src;
    # 本文検査を省くのは、お絵描きの画像受信（oekakimega.cgi）だけ
    next if $kind eq "post" && $0 =~ m{(?:^|/)oekakimega\.cgi$} && ($ENV{CONTENT_TYPE}||"") !~ m{x-www-form-urlencoded};
    my %seen;
    for my $pair (split /&/, $buf) {
        my ($k, $v) = split /=/, $pair, 2;
        deny() if $k =~ /[%+]/;                                   # 引数名はエンコードさせない
        deny() if $seen{$k}++ && grep { $_ eq $k } @PATHKEYS, 'bot_nonce', 'bot_answer', 'mode';
        for ($k, $v) { next unless defined; tr/+/ /; s/%([0-9a-fA-F]{2})/chr hex $1/eg; }
        $v = '' unless defined $v;
        deny() if grep { $_ eq $k } @PATHKEYS and $v !~ /^\w*$/;
        deny() if ($kind eq "get" or $0 =~ m{(?:^|/)count\.cgi$}) and $v =~ /[<>"'`]/;
        deny() if $v =~ /\0/;
    }
}
1;

# 書き込み・管理操作のあとに閲覧ページを静的に再生成する
END {
    my ($me) = ($0 =~ m{([^/]+)$});
    if (($ENV{REQUEST_METHOD}||'') eq 'POST' && $me =~ /^(megabbs|kanri|delete|allremake)\.cgi$/ && !$ENV{MEGA_STATICGEN} && !$MegaGuard::DENIED && MegaGuard::changed()) {
        local $ENV{MEGA_STATICGEN} = 1;
        local $?;
        require './staticgen.pl';
        MegaStatic::run();
    }
}

# AI専用板への書き込みは逆CAPTCHAを要求する
{
    my ($me) = ($0 =~ m{([^/]+)$});
    if (($ENV{REQUEST_METHOD}||'') eq 'POST' && $me eq 'megabbs.cgi') {
        my %f;
        for my $pair (split /&/, $post) {
            my ($k, $v) = split /=/, $pair, 2; next unless defined $v;
            for ($k, $v) { tr/+/ /; s/%([0-9a-fA-F]{2})/chr hex $1/eg; }
            $f{$k} = $v;
        }
        require './botgate.pl';
        if (defined $f{board} && MegaBotGate::is_bot_board($f{board})) {
            my $why = MegaBotGate::verify($f{board}, $f{bot_nonce}, $f{bot_answer});
            if ($why ne '') {
                $DENIED = 1; print "Status: 403 Forbidden\nContent-type: text/plain; charset=UTF-8\n\n";
                print "この板はAI専用です。$why\nThis board is for bots only. Get a challenge: GET /botgate.cgi?board=$f{board}\n";
                exit;
            }
        }
    }
}
1;
