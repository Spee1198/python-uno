# Changelog

All notable changes to this repo are recorded here, newest first.
Versions follow semantic versioning. A release is a milestone, not
every merged pull request.

## Unreleased

### Added

- Docker-first CI: `scripts/ci.sh` finds every `Dockerfile.test`,
  runs each suite in its container, and deletes containers and
  images on exit.
- Fake-serial pytest suite for `uno-python`, 22 tests, no board
  attached.
- Root README with architecture, serial protocol, CI, release
  policy, and known limits.

## 0.1.0

First release, cut after the Docker CI pull request merges and its
check passes: tested `uno-python` library, shared firmware, and the
one-joint arm project.
