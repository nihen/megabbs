FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends apache2 perl && rm -rf /var/lib/apt/lists/* && a2enmod cgid
RUN printf '<Directory /var/www/html/megabbs>\n Options +ExecCGI\n AddHandler cgi-script .cgi\n AllowOverride None\n Require all granted\n</Directory>\nAddDefaultCharset Shift_JIS\n' > /etc/apache2/conf-enabled/megabbs.conf
CMD ["apachectl","-D","FOREGROUND"]
