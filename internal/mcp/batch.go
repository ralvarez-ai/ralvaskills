package mcp

import (
	"go.ralva.dev/lib/mcpserver"
)

// The batch envelope and helpers are the shared mcpserver ones: one item's
// fields or an items array, ordered per-item results, no abort on failure.
type (
	// BatchItemResult is one entry of a batch tool result.
	BatchItemResult[T any] = mcpserver.ItemResult[T]
	// BatchResult is the envelope of a tool called with items.
	BatchResult[T any] = mcpserver.BatchResult[T]
)

// checkForms validates the exactly-one-form rule of a batchable tool.
func checkForms(hasSingle bool, items int) error {
	return mcpserver.CheckForms(hasSingle, items)
}

// runBatch calls fn once per item, keeping per-item errors.
func runBatch[Item, Out any](items []Item, fn func(Item) (Out, error)) BatchResult[Out] {
	return mcpserver.RunBatch(items, fn)
}
