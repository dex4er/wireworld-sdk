FROM alpine:3
RUN apk add --no-cache socat
# Without iff-no-pi each packet would have 4 bytes more in front of it, which tell its protocol.
ENTRYPOINT ["socat", "TUN:10.7.0.1/24,iff-up,iff-no-pi"]
CMD ["UDP4-DATAGRAM:host.docker.internal:7777"]
