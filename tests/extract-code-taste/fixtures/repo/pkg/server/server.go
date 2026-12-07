package server

import (
	"context"
	"fmt"

	"example.com/brisk/pkg/store"
)

// Getter reads widgets.
type Getter interface {
	Get(ctx context.Context, name string) (string, error)
}

// Server serves widgets.
type Server struct {
	getter Getter
}

// New returns a Server reading from g.
func New(g Getter, opts ...Option) (*Server, error) {
	return &Server{getter: g}, nil
}

// Option configures a Server.
type Option func(*Server)

// Handle returns one widget.
func (s *Server) Handle(ctx context.Context, name string) (string, error) {
	v, err := s.getter.Get(ctx, name)
	if err != nil {
		return "", fmt.Errorf("handling %q: %w", name, err)
	}
	return v, nil
}

var _ Getter = (*store.Store)(nil)
