"""Test the numpydoc validate pre-commit hook."""

import ast
import importlib.resources
import inspect
import re
from pathlib import Path

import pytest

import numpydoc
from numpydoc.hooks.validate_docstrings import AstValidator, run_hook


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        (
            """
            from dataclasses import dataclass, field, InitVar, KW_ONLY
            from typing import ClassVar

            @dataclass
            class Example:
                count: int
                starting_value: InitVar[int]
                category: ClassVar[str] = "common"
                cached: int = field(init=False)
                _: KW_ONLY
                label: str = "default"
            """,
            ("count", "starting_value", "label"),
        ),
        (
            """
            import dataclasses as dc

            @dc.dataclass(kw_only=True)
            class Example:
                label: str = "default"
                priority: int = dc.field(kw_only=False)
            """,
            ("priority", "label"),
        ),
        (
            """
            from dataclasses import dataclass

            @dataclass
            class Example:
                count: int

                def __init__(self, value):
                    self.count = value
            """,
            ("value",),
        ),
        (
            """
            from dataclasses import dataclass

            @dataclass(init=False)
            class Example:
                count: int
            """,
            (),
        ),
        (
            """
            from another_module import dataclass

            @dataclass
            class Example:
                count: int
            """,
            (),
        ),
    ],
)
def test_dataclass_signature_parameters(source, expected, tmp_path):
    """Use constructor fields for PR02 without importing the target module."""
    module = ast.parse(inspect.cleandoc(source))
    validator = AstValidator(
        ast_node=module.body[-1],
        filename=tmp_path / "example.py",
        obj_name="Example",
        ancestry=[module],
    )
    assert validator.signature_parameters == expected


def test_dataclass_unknown_parameters(tmp_path):
    """Report PR02 for a misspelled parameter, not for a dataclass field."""
    module = ast.parse(
        inspect.cleandoc(
            '''
            from dataclasses import dataclass

            @dataclass
            class Example:
                """Count entries.

                Parameters
                ----------
                count : int
                    Number of entries.
                colour : str
                    Not a constructor field.
                """
                count: int
            '''
        )
    )
    validator = AstValidator(
        ast_node=module.body[-1],
        filename=tmp_path / "example.py",
        obj_name="Example",
        ancestry=[module],
    )
    assert validator.parameter_mismatches == [
        ("PR02", "Unknown parameters {'colour'}"),
    ]


@pytest.fixture
def example_module(request):
    # TODO: When Python3.13 is the minimum version supported version, this
    # can be simplified to:
    # with importlib.resources.path(numpydoc, "tests/hooks/example_module.py") as fpath:
    #     fullpath = str(fpath)
    with importlib.resources.path(numpydoc, "tests") as fpath:
        fullpath = str(fpath / "hooks/example_module.py")
    return str(fullpath)


@pytest.mark.parametrize("config", [None, "fake_dir"])
def test_validate_hook(example_module, config, capsys):
    """Test that a file is correctly processed in the absence of config files."""

    expected = inspect.cleandoc(
        f"""
        {example_module!s}:4: ES01 No extended summary found

        {example_module!s}:4: PR01 Parameters {{'name'}} not documented

        {example_module!s}:4: SA01 See Also section not found

        {example_module!s}:4: EX01 No examples section found

        {example_module!s}:8: ES01 No extended summary found

        {example_module!s}:8: SA01 See Also section not found

        {example_module!s}:8: EX01 No examples section found

        {example_module!s}:17: ES01 No extended summary found

        {example_module!s}:17: PR01 Parameters {{'**kwargs'}} not documented

        {example_module!s}:17: PR07 Parameter "*args" has no description

        {example_module!s}:17: SA01 See Also section not found

        {example_module!s}:17: EX01 No examples section found

        {example_module!s}:26: SS05 Summary must start with infinitive verb, not third person (e.g. use "Generate" instead of "Generates")

        {example_module!s}:26: ES01 No extended summary found

        {example_module!s}:26: SA01 See Also section not found

        {example_module!s}:26: EX01 No examples section found

        {example_module!s}:30: GL08 The object does not have a docstring

        {example_module!s}:31: SA01 See Also section not found

        {example_module!s}:31: EX01 No examples section found

        {example_module!s}:46: SA01 See Also section not found

        {example_module!s}:46: EX01 No examples section found

        {example_module!s}:58: ES01 No extended summary found

        {example_module!s}:58: PR01 Parameters {{'name'}} not documented

        {example_module!s}:58: SA01 See Also section not found

        {example_module!s}:58: EX01 No examples section found
        """
    )

    return_code = run_hook([example_module], config=config)
    assert return_code == 1
    assert capsys.readouterr().err.strip() == expected


