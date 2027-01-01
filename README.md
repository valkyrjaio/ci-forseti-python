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

```sh
uv add --dev valkyrja-ci-forseti
```

## Usage

A repository that runs the vectors has a `parity.json` at its root. The file
pins a revision of Forseti, and it declares the components that must pass:

```json
{
  "vectors": "0123456789abcdef0123456789abcdef01234567",
  "components": ["container"]
}
```

`VALKYRJA_VECTORS_PATH` names a checkout of Forseti at that revision. The
package reads the checkout, and it never downloads one.

`VectorLoader` gives the cases of one operation. A map whose only key is
`fixture` becomes the path of a copy, so a test can change the file:

```python
from pathlib import Path

from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.vector.vector_loader import VectorLoader

loader = VectorLoader(Checkout.from_environment(), Manifest(Path("parity.json")))

for case in loader.get_cases("container.manager.child-container.get-service"):
    ...  # case.input, and one of case.expect, case.throws and case.fails
```

`VectorInput` reads each value of an input as the type that the test needs. A
value of another type is a defect of the test. `optional` gives None for null,
and for a key that the input does not hold:

```python
from valkyrja.forseti.vector.vector_input import VectorInput

case_input = VectorInput.map(case.input)

path = VectorInput.string(case_input.get("path"))
length = VectorInput.optional(case_input.get("length"), VectorInput.integer)
mode = VectorInput.name(case_input.get("mode"), {"READ": Mode.READ, "WRITE": Mode.WRITE})
```

`VectorRunner` runs one case. It gives the input to your consumer, compares the
result with the case, and gives an `Outcome`. It raises no error for a case that
does not pass:

```python
from pathlib import Path

from valkyrja.forseti.vector.code_trees import CodeTrees
from valkyrja.forseti.vector.vector_input import VectorInput
from valkyrja.forseti.vector.vector_runner import VectorRunner

runner = VectorRunner(CodeTrees(Path("src"), [Path("tests")]))
outcome = runner.check(case, lambda case_input: greet(VectorInput.string(case_input)))
```

`CodeTrees` names your source directory and your test directories. An error of
Python itself, such as a `ZeroDivisionError`, is a defect of the test when a file
of the tests raised it, and a result of your code when a file of the source did.
An argument of a wrong type can raise inside your code, and it then counts as a
result of your code. `VectorInput` gives each argument the right type.

The result holds only None, booleans, numbers, strings, lists and dicts. Turn any
other value into one of those, such as a tuple into a list and a case of an enum
into its name.

- `VectorRunner.any_order(items)` marks a list whose order does not count.
- `VectorRunner.unsupported(reason)` reports that your code lacks the operation.
- The second argument of the constructor gives the shared names of a throwable,
  where they are not the class name.

`run_steps()` runs the steps of an input and gives the result of each one. Your
function maps each call to your code, and a call that it does not know is a
defect of the test:

```python
from valkyrja.forseti.throwable.exception.vector_defect_exception import VectorDefectException
from valkyrja.forseti.vector.data.vector_step import VectorStep

counter = Counter()


def run_step(step: VectorStep) -> object:
    match step.call:
        case "add":
            counter.add(VectorInput.integer(step.args[0]))

            return None
        case "total":
            return counter.get_total()
        case _:
            raise VectorDefectException(f"The test maps no call `{step.call}`")


outcome = runner.check(
    case,
    lambda case_input: runner.run_steps(VectorInput.map(case_input).get("steps"), run_step),
)
```

A third argument turns the raw result of a step into neutral data.
`run_nested_steps()` runs the steps that an argument of a call holds.

`VectorReporter` connects the cases to pytest. `provide_vectors()` runs a test once
for each case of an operation, and `assert_vector()` checks one case:

```python
from pathlib import Path

from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.vector.code_trees import CodeTrees
from valkyrja.forseti.vector.data.vector_case import VectorCase
from valkyrja.forseti.vector.vector_input import VectorInput
from valkyrja.forseti.vector.vector_loader import VectorLoader
from valkyrja.forseti.vector.vector_reporter import VectorReporter
from valkyrja.forseti.vector.vector_runner import VectorRunner

reporter = VectorReporter(
    VectorLoader(Checkout.from_environment(), Manifest(Path("parity.json"))),
    VectorRunner(CodeTrees(Path("src"), [Path("tests")])),
)


@reporter.provide_vectors("sample.greeter.greet")
def test_greet(case: VectorCase) -> None:
    reporter.assert_vector(case, lambda case_input: greet(VectorInput.string(case_input)))
```

Name the parameter of the test `case`, because each case has that name. A gap and a
skip mark the test as skipped. A failure and a defect fail it. `assert_outcome()`
reports an outcome of `VectorParity` in the same way.

`VectorParity` checks the repository itself. Each check gives an `Outcome`, and
it raises nothing for a check that does not pass:

- `pinned_revision()`: the checkout is at the pinned revision, with no local
  change.
- `known_components()` and `known_adapters()`: Forseti has vectors for each
  component and each adapter that `parity.json` declares.
- `consumers()`: the tests use each operation of a component. It takes the
  operations that the tests use, and `get_consumed_operations()` reads them from
  the source of the tests.

```python
from pathlib import Path

from valkyrja.forseti.checkout.checkout import Checkout
from valkyrja.forseti.manifest.manifest import Manifest
from valkyrja.forseti.vector.vector_parity import VectorParity

parity = VectorParity(Checkout.from_environment(), Manifest(Path("parity.json")))
outcome = parity.pinned_revision()

# outcome.status is an OutcomeStatus, and outcome.message gives the reason

outcome = parity.consumers("container", parity.get_consumed_operations(Path("tests")))
```

Write the operation as a literal string, as the first argument and without its
name. An operation in a constant or a variable does not count. Where your tests
load the cases through a function of your own, name that function in
`_CONSUMER_METHODS` in a subclass of `VectorParity`. The list replaces the default
one, which holds `get_cases` and `provide_vectors`. Name each of those that your
tests call too:

```python
VectorCases.provide("container.manager.child-container.get-service")


class AppVectorParity(VectorParity):
    _CONSUMER_METHODS = ("provide",)
```

A `VectorDefectException` reports a manifest, a checkout or a vector file that
is not valid, and a test file that cannot be read.
[`TEST_VECTOR_HARNESS.md`][harness url] holds the full rules.

## Running the CI Tools

Each tool has its own directory in `.github/ci/`, and the root [poe][poe url] tasks run
them:

```sh
uv run poe ci                # run every check; the tests need VALKYRJA_VECTORS_PATH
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
[harness url]: https://github.com/valkyrjaio/architecture/blob/master/convention/TEST_VECTOR_HARNESS.md
[poe url]: https://poethepoet.natn.io/
[vocabulary url]: https://github.com/valkyrjaio/.github/blob/26.x/VOCABULARY.md
[contributing url]: https://github.com/valkyrjaio/.github/blob/26.x/CONTRIBUTING.md
[security vulnerabilities url]: https://github.com/valkyrjaio/.github/blob/26.x/SECURITY.md
[Versioning and Release Process url]: https://github.com/valkyrjaio/architecture/blob/master/convention/VERSIONING.md
[semantic versioning url]: https://semver.org/
[MIT license url]: https://opensource.org/licenses/MIT
