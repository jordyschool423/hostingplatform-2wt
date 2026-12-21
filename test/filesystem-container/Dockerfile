FROM alpine
EXPOSE 22
RUN apk update --no-cache && apk upgrade --no-cache
RUN apk add openssh --no-cache
RUN ssh-keygen -f /etc/ssh/ssh_host_ed25519_key -N ""
CMD [ "/usr/sbin/sshd", "-D" ,"-e" ]