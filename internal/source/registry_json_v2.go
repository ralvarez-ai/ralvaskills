//go:build goexperiment.jsonv2

package source

import (
	jsonv2 "encoding/json/v2"
	"io"
)

func decodeRegistryIndex(r io.Reader) (registryIndex, error) {
	var idx registryIndex
	err := jsonv2.UnmarshalRead(r, &idx)
	return idx, err
}
