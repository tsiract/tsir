// Command gateway runs a small API gateway on loopback or the configured address.
package main

import (
	"context"
	"errors"
	"log"
	"net"
	"net/http"
	"net/url"
	"os"
	"os/signal"
	"syscall"
	"time"

	"example.com/tsir/networking-gateway/internal/gateway"
)

func main() {
	listen := envOr("GATEWAY_LISTEN", "127.0.0.1:8080")
	upstreamRaw := os.Getenv("GATEWAY_UPSTREAM")
	if upstreamRaw == "" {
		log.Fatal("GATEWAY_UPSTREAM is required")
	}
	upstream, err := url.Parse(upstreamRaw)
	if err != nil {
		log.Fatalf("invalid GATEWAY_UPSTREAM: %v", err)
	}
	handler, err := gateway.NewHandler(gateway.Options{
		Upstream:    upstream,
		AuthToken:   os.Getenv("GATEWAY_AUTH_TOKEN"),
		MaxInFlight: 32,
		RequestWait: 2 * time.Second,
	})
	if err != nil {
		log.Fatalf("cannot start gateway: %v", err)
	}

	listener, err := net.Listen("tcp", listen)
	if err != nil {
		log.Fatalf("cannot listen on %s: %v", listen, err)
	}
	server := &http.Server{
		Handler:           handler,
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       10 * time.Second,
		WriteTimeout:      15 * time.Second,
		IdleTimeout:       60 * time.Second,
		MaxHeaderBytes:    1 << 20,
	}

	stop := make(chan os.Signal, 1)
	signal.Notify(stop, syscall.SIGINT, syscall.SIGTERM)
	go func() {
		log.Printf("gateway listening on %s, upstream %s", listener.Addr(), upstream)
		if serveErr := server.Serve(listener); serveErr != nil && !errors.Is(serveErr, http.ErrServerClosed) {
			log.Printf("server error: %v", serveErr)
			os.Exit(1)
		}
	}()

	<-stop
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := server.Shutdown(ctx); err != nil {
		log.Printf("graceful shutdown failed: %v", err)
		_ = server.Close()
	}
	log.Printf("gateway stopped")
}

func envOr(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}
