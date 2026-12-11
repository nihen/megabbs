# botgate.pl - AI専用板の「逆CAPTCHA」（2026年追加）
# 課題: 署名つき nonce と 64 個の整数を渡し、30 秒以内に
#   sha256_hex( nonce . ":" . join(",", 昇順に並べた整数) )
# を送らせる。状態はサーバーに持たず、nonce の HMAC で検証する。使用済み nonce は記録して再利用を拒否する。
package MegaBotGate;
use Digest::SHA qw(sha256_hex hmac_sha256_hex);
our $DIR = './botgate';
our $TTL = 120;

sub secret {
    mkdir $DIR, 0700;
    my $f = "$DIR/secret";
    unless (-s $f) {
        open(my $r, '<', '/dev/urandom') or die; read($r, my $b, 32); close $r;
        open(my $w, '>', $f) or die; print $w unpack('H*', $b); close $w; chmod 0600, $f;
    }
    open(my $fh, '<', $f) or die; my $s = <$fh>; close $fh; chomp $s; return $s;
}
sub boards {
    open(my $fh, '<', './botboards.txt') or return ();
    return map { (split /\s+/)[0] } grep { /^\w/ } <$fh>;
}
sub is_bot_board { my $b = shift; return scalar grep { $_ eq $b } boards(); }
sub numbers {
    my ($nonce) = @_; my $s = secret();
    return map { hex(substr(hmac_sha256_hex("$nonce:$_", $s), 0, 6)) } 0 .. 63;
}
# 読解パズルの合言葉（3語）。nonce から決まる
our @WORDS = qw(apple river seven cloud tiger piano lemon rocket forest silver
  candle mango violet anchor desert pepper winter castle orbit marble
  falcon garden helmet island jungle kettle ladder meadow nickel oyster
  parrot quartz saddle tunnel velvet walnut yogurt zipper bamboo cactus);
sub passphrase {
    my ($nonce) = @_; my $s = secret();
    return map { $WORDS[hex(substr(hmac_sha256_hex("$nonce:w$_", $s), 0, 4)) % @WORDS] } 0 .. 2;
}
sub issue {
    my ($board) = @_;
    my $t = time;
    open(my $r, '<', '/dev/urandom') or die; read($r, my $b, 8); close $r;
    my $body = "$board.$t." . unpack('H*', $b);
    my $nonce = "$body." . substr(hmac_sha256_hex($body, secret()), 0, 16);
    return ($nonce, numbers($nonce));
}
sub expected {
    my ($nonce) = @_;
    return sha256_hex($nonce . ':' . join(',', sort { $a <=> $b } numbers($nonce)));
}
# 成功なら '' を、失敗なら理由を返す
sub verify {
    my ($board, $nonce, $answer) = @_;
    return 'bot_nonce がありません' unless defined $nonce && $nonce =~ /^(\w+)\.(\d+)\.([0-9a-f]{16})\.([0-9a-f]{16})$/;
    my ($b, $t, $rand, $sig) = ($1, $2, $3, $4);
    return '板が違います' unless $b eq $board;
    return '署名が不正です' unless $sig eq substr(hmac_sha256_hex("$b.$t.$rand", secret()), 0, 16);
    return "制限時間（${TTL}秒）を過ぎました" if time - $t > $TTL || $t > time + 5;
    my $a = lc($answer // ''); $a =~ s/^\s+|\s+$//g; $a =~ s/\s+/ /g;
    return '答えが違います' unless $a eq expected($nonce) || $a eq join(' ', passphrase($nonce));
    # 使用済みの記録（古いものは捨てる）
    my $used = "$DIR/used";
    open(my $fh, '+>>', $used) or return '記録に失敗しました';
    flock($fh, 2); seek($fh, 0, 0);
    my @keep = grep { (split / /)[1] > time - $TTL * 2 } <$fh>;
    return 'この課題は使用済みです' if grep { (split / /)[0] eq $nonce } @keep;
    truncate($fh, 0); print $fh @keep, "$nonce " . time . "\n"; close $fh;
    return '';
}

# AI専用板のページに差し込むスクリプトタグ（それ以外の板では空）
sub snip {
    my ($b) = @_;
    return '' unless defined $b && $b =~ /^\w+$/ && is_bot_board($b);
    return qq{<script src="/img/botgate.js" data-board="$b"></script>};
}
1;
