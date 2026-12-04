FROM golang:1.26.5-alpine AS compile
WORKDIR /src
COPY go.mod *.go ./
RUN CGO_ENABLED=0 go build -mod=readonly -trimpath -o /out/dashboard .
FROM scratch
COPY --from=compile /out/dashboard /server
COPY index.html /static/index.html
COPY src/ /static/src/
USER 65532:65532
EXPOSE 4000
ENTRYPOINT ["/server"]
