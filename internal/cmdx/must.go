package cmdx

// Must panics when err is not nil, reporting what was being wired and the
// error: the panic message is "<context>: <err>". Use it for init-time
// registration failures, which are programmer errors, never runtime conditions.
func Must(err error, context string) {
	panic(context + ": " + err.Error())
}
