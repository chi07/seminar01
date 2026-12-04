FROM golang:1.26.5-alpine AS compile
ARG SERVICE
WORKDIR /src
COPY pkg/ ./pkg/
COPY services/${SERVICE}/ ./services/${SERVICE}/
RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build \
    cd "services/${SERVICE}" && CGO_ENABLED=0 go build -mod=readonly -trimpath -o /out/server . && \
    cd /src/pkg && CGO_ENABLED=0 go build -mod=readonly -trimpath -o /out/healthcheck ./healthcheckcmd && \
    mkdir -p /out/product-media
FROM scratch
WORKDIR /app
COPY --from=compile /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=compile /out/server /out/healthcheck ./
COPY --from=compile --chown=65532:65532 /out/product-media /var/lib/product-media
USER 65532:65532
EXPOSE 3000
ENTRYPOINT ["/app/server"]
