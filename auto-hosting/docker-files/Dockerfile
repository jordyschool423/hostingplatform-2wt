from nginx:1.31.10-alpine

#install php with all extensions needed

run apk add --no-cache \
php84-cli \
php84-fpm \
php84-pdo \
php84-pdo_mysql \
php84-mbstring \
php84-curl \
php84-xml \
php84-dom \
php84-session \
php84-tokenizer \
php84-bcmath \
php84-ctype \
php84-fileinfo \
php84-openssl

#change the config file of fmp for the right ownership,path and permissions of the sock

RUN sed -Ei 's|^listen = .*|listen = /run/php/php-fpm.sock|' /etc/php84/php-fpm.d/www.conf
RUN sed -Ei 's|^;?listen\.owner = .*|listen.owner = nginx|' /etc/php84/php-fpm.d/www.conf
RUN sed -Ei 's|^;?listen\.group = .*|listen.group = nginx|' /etc/php84/php-fpm.d/www.conf
RUN sed -Ei 's|^;?listen\.mode = .*|listen.mode = 0660|' /etc/php84/php-fpm.d/www.conf

#changes the uid for php-fpm
RUN addgroup -g 40000 app && adduser -D -H -u 40000 -G app app
RUN sed -Ei 's|^user = .*|user = app|; s|^group = .*|group = app|' /etc/php84/php-fpm.d/www.conf


#make directory where the sock lives

RUN mkdir -p /run/php

#copy the custom nginx config and start fpm before nginx

COPY ./nginx.conf /etc/nginx/nginx.conf
CMD ["sh", "-c", "php-fpm84 -D && exec nginx -g 'daemon off;'"]
