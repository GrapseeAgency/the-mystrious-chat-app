FROM golang:1.23 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -o /out/anuxeve .
FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates ffmpeg && rm -rf /var/lib/apt/lists/* && useradd -r -u 10001 anuxeve
COPY --from=build /out/anuxeve /usr/local/bin/anuxeve
USER 10001
ENTRYPOINT ["/usr/local/bin/anuxeve"]
