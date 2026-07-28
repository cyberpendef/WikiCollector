"""Command-line interface layer for WikiCollector.

This module will parse terminal arguments and call application services. It is
allowed to produce intentional user-facing terminal output, but it should not
contain business logic such as article validation, API parsing, or filesystem
storage rules.

CONCEPT: Command-line interface boundary.
    A CLI boundary translates human input from the terminal into structured
    service calls. Keeping this boundary small makes the same service logic
    reusable from tests, APIs, and graphical interfaces later.
"""


def main() -> int:
    """Run the WikiCollector command-line interface.

    Returns:
        Process exit code. ``0`` means success by convention, while non-zero
        values represent errors.

    Side effects:
        This placeholder currently performs no I/O. Later versions will parse
        command-line arguments and print concise user-facing summaries.
    """

    return 0

