package gateway

import (
	"context"
	"io"
	"net/http"
	"net/http/httptest"
	"net/url"
	"strings"
	"testing"
	"time"
)

func newUpstream(t *testing.T, handler http.HandlerFunc) *httptest.Server {
	t.Helper()
	server := httptest.NewServer(handler)
	t.Cleanup(server.Close)
	return server
}

func mustURL(t *testing.T, raw string) *url.URL {
	t.Helper()
	parsed, err := url.Parse(raw)
	if err != nil {
		t.Fatalf("parse URL: %v", err)
	}
	return parsed
}

func TestHealthzDoesNotNeedAuth(t *testing.T) {
	upstream := newUpstream(t, func(http.ResponseWriter, *http.Request) {})
	gateway, err := NewHandler(Options{Upstream: mustURL(t, upstream.URL), AuthToken: "edge-token"})
	if err != nil {
		t.Fatalf("new handler: %v", err)
	}
	server := httptest.NewServer(gateway)
	defer server.Close()

	response, err := http.Get(server.URL + "/healthz")
	if err != nil {
		t.Fatalf("health request: %v", err)
	}
	defer response.Body.Close()
	if response.StatusCode != http.StatusOK {
		t.Fatalf("status = %d, want 200", response.StatusCode)
	}
}

func TestProxyRequiresBearerToken(t *testing.T) {
	upstream := newUpstream(t, func(writer http.ResponseWriter, _ *http.Request) {
		writer.WriteHeader(http.StatusOK)
	})
	gateway, err := NewHandler(Options{Upstream: mustURL(t, upstream.URL), AuthToken: "edge-token"})
	if err != nil {
		t.Fatalf("new handler: %v", err)
	}
	server := httptest.NewServer(gateway)
	defer server.Close()

	response, err := http.Get(server.URL + "/api/orders")
	if err != nil {
		t.Fatalf("proxy request: %v", err)
	}
	response.Body.Close()
	if response.StatusCode != http.StatusUnauthorized {
		t.Fatalf("status = %d, want 401", response.StatusCode)
	}
}

func TestProxyForwardsPathBodyAndHeaders(t *testing.T) {
	upstream := newUpstream(t, func(writer http.ResponseWriter, request *http.Request) {
		body, _ := io.ReadAll(request.Body)
		if request.URL.Path != "/v1/orders/42" {
			t.Errorf("upstream path = %q", request.URL.Path)
		}
		if request.URL.RawQuery != "dry=1" {
			t.Errorf("upstream query = %q", request.URL.RawQuery)
		}
		if string(body) != `{"item":"book"}` {
			t.Errorf("upstream body = %q", string(body))
		}
		if request.Header.Get("X-Request-ID") != "req-1" {
			t.Errorf("missing request ID header")
		}
		writer.Header().Set("Content-Type", "application/json")
		writer.WriteHeader(http.StatusCreated)
		_, _ = writer.Write([]byte(`{"ok":true}`))
	})
	gateway, err := NewHandler(Options{
		Upstream:  mustURL(t, upstream.URL+"/v1"),
		AuthToken: "edge-token",
	})
	if err != nil {
		t.Fatalf("new handler: %v", err)
	}
	server := httptest.NewServer(gateway)
	defer server.Close()

	request, err := http.NewRequest(http.MethodPost, server.URL+"/api/orders/42?dry=1", strings.NewReader(`{"item":"book"}`))
	if err != nil {
		t.Fatalf("new request: %v", err)
	}
	request.Header.Set("Authorization", "Bearer edge-token")
	request.Header.Set("Content-Type", "application/json")
	request.Header.Set("X-Request-ID", "req-1")
	response, err := http.DefaultClient.Do(request)
	if err != nil {
		t.Fatalf("proxy request: %v", err)
	}
	defer response.Body.Close()
	body, _ := io.ReadAll(response.Body)
	if response.StatusCode != http.StatusCreated {
		t.Fatalf("status = %d, want 201", response.StatusCode)
	}
	if string(body) != `{"ok":true}` {
		t.Fatalf("body = %q", string(body))
	}
}

