#!/bin/sh
# 本番（Lightsail）で実行する。リポジトリを更新し、megabbs と Caddy を作り直す。
#   ADMIN_USER / ADMIN_PASS は /etc/megabbs.env に置く（リポジトリには入れない）。
set -eu
cd "$(dirname "$0")/.."
git pull --ff-only
docker build -q -t megabbs docker
docker network inspect megabbs >/dev/null 2>&1 || docker network create megabbs
docker rm -f megabbs >/dev/null 2>&1 || true
docker run -d --name megabbs --restart unless-stopped --network megabbs \
  --env-file /etc/megabbs.env -v "$PWD/www:/var/www/html" megabbs
docker rm -f caddy >/dev/null 2>&1 || true
docker run -d --name caddy --restart unless-stopped --network megabbs -p 80:80 -p 443:443 \
  -v "$PWD/deploy/Caddyfile:/etc/caddy/Caddyfile:ro" -v caddy_data:/data -v caddy_config:/config caddy:2
