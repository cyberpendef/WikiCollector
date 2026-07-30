"""Application entry point for WikiCollector.

This module exists so users and scripts have one obvious place to start the
program. It intentionally stays thin: real command-line parsing belongs in
``collector.cli`` so the application can also grow other entry points later,
such as tests, a REST API, or a GUI.

ARCHITECTURE: Thin entry point.
    A thin entry point keeps startup code separate from business logic. That
    makes the framework easier to test because tests can call services directly
    without pretending to be a terminal user.
"""

from collector.cli import main

# ^ This import delegates application startup to the CLI layer.
#   Importing this function should not parse arguments or perform work by
#   itself. Work starts only when ``main()`` is called below.


if __name__ == "__main__":
    # The ``__name__`` guard is a standard Python pattern.
    # It means this block runs when executing ``python main.py``, but not when
    # a test or another module imports ``main``.
    raise SystemExit(main())

