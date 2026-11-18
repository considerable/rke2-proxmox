FROM busybox:1.37.0
WORKDIR /srv/tutorial
COPY --chown=10001:10001 cards.json tutorial.md ./
USER 10001:10001
EXPOSE 8080
CMD ["httpd", "-f", "-p", "8080", "-h", "/srv/tutorial"]
