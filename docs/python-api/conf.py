# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
"""Build the public reference from the installed wheel, including its PyO3 classes."""

from sphinx.application import Sphinx

project = "RAVEN Python API"
author = "RAVEN contributors"
copyright = "2026, RAVEN contributors"
extensions = ["sphinx.ext.autodoc", "sphinx.ext.napoleon"]
html_theme = "alabaster"
html_title = "RAVEN Python API"
html_show_sourcelink = False
html_copy_source = False
html_use_index = True
html_last_updated_fmt = None
html_domain_indices = False
html_search_language = "en"
language = "en"
autodoc_typehints = "signature"
autodoc_member_order = "alphabetical"
autodoc_preserve_defaults = False
# Native construction details remain implementation-owned; the factories carry the public signatures.
napoleon_use_ivar = True


def describe_measurement_union(app: Sphinx, what: str, name: str, obj: object,
                               options: object, lines: list[str]) -> None:
    """Describe the public alias while autodoc renders its actual member types."""
    if name == "raven_pnm.DecodedMeasurement":
        lines[:] = ["Measurement types returned by PnmFile.decode()."]


def setup(app: Sphinx) -> None:
    """Replace the interpreter-specific built-in union docstring for this one alias."""
    app.connect("autodoc-process-docstring", describe_measurement_union)
