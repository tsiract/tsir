// Package gateway implements a small API gateway with edge authentication,
// bounded concurrency, request timeouts, body limits, and health checks.
package gateway

import (
	"context"
	"crypto/subtle"
	"encoding/json"
	"errors"
	"io"
	"net"
	"net/http"
	"net/url"
	"strings"
	"time"
)

// ErrSaturated is returned when all request slots are in use.
var ErrSaturated = errors.New("gateway concurrency limit reached")

// Options configures a Handler.
type Options struct {
	Upstream     *url.URL
	AuthToken    string
	MaxInFlight  int
	RequestWait  time.Duration
	MaxBodyBytes int64
	Client       *http.Client
}

// Handler routes requests to one upstream and enforces gateway limits.
type Handler struct {
	upstream     *url.URL
	authToken    string
	sem          chan struct{}
	wait         time.Duration
	maxBodyBytes int64
	client       *http.Client
}

// NewHandler builds a Handler with safe defaults.
func NewHandler(options Options) (*Handler, error) {
	if options.Upstream == nil {
		return nil, errors.New("upstream URL is required")
	}
	upstream := *options.Upstream
	if upstream.Scheme != "http" && upstream.Scheme != "https" {
		return nil, errors.New("upstream URL must use http or https")
	}
	if upstream.Host == "" {
		return nil, errors.New("upstream URL must include a host")
	}
	maxInFlight := options.MaxInFlight
	if maxInFlight <= 0 {
		maxInFlight = 32
	}
	wait := options.RequestWait
	if wait <= 0 {
		wait = 2 * time.Second
	}
	maxBody := options.MaxBodyBytes
	if maxBody <= 0 {
		maxBody = 1 << 20
	}
	client := options.Client
	if client == nil {
		client = &http.Client{Timeout: wait}
	}
	return &Handler{
		upstream:     &upstream,
		authToken:    options.AuthToken,
		sem:          make(chan struct{}, maxInFlight),
		wait:         wait,
		maxBodyBytes: maxBody,
		client:       client,
	}, nil
}

// ServeHTTP handles health checks and forwards /api/* traffic to the upstream.
func (h *Handler) ServeHTTP(writer http.ResponseWriter, request *http.Request) {
	switch {
	case request.URL.Path == "/healthz":
		if request.Method != http.MethodGet {
			writeProblem(writer, http.StatusMethodNotAllowed, "method not allowed")
			return
		}
		writeJSON(writer, http.StatusOK, map[string]string{"status": "ok"})
		return
	case strings.HasPrefix(request.URL.Path, "/api/"):
		h.proxy(writer, request)
		return
	default:
		writeProblem(writer, http.StatusNotFound, "not found")
		return
	}
}

func (h *Handler) proxy(writer http.ResponseWriter, request *http.Request) {
	if h.authToken != "" && !h.authorized(request) {
		writeProblem(writer, http.StatusUnauthorized, "unauthorized")
		return
	}

	select {
	case h.sem <- struct{}{}:
		defer func() { <-h.sem }()
	default:
		writeProblem(writer, http.StatusServiceUnavailable, ErrSaturated.Error())
		return
	}

	body := io.LimitReader(request.Body, h.maxBodyBytes+1)
	payload, err := io.ReadAll(body)
	if err != nil {
		writeProblem(writer, http.StatusBadRequest, "cannot read request body")
		return
	}
	if int64(len(payload)) > h.maxBodyBytes {
		writeProblem(writer, http.StatusRequestEntityTooLarge, "request body too large")
		return
	}

	target := *h.upstream
	target.Path = strings.TrimRight(h.upstream.Path, "/") + strings.TrimPrefix(request.URL.Path, "/api")
	target.RawQuery = request.URL.RawQuery
	outbound, err := http.NewRequestWithContext(request.Context(), request.Method, target.String(), strings.NewReader(string(payload)))
	if err != nil {
		writeProblem(writer, http.StatusBadGateway, "cannot build upstream request")
		return
	}
	for _, header := range []string{"Content-Type", "Accept", "X-Request-ID"} {
		if value := request.Header.Get(header); value != "" {
			outbound.Header.Set(header, value)
		}
	}

	response, err := h.client.Do(outbound)
	if err != nil {
		var netErr net.Error
		if errors.Is(err, context.DeadlineExceeded) || errors.Is(err, context.Canceled) ||
			request.Context().Err() != nil || (errors.As(err, &netErr) && netErr.Timeout()) {
			writeProblem(writer, http.StatusGatewayTimeout, "request timed out")
			return
		}
		writeProblem(writer, http.StatusBadGateway, "upstream unavailable")
		return
	}
	defer response.Body.Close()

	writer.Header().Set("X-Content-Type-Options", "nosniff")
	if contentType := response.Header.Get("Content-Type"); contentType != "" {
		writer.Header().Set("Content-Type", contentType)
	}
	writer.WriteHeader(response.StatusCode)
	_, _ = io.Copy(writer, io.LimitReader(response.Body, h.maxBodyBytes))
}

func (h *Handler) authorized(request *http.Request) bool {
	value := request.Header.Get("Authorization")
	const prefix = "Bearer "
	if !strings.HasPrefix(value, prefix) {
		return false
	}
	token := strings.TrimSpace(strings.TrimPrefix(value, prefix))
	return subtle.ConstantTimeCompare([]byte(token), []byte(h.authToken)) == 1
}

func writeProblem(writer http.ResponseWriter, status int, message string) {
	writeJSON(writer, status, map[string]string{"error": message})
}

func writeJSON(writer http.ResponseWriter, status int, payload any) {
	writer.Header().Set("Content-Type", "application/json")
	writer.WriteHeader(status)
	_ = json.NewEncoder(writer).Encode(payload)
}
