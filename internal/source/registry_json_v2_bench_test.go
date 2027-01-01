//go:build goexperiment.jsonv2

package source

import (
	"bytes"
	jsonv2 "encoding/json/v2"
	"maps"
	"reflect"
	"testing"
)

func decodeIndexV2(data []byte) (registryIndex, error) {
	var idx registryIndex
	err := jsonv2.Unmarshal(data, &idx)
	return idx, err
}

func decodeIndexV2Read(data []byte) (registryIndex, error) {
	return decodeRegistryIndex(bytes.NewReader(data))
}

func TestDecodeRegistryIndexJSONv2Parity(t *testing.T) {
	t.Parallel()
	data := loadIndexFixture(t)

	want, err := decodeIndexV1(data)
	if err != nil {
		t.Fatalf("v1 decode: %v", err)
	}
	got, err := decodeIndexV2(data)
	if err != nil {
		t.Fatalf("v2 unmarshal: %v", err)
	}
	gotStream, err := decodeIndexV2Read(data)
	if err != nil {
		t.Fatalf("v2 stream decode: %v", err)
	}
	if !maps.Equal(want.Aliases, got.Aliases) || !maps.Equal(want.Aliases, gotStream.Aliases) {
		t.Fatalf("aliases mismatch: got=%v stream=%v want=%v", got.Aliases, gotStream.Aliases, want.Aliases)
	}
	if !reflect.DeepEqual(want.Skills, got.Skills) {
		t.Fatal("skills mismatch between json v1 and json/v2 unmarshal")
	}
	if !reflect.DeepEqual(want.Skills, gotStream.Skills) {
		t.Fatal("skills mismatch between json v1 and json/v2 stream decode")
	}
}

func BenchmarkDecodeRegistryIndexV2Unmarshal(b *testing.B) {
	data := loadIndexFixture(b)
	b.ReportAllocs()
	b.SetBytes(int64(len(data)))
	for b.Loop() {
		idx, err := decodeIndexV2(data)
		if err != nil || len(idx.Skills) == 0 {
			b.Fatalf("decode failed: len=%d err=%v", len(idx.Skills), err)
		}
	}
}

func BenchmarkDecodeRegistryIndexV2Read(b *testing.B) {
	data := loadIndexFixture(b)
	b.ReportAllocs()
	b.SetBytes(int64(len(data)))
	for b.Loop() {
		idx, err := decodeIndexV2Read(data)
		if err != nil || len(idx.Skills) == 0 {
			b.Fatalf("decode failed: len=%d err=%v", len(idx.Skills), err)
		}
	}
}
