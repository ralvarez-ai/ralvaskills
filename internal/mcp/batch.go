package mcp

import (
	"errors"
)

// BatchItemResult is one entry in a batch tool result, in input order.
type BatchItemResult[T any] struct {
	Value *T     `json:"value,omitempty"`
	Error string `json:"error,omitempty"`
	Index int    `json:"index"`
	OK    bool   `json:"ok"`
}

// BatchResult is returned by a tool called with items instead of its
// single-item fields. A failed entry does not abort the remaining ones.
type BatchResult[T any] struct {
	Results   []BatchItemResult[T] `json:"results"`
	Succeeded int                  `json:"succeeded"`
	Failed    int                  `json:"failed"`
}

// errBothForms and errNoForm are the union violations every batchable tool
// reports, named after its two forms.
var (
	errBothForms = errors.New("pass either the single-item fields or items, not both")
	errNoForm    = errors.New("pass the single-item fields or a non-empty items array")
)

// checkForms validates the exactly-one-form rule of a batchable tool.
func checkForms(hasSingle bool, items int) error {
	switch {
	case hasSingle && items > 0:
		return errBothForms
	case !hasSingle && items == 0:
		return errNoForm
	default:
		return nil
	}
}

// runBatch calls fn once per item and keeps per-item errors without aborting
// the rest.
func runBatch[Item, Out any](items []Item, fn func(Item) (Out, error)) BatchResult[Out] {
	out := BatchResult[Out]{Results: make([]BatchItemResult[Out], 0, len(items))}
	for index, item := range items {
		value, err := fn(item)
		if err != nil {
			out.Failed++
			out.Results = append(out.Results, BatchItemResult[Out]{
				Index: index,
				Error: err.Error(),
			})
			continue
		}
		out.Succeeded++
		out.Results = append(out.Results, BatchItemResult[Out]{Index: index, OK: true, Value: &value})
	}

	return out
}
