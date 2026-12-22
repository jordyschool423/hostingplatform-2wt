

from nginx
run apt update && apt upgrade -y
RUN apt install php-cli php8.4-fpm -y

RUN sed -i 's|^listen = .*|listen = 127.0.0.1:9000|' /etc/php/8.4/fpm/pool.d/www.conf
RUN mkdir -p /run/php

run rm -f /etc/nginx/nginx.conf
COPY ./nginx.conf /etc/nginx/nginx.conf
CMD ["sh", "-c", "php-fpm8.4 -D && exec nginx -g 'daemon off;'"]