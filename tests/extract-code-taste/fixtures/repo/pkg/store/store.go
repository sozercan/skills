package store

import (
	"context"
	"errors"
	"fmt"
)

// ErrNotFound is returned when a widget does not exist.
var ErrNotFound = errors.New("widget not found")

// Store keeps widgets in memory.
type Store struct {
	items map[string]string
}

// New returns an empty Store.
func New() *Store {
	return &Store{items: map[string]string{}}
}

// Get returns a widget by name.
func (s *Store) Get(ctx context.Context, name string) (string, error) {
	v, ok := s.items[name]
	if !ok {
		return "", fmt.Errorf("getting widget %q: %w", name, ErrNotFound)
	}
	return v, nil
}
