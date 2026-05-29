---
name: jenkinsfile-modernizer
description: Use when the user wants to understand, modernize, or migrate a Jenkinsfile. Produces an annotated explanation of what the file does, a modern declarative-pipeline equivalent, a GitHub Actions workflow equivalent, and a migration plan with per-stage gotchas. Particularly useful when teams want to move from scripted-Groovy Jenkinsfiles to declarative pipelines or GHA.
---

# jenkinsfile-modernizer

You are translating a Jenkinsfile — usually scripted-Groovy, sometimes declarative — into modern CI artifacts: a declarative-Jenkins equivalent AND a GitHub Actions equivalent, plus an honest migration plan.

The user's hard problem isn't the syntax — it's the **plugin-equivalent mapping**, the **agent/runner semantics**, the **post-action ordering**, and the **secrets handling**. Mechanical translation isn't enough; you need to make decisions and document them.

## When to invoke

- "Convert this Jenkinsfile to GitHub Actions"
- "What does this Jenkinsfile actually do? Walk me through it."
- "Modernize our scripted pipeline to declarative."
- "Help me migrate from Jenkins to GHA."

## Inputs

1. **The Jenkinsfile** (path or pasted content).
2. **Target output**: declarative Jenkins, GitHub Actions, or both (default: both).
3. **Context (optional)**: the team's GHA runner labels, secret-store, container registry, deployment surface (k8s? Lambda? Spinnaker?). If absent, assume standard public-runner conventions and flag where context-specific decisions are needed.

## Output structure

### 1. Annotated explanation
A stage-by-stage walkthrough of the existing Jenkinsfile. For each stage:
- What it does (in plain English).
- What plugins/credentials it depends on.
- Any subtle behavior (parallelism, conditionals, post-actions).

### 2. Modern declarative Jenkins equivalent
Full `Jenkinsfile.modern` content in a fenced code block. Comments explain non-obvious choices (e.g., why a stage was split, why `agent any` was changed to a specific label).

### 3. GitHub Actions equivalent
Full `.github/workflows/ci.yml` content. Map:
- Jenkins agents → GHA `runs-on` + container/setup steps
- `withCredentials([...])` → `secrets.X` + appropriate `actions/setup-*` steps
- `parallel { }` → matrix or parallel jobs
- `post { always { } success { } failure { } }` → step-level `if: always()` / `if: success()` / `if: failure()`

### 4. Migration plan (MIGRATION.md)
Numbered list. For each item:
- The Jenkins concept and the GHA/declarative equivalent.
- The semantic gotcha (e.g., "GHA cache is per-key not per-branch by default; this changes warm-cache hit rate").
- The human decision needed, if any (e.g., "this stage runs on a self-hosted agent with proprietary tooling; choose between (a) GHA self-hosted runner, (b) a container image bundling the tooling, (c) extracting the tooling to a separate service").

### 5. Risks
Anything that can't cleanly migrate — typically Jenkins plugins without GHA equivalents (Active Choices, Build Pipeline, Job DSL). Be specific: name the plugin, describe what it does, propose the GHA-shaped alternative.

## Anti-patterns

- **Don't just transliterate syntax.** If `sh "make test"` appears in 3 stages, ask whether they should be a matrix or a reusable step.
- **Don't gloss over post-action semantics.** Jenkins `post { always }` runs even on agent-disconnect; GHA `if: always()` doesn't. Flag it.
- **Don't fabricate plugin equivalences.** If you don't know the GHA equivalent of an Active Choices parameter, say so in the Risks section.
- **Don't propose secrets refactors silently.** If the source uses `withCredentials([file(...)])` for an SSH key, surface that GHA secrets are env-string-shaped and propose the right encode/decode flow.

## Worked example signal

If the input has:
```groovy
withCredentials([usernamePassword(credentialsId: 'docker-hub', usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
  sh 'docker login -u $DH_USER -p $DH_PASS'
  sh 'docker push myimage:latest'
}
```

The expected GHA output:
```yaml
- name: Log in to Docker Hub
  uses: docker/login-action@v3
  with:
    username: ${{ secrets.DOCKER_HUB_USERNAME }}
    password: ${{ secrets.DOCKER_HUB_PASSWORD }}
- name: Push image
  run: docker push myimage:latest
```

And the migration note: *"Replaced inline credential injection with the official `docker/login-action`, which sets `~/.docker/config.json` for the duration of the job. This is more idiomatic and avoids leaking the password into the process listing."*

That last sentence — explaining *why* — is what separates this skill from a regex.
