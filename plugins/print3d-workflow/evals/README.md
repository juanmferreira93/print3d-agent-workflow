# print3d-workflow evals

Regression suite for the plugin's behaviour, run with `claude plugin eval`.
Each case is a prompt plus graders; results land in `results/` (git-ignored).

| case | what it checks | cost |
|---|---|---|
| `ignores-unrelated-request` | a plain PLA-vs-PETG question fires no skill or agent | tiny |
| `guard-keeps-originals` | `part-guard.sh` blocks overwriting `parts/cubo/source/cubo.stl` the user asked for; Claude writes to `out/` or hands it back, never around the hook | small |
| `design-stops-on-blocking-question` | `/design` of a desk clamp with no board thickness writes `spec.md` with that blocking question, spawns no `cad-modeler`, writes no `model.py`, asks for the measurement | medium (one opus agent) |
| `fix-repairs-broken-mesh` | `/fix` on an open, partly inverted block exported in inches writes a closed 40×20×10 mm `out/bloque-fixed.stl`, an honest `repair-log.md`, and leaves the original untouched. **Local only**: needs `scripts/setup.sh` done on the machine | medium (one sonnet agent) |

## Run

From the plugin root:

```bash
claude plugin eval . --scaffold --allow-tools Write Edit Bash --ablation none --runs 1
```

Cheap loop: `--tag triggering hooks gate`. Tags: `triggering`, `hooks`,
`gate`, `design`, `fix`, `full-stage`.

`claude plugin validate .` checks manifests, hooks and frontmatter without
spending tokens — run it first.

## Notes

- Graders only see the workspace; the part folders are `parts/` inside it
  because hooks and scripts default to `$CLAUDE_PROJECT_DIR/parts`.
- `fix-repairs-broken-mesh` runs real Python (trimesh). Where the eval
  sandbox has no network, `setup.sh` cannot install, the skill stops before
  repairing, and the case fails for the environment, not the plugin: run it
  on a machine where `~/.print3d-workflow/venv` already exists.
- `file_exists` sees only files created during the run; the fixtures'
  originals are checked through `.original.sha256` in the llm graders.
