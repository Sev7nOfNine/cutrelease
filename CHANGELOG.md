# Changelog

## v0.1.0

### Features
- bump the version in `pyproject.toml` or `package.json` (or an explicit value)
- generate grouped release notes from commits since the last tag
- commit the bump, create an annotated tag, and optionally push
- optionally create a GitHub release with the generated notes
- `--dry-run` prints the full plan and changes nothing
- zero runtime dependencies (standard library only)

Initial release.
