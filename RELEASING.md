# Releasing

1. On a branch: move the entries under "Unreleased" in `CHANGELOG.md` to a new version and set
   it in `pyproject.toml` and as `__version__` in `findort/__init__.py`.
   `python scripts/check_version.py` must pass. Open a pull request and merge it.
2. Tag the merge commit on `main` and push the tag:

   ```bash
   git checkout main && git pull
   git tag v1.0.0 && git push origin v1.0.0
   ```

3. The workflow **Release** checks that the tag matches the version, runs the tests, builds
   sdist and wheel, publishes them to PyPI with trusted publishing (environment `pypi`) and
   creates the GitHub Release with the files. Pre-releases use PEP 440: `v1.1.0rc1`.

A published version never changes. Fix mistakes with a new patch version.
