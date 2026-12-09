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
- [Approval preference](docs/rovo-dev.md#approval-preference)
- [Global skills](docs/rovo-dev.md#global-skills)
- [Provider mode and exact destinations](docs/rovo-dev.md#provider-mode-and-exact-destinations)
- [Image and updates](docs/rovo-dev.md#image-and-updates)

Basic setup saves the approval preference as enabled; advanced setup lets you
choose it. `HULL_OPAL_YOLO=0` disables it for a single session and
`hull-opal run --yolo` requests it directly. The native flag skips Rovo Dev
confirmations for file operations and Bash commands only; Atlassian data tools
and user-configured MCP servers still apply their permissions. See
[Approval preference](docs/rovo-dev.md#approval-preference).

The credential-free diagnostic tool is documented in
[docs/rovo-dev-spike.md](docs/rovo-dev-spike.md).
