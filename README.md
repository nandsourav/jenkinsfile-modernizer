# jenkinsfile-modernizer

> **Ingest a Jenkinsfile → get a modern declarative pipeline + GitHub Actions equivalent + migration caveats.**

Jenkins still runs an enormous amount of the world's CI infrastructure — Netflix's own CI is Jenkins-based with [40+ controllers and 1000+ build agents](https://netflixtechblog.com/). But most teams that want to *modernize* their pipelines hit the same wall: the scripted-Groovy Jenkinsfile is dense, conventions vary, and translating to declarative pipelines or GitHub Actions by hand is a multi-week chore per team.

This tool reads a Jenkinsfile and produces:

1. An **annotated explanation** of what each stage actually does (because nobody reads scripted Groovy for fun).
2. A **modern declarative-pipeline equivalent** preserving stage semantics.
3. A **GitHub Actions** equivalent workflow YAML.
4. A **migration plan** with the gotchas per stage — secrets handling, agent labels, post-actions, plugins that don't have direct equivalents.

The output isn't a mechanical translation. The Claude skill at the core does conceptual translation with rationale.

## Why this exists

Watching the CA data-platform team evolve its CI/CD over years, I noticed that every team that wants to "modernize" hits the same shape of problem. The hard parts aren't the syntax — those are mechanical. The hard parts are:

- **Plugin-equivalent mapping**: `withCredentials([usernamePassword(...)])` → GHA `secrets.X` + `actions/setup-X`. Which one? Depends on usage.
- **Agent labels vs. runners**: Jenkins `agent { label 'linux-large' }` doesn't map 1:1 to GHA's `runs-on: ubuntu-latest`.
- **Post actions semantics**: Jenkins's `post { always { } success { } failure { } }` translates differently in GHA vs declarative Jenkins.

A Claude skill can handle these once-per-team conversations far better than a regex pipeline can.

## Quickstart

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Modernize a Jenkinsfile
python src/modernize.py path/to/Jenkinsfile
# → writes path/to/out/Jenkinsfile.modern, path/to/out/.github/workflows/ci.yml,
#   and path/to/out/MIGRATION.md
```

## Examples

See `examples/sample-jenkinsfile` for an input + `examples/sample-output/` for the modernized output, including the migration notes.

## The Claude Skill

The core intelligence lives in `.claude/skills/jenkinsfile-modernizer.md`. It's invoked when a user has a Jenkinsfile they want to understand or modernize. The skill handles:

- Parsing scripted vs declarative blocks
- Identifying plugins by their `step()` and `withX()` patterns
- Mapping common plugins to GHA/declarative equivalents
- Surfacing secrets/credentials handling differences
- Flagging stages that *can't* be cleanly migrated and need a human decision

## Status

🟡 In development. Skill + examples are present; full Python CLI is being built out.

## License

MIT
