# pytest conventions

Scope: how to write and review a pytest test. Order of proof (runtime before
regression), layer selection and the ban on mocks and monkeypatching belong to
`$tdd-workflow`; verbs, testmon and selection belong to
`rules/workflow/canonical-commands.md`. Use the plugins, fixtures and markers the
project declares; assume none. Naming and docstring styles apply only when the project
declares them; otherwise follow its existing tests.

## Writing

- **One observable concept per test.** Several `assert`s are fine only when they
  describe the same outcome (status and body of one call); unrelated outcomes get
  separate tests.
- **No magic values.** Business-meaningful values are named constants or enums owned by
  the project; floats use `pytest.approx`; identity uses `is None`, `is True`.
- **Public interface only.** No private methods, internal state or call counts; assert
  the return value and the durable observable effect.
- **Expected exception**: `pytest.raises(Type, match="...")`, never `try/except`.
- A test name should say what broke when it fails; follow the project's declared naming
  convention if it has one.

## Inputs and isolation

- **Input tables**: `@pytest.mark.parametrize` with readable `ids`, one row per case and
  no `if` inside the test.
- **Self-contained**: no test depends on another's order. A `yield` fixture owns setup
  and teardown; scope is `function`, wider only for intentional, immutable shared state.
- **Time and waiting**: no `time.sleep`. Inject the clock through the project's typed
  boundary or wait on an observable condition with an explicit bound.
- **conftest** holds pytest wiring (fixtures, plugins); declarations, builders and
  constants stay with the project owner.
- **Markers** (`slow`, `integration`) are declared in project configuration with strict
  checking and selected through the canonical verbs.
- **Async**: use the plugin the project declares, with async fixtures under the same
  scope convention.

## Review

For each test, name the broken convention, cite the line and rewrite it. A test that
passes with and without the fix proves nothing (`$verification-loop`); coverage shows
missing paths, not correctness.