def test_validate_hook_with_ignore(example_module, capsys):
    """
    Test that a file is correctly processed in the absence of config files
    with command line ignore options.
    """

    expected = inspect.cleandoc(
        f"""
        {example_module!s}:4: PR01 Parameters {{'name'}} not documented

        {example_module!s}:17: PR01 Parameters {{'**kwargs'}} not documented

        {example_module!s}:17: PR07 Parameter "*args" has no description

        {example_module!s}:26: SS05 Summary must start with infinitive verb, not third person (e.g. use "Generate" instead of "Generates")

        {example_module!s}:30: GL08 The object does not have a docstring

        {example_module!s}:58: PR01 Parameters {{'name'}} not documented
        """
    )

    return_code = run_hook([example_module], ignore=["ES01", "SA01", "EX01"])

    assert return_code == 1
    assert capsys.readouterr().err.strip() == expected


def test_validate_hook_with_toml_config(example_module, tmp_path, capsys):
    """
    Test that a file is correctly processed with the config coming from
    a pyproject.toml file.
    """

    with open(tmp_path / "pyproject.toml", "w") as config_file:
        config_file.write(
            inspect.cleandoc(
                """
                [tool.numpydoc_validation]
                checks = [
                    "all",
                    "EX01",
                    "SA01",
                    "ES01",
                ]
                exclude = '\\.__init__$'
                override_SS05 = [
                    '^Creates',
                ]
                """
            )
        )

    expected = inspect.cleandoc(
        f"""
        {example_module!s}:4: PR01 Parameters {{'name'}} not documented

        {example_module!s}:17: PR01 Parameters {{'**kwargs'}} not documented

        {example_module!s}:17: PR07 Parameter "*args" has no description

        {example_module!s}:30: GL08 The object does not have a docstring
        """
    )

    return_code = run_hook([example_module], config=tmp_path)
    assert return_code == 1
    assert capsys.readouterr().err.strip() == expected


def test_validate_hook_with_setup_cfg(example_module, tmp_path, capsys):
    """
    Test that a file is correctly processed with the config coming from
    a setup.cfg file.
    """

    with open(tmp_path / "setup.cfg", "w") as config_file:
        config_file.write(
            inspect.cleandoc(
                """
                [tool:numpydoc_validation]
                checks = all,EX01,SA01,ES01
                exclude = \\.__init__$
                override_SS05 = ^Creates
                """
            )
        )

    expected = inspect.cleandoc(
        f"""
        {example_module!s}:4: PR01 Parameters {{'name'}} not documented

        {example_module!s}:17: PR01 Parameters {{'**kwargs'}} not documented

        {example_module!s}:17: PR07 Parameter "*args" has no description

        {example_module!s}:30: GL08 The object does not have a docstring
        """
    )

    return_code = run_hook([example_module], config=tmp_path)
    assert return_code == 1
    assert capsys.readouterr().err.strip() == expected


def test_validate_hook_exclude_option_pyproject(example_module, tmp_path, capsys):
    """
    Test that a file is correctly processed with the config coming from
    a pyproject.toml file and exclusions provided.
    """

    with open(tmp_path / "pyproject.toml", "w") as config_file:
        config_file.write(
            inspect.cleandoc(
                r"""
                [tool.numpydoc_validation]
                checks = [
                    "all",
                    "EX01",
                    "SA01",
                    "ES01",
                ]
                exclude = [
                    '\.do_something$',
                    '\.__init__$',
                ]
                override_SS05 = [
                    '^Creates',
                ]
                """
            )
        )

    expected = inspect.cleandoc(
        f"""
        {example_module!s}:4: PR01 Parameters {{'name'}} not documented

        {example_module!s}:30: GL08 The object does not have a docstring
        """
    )

    return_code = run_hook([example_module], config=tmp_path)
    assert return_code == 1
    assert capsys.readouterr().err.strip() == expected


