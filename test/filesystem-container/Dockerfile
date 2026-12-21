FROM alpine:latest
EXPOSE 22
RUN apk update --no-cache && apk upgrade --no-cache
RUN apk add openssh --no-cache
RUN ssh-keygen -t ed25519 -f /etc/ssh/ssh_host_ed25519_key -N ""
RUN adduser -D -H -s /sbin/nologin site1
RUN mkdir -p /srv/sites/site1/www
RUN chown site1:site1 /srv/sites/site1/www
RUN chmod 750 /srv/sites/site1/www
CMD [ "/usr/sbin/sshd", "-D" ,"-e" ]