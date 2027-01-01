//go:build !goexperiment.jsonv2

package source

import (
	"encoding/json"
	"io"
)

func decodeRegistryIndex(r io.Reader) (registryIndex, error) {
	var idx registryIndex
	err := json.NewDecoder(r).Decode(&idx)
	return idx, err
}
