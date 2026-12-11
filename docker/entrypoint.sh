#!/bin/sh
# 管理室の Basic 認証ユーザーを環境変数から作る
set -e
if [ -z "$ADMIN_USER" ] || [ -z "$ADMIN_PASS" ]; then
  echo "ADMIN_USER and ADMIN_PASS are required" >&2; exit 1
fi
htpasswd -bcB /etc/apache2/megabbs.htpasswd "$ADMIN_USER" "$ADMIN_PASS" >/dev/null
exec apachectl -D FOREGROUND
