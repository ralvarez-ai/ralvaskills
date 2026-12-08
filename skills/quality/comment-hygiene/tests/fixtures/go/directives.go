package fixture

//go:build linux

// This single line comment is intentionally long enough to pass the one hundred character threshold, repeated repeated repeated.
var X = 1

// one
// two
// three
// four
var Y = 2

/*
block line one
block line two
block line three
block line four
*/
var Z = 3

var S = `raw string with // not a comment and /* not a block */`
