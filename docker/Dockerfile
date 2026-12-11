FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends apache2 apache2-utils perl && rm -rf /var/lib/apt/lists/* && a2enmod cgid remoteip
# 掲示板を置く場所。ローカル検証は /var/www/html/megabbs、本番は /var/www/html（サイト直下）
ENV MEGABBS_ROOT=/var/www/html
RUN echo 'PassEnv MEGABBS_ROOT' > /etc/apache2/conf-enabled/00-env.conf && echo 'export MEGABBS_ROOT' >> /etc/apache2/envvars
COPY megabbs.conf /etc/apache2/conf-enabled/megabbs.conf
COPY entrypoint.sh /entrypoint.sh
CMD ["/entrypoint.sh"]
