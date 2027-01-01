FROM alpine:3
RUN apk add --no-cache socat
# The option of the socket is the filter of ICMP in Linux, where each bit that is 0 lets a type through, and here it is only 8.
# A port where nobody listens is reported with ICMP as well, and without the filter this would be sent to the same port again, for ever.
ENTRYPOINT ["socat", "-t", "60", "-b", "65536", "IP4-RECVFROM:1,fork,setsockopt-socket=255:1:xfffeffff"]
CMD ["UDP4:host.docker.internal:7777"]