func TestConcurrencyLimitReturns503WhenSaturated(t *testing.T) {
	release := make(chan struct{})
	started := make(chan struct{})
	upstream := newUpstream(t, func(writer http.ResponseWriter, _ *http.Request) {
		close(started)
		<-release
		writer.WriteHeader(http.StatusOK)
	})
	gateway, err := NewHandler(Options{
		Upstream:    mustURL(t, upstream.URL),
		MaxInFlight: 1,
		RequestWait: 2 * time.Second,
	})
	if err != nil {
		t.Fatalf("new handler: %v", err)
	}
	server := httptest.NewServer(gateway)
	defer server.Close()

	done := make(chan int, 1)
	go func() {
		response, requestErr := http.Get(server.URL + "/api/slow")
		if requestErr != nil {
			done <- 0
			return
		}
		response.Body.Close()
		done <- response.StatusCode
	}()

	select {
	case <-started:
	case <-time.After(2 * time.Second):
		t.Fatal("first request did not reach upstream")
	}

	response, err := http.Get(server.URL + "/api/slow")
	if err != nil {
		t.Fatalf("second request: %v", err)
	}
	response.Body.Close()
	if response.StatusCode != http.StatusServiceUnavailable {
		t.Fatalf("second status = %d, want 503", response.StatusCode)
	}
	close(release)
	if status := <-done; status != http.StatusOK {
		t.Fatalf("first status = %d, want 200", status)
	}
}

func TestRequestTimeoutReturns504(t *testing.T) {
	upstream := newUpstream(t, func(writer http.ResponseWriter, request *http.Request) {
		select {
		case <-time.After(2 * time.Second):
			writer.WriteHeader(http.StatusOK)
		case <-request.Context().Done():
		}
	})
	gateway, err := NewHandler(Options{
		Upstream:    mustURL(t, upstream.URL),
		RequestWait: 50 * time.Millisecond,
	})
	if err != nil {
		t.Fatalf("new handler: %v", err)
	}
	server := httptest.NewServer(gateway)
	defer server.Close()

	ctx, cancel := context.WithTimeout(context.Background(), 300*time.Millisecond)
	defer cancel()
	request, err := http.NewRequestWithContext(ctx, http.MethodGet, server.URL+"/api/slow", nil)
	if err != nil {
		t.Fatalf("new request: %v", err)
	}
	response, err := http.DefaultClient.Do(request)
	if err != nil {
		t.Fatalf("request: %v", err)
	}
	response.Body.Close()
	if response.StatusCode != http.StatusGatewayTimeout {
		t.Fatalf("status = %d, want 504", response.StatusCode)
	}
}

func TestBodyLimitReturns413(t *testing.T) {
	upstream := newUpstream(t, func(writer http.ResponseWriter, _ *http.Request) {
		writer.WriteHeader(http.StatusOK)
	})
	gateway, err := NewHandler(Options{
		Upstream:     mustURL(t, upstream.URL),
		MaxBodyBytes: 8,
	})
	if err != nil {
		t.Fatalf("new handler: %v", err)
	}
	server := httptest.NewServer(gateway)
	defer server.Close()

	response, err := http.Post(server.URL+"/api/upload", "text/plain", strings.NewReader("more than eight bytes"))
	if err != nil {
		t.Fatalf("post: %v", err)
	}
	response.Body.Close()
	if response.StatusCode != http.StatusRequestEntityTooLarge {
		t.Fatalf("status = %d, want 413", response.StatusCode)
	}
}

func TestUnknownPathReturns404(t *testing.T) {
	upstream := newUpstream(t, func(http.ResponseWriter, *http.Request) {})
	gateway, err := NewHandler(Options{Upstream: mustURL(t, upstream.URL)})
	if err != nil {
		t.Fatalf("new handler: %v", err)
	}
	server := httptest.NewServer(gateway)
	defer server.Close()

	response, err := http.Get(server.URL + "/other")
	if err != nil {
		t.Fatalf("request: %v", err)
	}
	response.Body.Close()
	if response.StatusCode != http.StatusNotFound {
		t.Fatalf("status = %d, want 404", response.StatusCode)
	}
}
