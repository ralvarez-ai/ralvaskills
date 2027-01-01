package source

import (
	"bytes"
	"encoding/json"
	"io"
	"os"
	"path/filepath"
	"testing"
)

func loadIndexFixture(tb testing.TB) []byte {
	tb.Helper()
	data, err := os.ReadFile(filepath.Join("..", "..", "registry", "index.json"))
	if err != nil {
		tb.Fatalf("read registry index fixture: %v", err)
	}
	return data
}

func decodeIndexV1(data []byte) (registryIndex, error) {
	var idx registryIndex
	err := json.NewDecoder(bytes.NewReader(data)).Decode(&idx)
	return idx, err
}

func decodeIndexV1Unmarshal(data []byte) (registryIndex, error) {
	var idx registryIndex
	err := json.Unmarshal(data, &idx)
	return idx, err
}

func BenchmarkDecodeRegistryIndexV1Decoder(b *testing.B) {
	data := loadIndexFixture(b)
	b.ReportAllocs()
	b.SetBytes(int64(len(data)))
	for b.Loop() {
		idx, err := decodeIndexV1(data)
		if err != nil || len(idx.Skills) == 0 {
			b.Fatalf("decode failed: len=%d err=%v", len(idx.Skills), err)
		}
	}
}

func decodeIndexV1ReadAll(data []byte) (registryIndex, error) {
	body, err := io.ReadAll(bytes.NewReader(data))
	if err != nil {
		return registryIndex{}, err
	}
	var idx registryIndex
	err = json.Unmarshal(body, &idx)
	return idx, err
}

func BenchmarkDecodeRegistryIndexV1ReadAllUnmarshal(b *testing.B) {
	data := loadIndexFixture(b)
	b.ReportAllocs()
	b.SetBytes(int64(len(data)))
	for b.Loop() {
		idx, err := decodeIndexV1ReadAll(data)
		if err != nil || len(idx.Skills) == 0 {
			b.Fatalf("decode failed: len=%d err=%v", len(idx.Skills), err)
		}
	}
}

func BenchmarkDecodeRegistryIndexV1Unmarshal(b *testing.B) {
	data := loadIndexFixture(b)
	b.ReportAllocs()
	b.SetBytes(int64(len(data)))
	for b.Loop() {
		idx, err := decodeIndexV1Unmarshal(data)
		if err != nil || len(idx.Skills) == 0 {
			b.Fatalf("decode failed: len=%d err=%v", len(idx.Skills), err)
		}
	}
}