def test_validate_hook_exclude_option_setup_cfg(example_module, tmp_path, capsys):
    """
    Test that a file is correctly processed with the config coming from
    a setup.cfg file and exclusions provided.
    """

    with open(tmp_path / "setup.cfg", "w") as config_file:
        config_file.write(
            inspect.cleandoc(
                """
                [tool:numpydoc_validation]
                checks = all,EX01,SA01,ES01
                exclude = \\.NewClass$,\\.__init__$
                override_SS05 = ^Creates
                """
            )
        )

    expected = inspect.cleandoc(
        f"""
        {example_module!s}:4: PR01 Parameters {{'name'}} not documented

        {example_module!s}:17: PR01 Parameters {{'**kwargs'}} not documented

        {example_module!s}:17: PR07 Parameter "*args" has no description
        """
    )

    return_code = run_hook([example_module], config=tmp_path)
    assert return_code == 1
    assert capsys.readouterr().err.strip() == expected


@pytest.mark.parametrize(
    "file_exists, expected_code",
    [(True, 0), (False, 1)],
)
def test_validate_hook_exclude_files_option_pyproject(
    example_module, file_exists, expected_code, tmp_path
):
    """
    Test that the hook correctly processes the toml config and either includes
    or excludes files based on the `exclude_files` option.
    """
    exclude = str(example_module) if file_exists else "does_not_exist.py"

    with open(tmp_path / "pyproject.toml", "w") as config_file:
        config_file.write(
            inspect.cleandoc(
                f"""
                [tool.numpydoc_validation]
                checks = [
                    "all",
                    "EX01",
                    "SA01",
                    "ES01",
                ]
                exclude = '\\.__init__$'
                override_SS05 = [
                    '^Creates',
                ]
                exclude_files = [
                    '{re.escape(exclude)}',
                ]"""
            )
        )

    return_code = run_hook([example_module], config=tmp_path)
    assert return_code == expected_code  # Should not-report/report findings.


@pytest.mark.parametrize(
    "file_exists, expected_code",
    [(True, 0), (False, 1)],
)
def test_validate_hook_exclude_files_option_setup_cfg(
    example_module, file_exists, expected_code, tmp_path
):
    """
    Test that the hook correctly processes the setup config and either includes
    or excludes files based on the `exclude_files` option.
    """
    exclude = str(example_module) if file_exists else "does_not_exist.py"

    with open(tmp_path / "setup.cfg", "w") as config_file:
        config_file.write(
            inspect.cleandoc(
                f"""
                [tool:numpydoc_validation]
                checks = all,EX01,SA01,ES01
                exclude = \\.NewClass$,\\.__init__$
                override_SS05 = ^Creates
                exclude_files = {re.escape(exclude)}
                """
            )
        )

    return_code = run_hook([example_module], config=tmp_path)
    assert return_code == expected_code  # Should not-report/report findings.


def test_validate_hook_init_in_function(tmp_path, capsys):
    """Check that GL08 is reported for an ``__init__`` that is not a method.

    A function named ``__init__`` without a docstring is exempt from GL08 only
    when its direct parent is a class whose docstring documents the
    constructor parameters. Here the parent is a documented function, whose
    docstring must not be used in place of the class docstring.
    """
    fpath = tmp_path / "init_in_function.py"
    fpath.write_text(
        inspect.cleandoc(
            '''
            """Module docstring."""

            def outer(a):
                """
                Do nothing.

                Parameters
                ----------
                a : int
                    Not used.
                """

                def __init__(a):
                    pass
            '''
        )
    )
    (tmp_path / "pyproject.toml").write_text(
        '[tool.numpydoc_validation]\nchecks = ["all", "ES01", "SA01", "EX01"]\n'
    )

    return_code = run_hook([str(fpath)], config=tmp_path)
    assert return_code == 1
    assert capsys.readouterr().err.strip() == (
        f"{fpath!s}:13: GL08 The object does not have a docstring"
    )
