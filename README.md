<p align="center"><a href="https://valkyrja.io" target="_blank">
    <img src="https://raw.githubusercontent.com/valkyrjaio/art/refs/heads/26.x/long-banner/orange/python.png" width="100%">
</a></p>

# Valkyrja Forseti (Python)

The Python harness for the test vectors of [`valkyrjaio/forseti`][forseti url]. A
vector states one behavior of Valkyrja as data, and every language port runs the same
vectors.

<p>
    <a href="https://pypi.org/project/valkyrja-ci-forseti/"><img src="https://img.shields.io/pypi/v/valkyrja-ci-forseti.svg" alt="Latest Version on PyPI"></a>
    <a href="https://pypi.org/project/valkyrja-ci-forseti/"><img src="https://img.shields.io/pypi/pyversions/valkyrja-ci-forseti.svg" alt="Supported Python Version"></a>
    <a href="https://github.com/valkyrjaio/ci-forseti-python/blob/master/LICENSE.md"><img src="https://img.shields.io/github/license/valkyrjaio/ci-forseti-python.svg" alt="License"></a>
    <a href="https://github.com/valkyrjaio/ci-forseti-python/actions/workflows/ci.yml?query=branch%3Amaster"><img src="https://github.com/valkyrjaio/ci-forseti-python/actions/workflows/ci.yml/badge.svg?branch=master" alt="CI Status"></a>
</p>

## Installation

The first version of this package is 27.0.0. Its work lands on the
[`master`][master url] branch.

## Running the CI Tools

Each tool has its own directory in `.github/ci/`, and the root [poe][poe url] tasks run
them:

```sh
uv run poe ci                # run every check
uv run poe ruff-format       # format the code
uv run poe pytest-coverage   # run the tests with their coverage
```

## Versioning and Release Process

This package follows [semantic versioning][semantic versioning url] with a
major release every year, and support for each major version for 2 years
from the date of release.

For more information see our
[Versioning and Release Process documentation][Versioning and Release Process url].

## Contributing

This package is an open-source, community-driven project.

See [`CONTRIBUTING.md`][contributing url] for the submission process and
[`VOCABULARY.md`][vocabulary url] for the terminology used across Valkyrja.

## Security Issues

If you discover a security vulnerability, please follow our
[disclosure procedure][security vulnerabilities url].

## License

This package is open-source software licensed under the
[MIT license][MIT license url]. See [`LICENSE.md`](./LICENSE.md).

[forseti url]: https://github.com/valkyrjaio/forseti
[master url]: https://github.com/valkyrjaio/ci-forseti-python/tree/master
[poe url]: https://poethepoet.natn.io/
[vocabulary url]: https://github.com/valkyrjaio/.github/blob/26.x/VOCABULARY.md
[contributing url]: https://github.com/valkyrjaio/.github/blob/26.x/CONTRIBUTING.md
[security vulnerabilities url]: https://github.com/valkyrjaio/.github/blob/26.x/SECURITY.md
[Versioning and Release Process url]: https://github.com/valkyrjaio/architecture/blob/master/convention/VERSIONING.md
[semantic versioning url]: https://semver.org/
[MIT license url]: https://opensource.org/licenses/MIT
