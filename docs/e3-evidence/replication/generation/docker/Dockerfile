FROM golang:1.26.5-alpine AS builder

ARG SERVICE=user

WORKDIR /src
COPY pkg/ ./pkg/
COPY services/${SERVICE}/ ./services/${SERVICE}/

ENV CGO_ENABLED=0

WORKDIR /src/services/${SERVICE}
RUN go build -trimpath -o /out/server .

WORKDIR /src/pkg
RUN go build -trimpath -o /out/healthcheck ./healthcheckcmd

FROM alpine:3.23 AS certificates
RUN apk add --no-cache ca-certificates

FROM scratch

WORKDIR /app
COPY --from=certificates /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/ca-certificates.crt
COPY --from=builder /out/server /app/server
COPY --from=builder /out/healthcheck /app/healthcheck

USER 65532:65532
ENTRYPOINT ["/app/server"]
