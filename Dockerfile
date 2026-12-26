FROM alpine:3.25

LABEL org.opencontainers.image.source="https://github.com/bullet-ant/json2resume"
LABEL org.opencontainers.image.description="Build a clean LaTeX resume PDF from a JSON file"
LABEL org.opencontainers.image.licenses="MIT"

RUN apk add --no-cache python3 py3-jinja2 tectonic

WORKDIR /app
COPY LICENSE build.py template.tex.j2 example.json ./

# Build the example both ways so the LaTeX packages are already in the image.
# The cache stays writable so the container can run as any user.
ENV TECTONIC_CACHE_DIR=/var/cache/tectonic
RUN python3 build.py example.json -o /tmp/example.pdf \
    && python3 build.py example.json --icons -o /tmp/example.pdf \
    && rm /tmp/example.pdf \
    && chmod -R a+rwX "$TECTONIC_CACHE_DIR"

USER nobody
WORKDIR /data
ENTRYPOINT ["python3", "/app/build.py"]
