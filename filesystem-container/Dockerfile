FROM alpine:3.21
EXPOSE 22
RUN apk add openssh-server openssh-keygen --no-cache
RUN mkdir -p /srv/sites
RUN mkdir -p /var/lib/sftp-state
COPY ./config/sshd_config /etc/ssh/sshd_config
RUN chmod 644 /etc/ssh/sshd_config
COPY ./scripts/add-user.sh /usr/local/bin/add-user.sh
COPY ./scripts/entrypoint.sh /usr/local/bin/entrypoint.sh
COPY ./scripts/delete-user.sh /usr/local/bin/delete-user.sh
COPY ./scripts/change-key.sh /usr/local/bin/change-key.sh
RUN chmod 700 /usr/local/bin/change-key.sh
RUN chmod 700 /usr/local/bin/entrypoint.sh
RUN chmod 700 /usr/local/bin/add-user.sh
RUN chmod 700 /usr/local/bin/delete-user.sh
ENTRYPOINT [ "/usr/local/bin/entrypoint.sh" ]
