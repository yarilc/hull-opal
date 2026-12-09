## Rovo Dev Notes

### Running Rovo Dev

Arguments the wrapper does not own are forwarded to `acli rovodev` unchanged,
in their original order and boundaries. For example, `hull-opal run "review this
change"` runs `acli rovodev run "review this change"`. Account login is
`hull-opal auth login`, which runs `acli rovodev auth login`; guided setup uses
the same interface. The wrapper never exposes unrelated ACLI application
commands, and `--hull-shell -c 'make test'` runs Bash instead of Rovo Dev.

More details are in [docs/rovo-dev.md](docs/rovo-dev.md):

- [Command dispatch and state](docs/rovo-dev.md#command-dispatch-and-state)
- [Global skills](docs/rovo-dev.md#global-skills)
- [Provider mode and exact destinations](docs/rovo-dev.md#provider-mode-and-exact-destinations)
- [Image and updates](docs/rovo-dev.md#image-and-updates)

The credential-free diagnostic tool is documented in
[docs/rovo-dev-spike.md](docs/rovo-dev-spike.md).
