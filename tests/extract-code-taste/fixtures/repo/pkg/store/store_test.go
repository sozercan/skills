package store

import (
	"context"
	"errors"
	"testing"
)

func TestGet(t *testing.T) {
	tests := []struct {
		name string
		want error
	}{
		{name: "missing", want: ErrNotFound},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			_, err := New().Get(context.Background(), tt.name)
			if !errors.Is(err, tt.want) {
				t.Fatalf("got %v, want %v", err, tt.want)
			}
		})
	}
}
