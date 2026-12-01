FROM golang:1.26.5-alpine AS builder

RUN apk add --no-cache ca-certificates

ARG SERVICE=user
WORKDIR /src

COPY pkg/ ./pkg/
COPY services/${SERVICE}/ ./services/${SERVICE}/

ENV CGO_ENABLED=0

WORKDIR /src/services/${SERVICE}
RUN go build -trimpath -ldflags="-s -w" -o /out/server .

WORKDIR /src/pkg
RUN go build -trimpath -ldflags="-s -w" -o /out/healthcheck ./healthcheckcmd

FROM scratch

WORKDIR /app
COPY --from=builder /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt
COPY --from=builder /out/server /app/server
COPY --from=builder /out/healthcheck /app/healthcheck

USER 65532:65532
ENTRYPOINT ["/app/server"]
