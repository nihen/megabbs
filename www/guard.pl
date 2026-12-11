# guard.pl - megabbs 補強用の入力ガード（2026年追加）
# 各CGIの先頭で require する。ファイルパスに使われる引数を検査し、
# パストラバーサル・open() へのコマンド注入・GET経由のXSSを入口で止める。
package MegaGuard;
my @PATHKEYS = qw(board bo toboard vi year month day time ST ED res userpass i br);
sub deny { print "Status: 400 Bad Request\nContent-type: text/plain\n\nbad request\n"; exit; }
my $post = '';
if (($ENV{REQUEST_METHOD}||'') eq 'POST') {
    my $len = $ENV{CONTENT_LENGTH} || 0;
    deny() if $len > 2_000_000;
    read(STDIN, $post, $len);
    close STDIN; open(STDIN, '<', \$post);   # 後続CGIが従来どおり STDIN を読めるように戻す
}
for my $src (['get', $ENV{QUERY_STRING}||''], ['post', $post]) {
    my ($kind, $buf) = @$src;
    # 本文検査を省くのは、お絵描きの画像受信（oekakimega.cgi）だけ
    next if $kind eq "post" && $0 =~ m{(?:^|/)oekakimega\.cgi$} && ($ENV{CONTENT_TYPE}||"") !~ m{x-www-form-urlencoded};
    for my $pair (split /&/, $buf) {
        my ($k, $v) = split /=/, $pair, 2;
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
    if (($ENV{REQUEST_METHOD}||'') eq 'POST' && $me =~ /^(megabbs|kanri|delete|allremake)\.cgi$/ && !$ENV{MEGA_STATICGEN}) {
        local $ENV{MEGA_STATICGEN} = 1;
        local $?;
        require './staticgen.pl';
        MegaStatic::run();
    }
}
