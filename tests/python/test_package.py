from importlib.metadata import version

import quixote


def test_native_version_matches_distribution():
    """The native build must retain the Python package's release suffix."""
    assert quixote.__version__ == version("quixote-engine")
