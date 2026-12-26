FROM alpine:3.21
EXPOSE 22
RUN apk add openssh-server openssh-keygen --no-cache
RUN mkdir -p /srv/sites
RUN ssh-keygen -t ed25519 -f /etc/ssh/ssh_host_ed25519_key -N ""
RUN mkdir -p /etc/ssh/authorized_keys
RUN chmod 755 /etc/ssh/authorized_keys
COPY ./config/sshd_config /etc/ssh/sshd_config
RUN chmod 644 /etc/ssh/sshd_config
COPY ./scripts/add-user.sh /usr/local/bin/add-user.sh
RUN chmod 700 /usr/local/bin/add-user.sh
CMD [ "/usr/sbin/sshd", "-D" ,"-e" ]