FROM alpine
EXPOSE 22
RUN apk update --no-cache && apk upgrade --no-cache
RUN apk add openssh --no-cache
RUN ssh-keygen -f /etc/ssh/ssh_host_ed25519_key -N ""
RUN adduser -D -H -s /sbin/nologin site1
RUN mkdir -p /filesystem/sites/site1/www
RUN chown site1:site1 /filesystem/sites/site1/www
RUN chmod 750 /filesystem/sites/site1/www
CMD [ "/usr/sbin/sshd", "-D" ,"-e" ]