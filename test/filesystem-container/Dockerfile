FROM alpine:latest
EXPOSE 22
RUN apk update --no-cache && apk upgrade --no-cache
RUN apk add openssh --no-cache
RUN ssh-keygen -t ed25519 -f /etc/ssh/ssh_host_ed25519_key -N ""
RUN adduser -D -H -s /sbin/nologin site1
RUN mkdir -p /srv/sites/site1/www
RUN mkdir -p /etc/ssh/authorized_keys
RUN chmod 755 /etc/ssh/authorized_keys
COPY ./keys/site1.pub /etc/ssh/authorized_keys/site1
RUN chmod 644 /etc/ssh/authorized_keys/site1
RUN chown site1:site1 /srv/sites/site1/www
RUN chmod 750 /srv/sites/site1/www
RUN echo 'site1:*' | chpasswd -e
COPY ./config/sshd_config /etc/ssh/sshd_config
RUN chmod 644 /etc/ssh/sshd_config
COPY ./scripts/add-user.sh /usr/local/bin/add-user.sh
RUN chmod 700 /usr/local/bin/add-user.sh
CMD [ "/usr/sbin/sshd", "-D" ,"-e" ]