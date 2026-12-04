FROM golang:1.26.5-alpine AS compile
WORKDIR /src
COPY pkg/ ./pkg/
COPY cmd/ ./cmd/
WORKDIR /src/cmd
RUN --mount=type=cache,target=/go/pkg/mod --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -mod=readonly -trimpath -o /out/dlqctl ./dlqctl && \
    CGO_ENABLED=0 go build -mod=readonly -trimpath -o /out/loadtest ./loadtest
FROM scratch
COPY --from=compile /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY --from=compile /out/dlqctl /out/loadtest /app/
USER 65532:65532
ENTRYPOINT ["/app/dlqctl"]
