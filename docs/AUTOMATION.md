# Automation — GitHub Activity plates

## What runs

`.github/workflows/update-metrics.yml` runs daily at 06:17 UTC, on demand (`workflow_dispatch`) and when the
generator or brand assets change on `main`. It:

1. checks out the repository (`actions/checkout`, pinned by commit SHA, credentials not persisted);
2. runs `python3 -I scripts/generate_activity.py` — standard library only, no `pip install`;
3. publishes the four plates to the `metrics` branch, only if they differ from what is already there.

The job runs only on `main` (`if: github.ref == 'refs/heads/main'`). It addresses the branch by its full name,
`refs/heads/metrics`, for the existence check (`git ls-remote --exit-code`), the fetch and the force-push, so it can
never read or overwrite another branch or a tag. The token reaches git through `GIT_CONFIG_*` environment variables,
scoped to `https://github.com/`, never on the command line. Runs are serialised by the `update-metrics` concurrency
group, so two publications can never interleave.

`.github/workflows/validate.yml` runs the read-only checks (syntax, SVG validator, contrast, README with the published
plates, generator dry run) on pull requests and pushes to `main`.

The README references the plates by absolute URL:
`https://raw.githubusercontent.com/AlejandroHau02/AlejandroHau02/metrics/activity[-mobile][-static].svg`
(`raw.githubusercontent.com` caches for 5 minutes).

## Data and privacy

- Query: `user(login).contributionsCollection.contributionCalendar` — daily counts and levels only. These are the
  same aggregated numbers GitHub already shows on the public profile (verified in Phase 1: the default token sees
  exactly the public total). No repository names, organizations or private details are requested or published.
- Token: the default `GITHUB_TOKEN`. Workflow-level permissions are `{}`; only the job gets `contents: write`, which
  it needs to update the `metrics` branch.

## Failure behaviour

| Failure | Behaviour |
|---|---|
| 5xx, 429 or secondary rate limit | Up to 4 attempts with exponential backoff, honouring `Retry-After` / `X-RateLimit-Reset` (≤ 120 s) |
| Auth error, GraphQL error, unexpected shape | Fails immediately |
| Network errors (resets, timeouts, incomplete reads) | Retried like 5xx; then fails |
| Non-JSON response | Fails immediately |
| Malformed data (impossible dates, negative counts, unknown levels, empty calendar) | Rejected by `activity.validate` |
| `metrics` cannot be read (anything other than "does not exist") | Fails before publishing |
| Any plate fails `validate_assets.check` (safety, palette, motion contract, budget) | Nothing is written |
| Any of the above | The job fails visibly before publishing; the last valid plates stay on `metrics` |

## No-change runs

Plates are deterministic for the same data and fonts are pinned (`assets/branding/fonts`, `ME_FONTS_OFFLINE=1`).
If the generated files are byte-identical to the branch, the job ends with "plates unchanged; nothing to publish".
When they change, the branch is rewritten as a single commit, so the repository does not accumulate daily history.
The calendar window moves every day, so one update per day is expected while the profile is active.

## Local use

```sh
GH_TOKEN=$(gh auth token) python -I scripts/generate_activity.py --login AlejandroHau02 --out /tmp/plates
python -I scripts/generate_activity.py --from-json saved-response.json --out /tmp/plates
python -I scripts/check_readme.py --online   # README paths, picture variants, metrics plates served as SVG
```

## Activation

Scheduled and manual runs activate once the workflow is on the default branch (`main`). The merge commit touches
`scripts/**` and the workflow file, so the `push` trigger runs the job once right after merging. The first run and the
no-change run were verified on the preview branch before merging (Phase 5); that temporary trigger has been removed.

GitHub disables scheduled workflows in public repositories after 60 days without repository activity. If the plates
stop updating, re-enable the workflow from the Actions tab (or push any change to `main`).

## Fonts

The activity plate uses pinned subsets in `assets/branding/fonts/` (licence: `OFL.txt`). If `CHARSET` in
`scripts/lib/activity.py` ever changes, re-pin them locally and commit the new files:

```sh
python -I -c "import sys; sys.path.insert(0, 'scripts'); from lib import fonts, activity; [print(fonts.pin(r, w, activity.CHARSET)) for r, w in (('display', 500), ('mono', 400), ('mono', 500))]"
```
