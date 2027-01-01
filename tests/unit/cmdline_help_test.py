#
# Copyright 2027 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Tests for the indentation of help text, which the docs render as reST."""

# Core packages
import textwrap

# 3rd party packages
import pytest

# Project packages
from sierra.core import cmdline
from sierra.core.cmdline import clean_help
from sierra.plugins import PluginCmdline

_USAGE = "Used by stage 4; can be omitted otherwise. If omitted: N/A."


def test_indentation_from_code_is_removed():
    help_text = """
             Does something, which
             takes two lines.
             """ + cmdline.BaseCmdline.stage_usage_doc([4])
    assert clean_help(help_text) == f"Does something, which\ntakes two lines.\n\n{_USAGE}"


def test_text_on_first_line():
    help_text = """ Does something, which
             takes two lines."""
    assert clean_help(help_text) == "Does something, which\ntakes two lines."


def test_lists_are_not_indented():
    help_text = """
             Choose one:

                 - ``a`` - The first,
                   which takes two lines.

                     - Nested

                 - ``b`` - The second.

             More text.
             """
    assert clean_help(help_text) == textwrap.dedent(
        """\
        Choose one:

        - ``a`` - The first,
          which takes two lines.

            - Nested

        - ``b`` - The second.

        More text."""
    )


@pytest.mark.parametrize("text", ["One line.", "Text:\n\n- a\n  b\n\n- c", ""])
def test_clean_text_is_not_changed(text):
    assert clean_help(text) == text


def test_all_options_are_cleaned():
    plugin = PluginCmdline([], [4])
    messy = "\n      Text.\n      "
    actions = [
        plugin.stage4.add_argument("--in-group", help=messy),
        plugin.parser.add_argument("--in-parser", help=messy),
    ]
    assert [a.help for a in actions] == ["Text.", "Text."]
