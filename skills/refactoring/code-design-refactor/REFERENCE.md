# Code Design Refactor Reference

Examples moved out of [SKILL.md](SKILL.md).

## Primitive obsession: value-object examples (§8)

```python
@dataclass(frozen=True, slots=True)
class Email:
    value: str
    def __post_init__(self) -> None:
        if "@" not in self.value:
            raise ValueError(f"invalid email: {self.value!r}")
```

```go
type Email struct {
    value string
}

func NewEmail(s string) (Email, error) {
    if !strings.Contains(s, "@") {
        return Email{}, fmt.Errorf("invalid email: %q", s)
    }
    return Email{value: s}, nil
}

func (e Email) String() string { return e.value }
```

The unexported `value` field prevents external callers from bypassing `NewEmail` with `Email(raw)` or untyped string literals; guard against the zero value `Email{}` at boundaries (or add an `IsZero()` method) and prefer `NewEmail` inside the defining package too. In Python, `Email` vs `Username` confusion is caught by static type checkers (`mypy`/`ty`), not at runtime unless checked explicitly.
