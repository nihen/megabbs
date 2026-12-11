FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends apache2 apache2-utils perl && rm -rf /var/lib/apt/lists/* && a2enmod cgid
COPY megabbs.conf /etc/apache2/conf-enabled/megabbs.conf
COPY entrypoint.sh /entrypoint.sh
CMD ["/entrypoint.sh"]
