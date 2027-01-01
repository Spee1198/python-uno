# Working in this repo

Rules for anyone coding here, human or AI.

- Work on a branch and open a pull request. Main stays working.
- Pull request titles use Conventional Commits, because the squash
  merge title becomes the changelog entry and decides the version
  bump: `feat:` new capability, `fix:` bug fix, `docs:` docs only,
  `test:` tests only, `refactor:` no behavior change, `chore:`
  maintenance. A breaking change adds `!`, as in `feat!: ...`.
- Do not edit `CHANGELOG.md`, `version.txt`,
  `.release-please-manifest.json`, or the version in
  `uno-python/pyproject.toml` by hand. Release Please owns them and
  updates all of them in its release pull request.
- Every project suite runs through Docker CI. A new project adds a
  `Dockerfile.test` and tests in its folder, and `scripts/ci.sh`
  picks it up with no CI change.
- Run `bash scripts/ci.sh` before opening a pull request. It builds
  each suite image, runs it, and deletes containers and images after.
- Hardware checks are manual. State in the pull request what was
  checked on a real board and what was only checked with fakes.
