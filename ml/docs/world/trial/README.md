# Trial code

`rescues-runtime.diff` is the changed copy of the runtime that the trial of [RESCUES.md](../RESCUES.md) used, made on commit `7ef7537`. Apply it from the top of the repository with `patch -p1`.

It is here to be read beside the list in that paper. Do not merge it: it switches things on through globals, has no tests, and does `ask for time` in a short form.
