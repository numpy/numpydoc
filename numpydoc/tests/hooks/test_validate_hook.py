"""Test the numpydoc validate pre-commit hook."""

import importlib.resources
import inspect
import re
from pathlib import Path

import pytest

import numpydoc
from numpydoc.hooks.validate_docstrings import run_hook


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

        {example_module!s}:11: GL08 The object does not have a docstring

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

        {example_module!s}:11: GL08 The object does not have a docstring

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


def run_hook_on_source(source, tmp_path):
    """
    Run the hook on a module containing ``source``, checking parameters only.

    The config enables only PR01 (parameter not documented), PR02 (unknown
    parameter) and PR03 (wrong parameter order). This keeps the output
    independent of unrelated checks, such as a missing module docstring.

    Returns the return code of the hook and the path of the module, which is
    the prefix of every issue the hook reports.
    """
    with open(tmp_path / "pyproject.toml", "w") as config_file:
        config_file.write(
            inspect.cleandoc(
                """
                [tool.numpydoc_validation]
                checks = ["PR01", "PR02", "PR03"]
                """
            )
        )

    module_path = tmp_path / "dataclass_module.py"
    with open(module_path, "w") as module_file:
        module_file.write(inspect.cleandoc(source))

    return run_hook([str(module_path)], config=tmp_path), module_path


@pytest.mark.parametrize(
    "decorator",
    [
        "@dataclass",
        "@dataclass(frozen=True)",
        "@dataclasses.dataclass",
        "@dataclasses.dataclass(frozen=True)",
    ],
)
def test_validate_hook_dataclass_fields_are_parameters(decorator, tmp_path, capsys):
    """
    Test that the fields of a dataclass are accepted as documented parameters.

    A dataclass has no ``__init__`` in its source, so the hook has to read the
    parameters from the field declarations. Without that, every documented
    field is reported as PR02 (unknown parameter). All four ways of writing
    the decorator are covered: bare or called, imported name or dotted name.
    """

    source = f'''
        import dataclasses
        from dataclasses import dataclass


        {decorator}
        class Point:
            """
            A point in the plane.

            Parameters
            ----------
            x : float
                The x coordinate.
            y : float
                The y coordinate.
            """

            x: float
            y: float
        '''

    return_code, _ = run_hook_on_source(source, tmp_path)

    assert return_code == 0
    assert capsys.readouterr().err == ""


def test_validate_hook_dataclass_field_kinds(tmp_path, capsys):
    """
    Test that the hook picks the right dataclass declarations, in source order.

    Fields with and without a default, with a default factory, and ``InitVar``
    pseudo-fields are parameters of the generated ``__init__``. Class variables,
    ``field(init=False)``, assignments without an annotation and methods are
    not. The docstring documents exactly the parameters in the order they are
    declared, so the hook must report nothing: a missed field would give PR02,
    a wrongly included declaration PR01, and a different order PR03.
    """

    source = '''
        from dataclasses import InitVar, dataclass, field
        from typing import ClassVar


        @dataclass
        class Example:
            """
            A dataclass with every kind of declaration.

            Parameters
            ----------
            a : int
                A field without a default.
            b : str
                A field with a default.
            d : list
                A field with a default factory.
            f : int
                An init-only variable.
            """

            a: int
            b: str = "hi"
            c: ClassVar[int] = 0
            d: list = field(default_factory=list)
            e: int = field(init=False)
            f: InitVar[int] = 0
            count = 0

            def method(self):
                pass
        '''

    return_code, _ = run_hook_on_source(source, tmp_path)

    assert return_code == 0
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize(
    "declaration",
    [
        "extra: ClassVar[int] = 0",
        "extra: typing.ClassVar[int] = 0",
        "extra: int = field(init=False)",
        "extra: int = dataclasses.field(init=False)",
    ],
)
def test_validate_hook_dataclass_non_init_fields(declaration, tmp_path, capsys):
    """
    Test that documenting a non-parameter of a dataclass is reported as PR02.

    A class variable and a field declared with ``field(init=False)`` are not
    accepted by the generated ``__init__``. Listing one of them in the
    Parameters section must give PR02 (unknown parameter), whether ``ClassVar``
    and ``field`` are written as imported names or as dotted names.
    """

    source = f'''
        import dataclasses
        import typing
        from dataclasses import dataclass, field
        from typing import ClassVar


        @dataclass
        class Example:
            """
            A dataclass that documents a name that is not a parameter.

            Parameters
            ----------
            x : float
                A regular field.
            extra : int
                Not a parameter of the generated constructor.
            """

            x: float
            {declaration}
        '''

    return_code, module_path = run_hook_on_source(source, tmp_path)

    # Line 8 is the ``class`` statement of the module written above.
    expected = f"{module_path!s}:8: PR02 Unknown parameters {{'extra'}}"
    assert return_code == 1
    assert capsys.readouterr().err.strip() == expected


def test_validate_hook_dataclass_explicit_init(tmp_path, capsys):
    """
    Test that an ``__init__`` written in a dataclass decides its parameters.

    The ``dataclass`` decorator does not replace an ``__init__`` defined in
    the class body, so the fields are not parameters of such a class. The
    ``__init__`` here takes no arguments, which also checks that an empty
    parameter list is not mistaken for a missing ``__init__``. Documenting the
    field must therefore give PR02 (unknown parameter).
    """

    source = '''
        from dataclasses import dataclass


        @dataclass
        class Example:
            """
            A dataclass with its own constructor.

            Parameters
            ----------
            x : float
                A field that the constructor does not accept.
            """

            x: float

            def __init__(self):
                self.x = 0.0
        '''

    return_code, module_path = run_hook_on_source(source, tmp_path)

    # Line 5 is the ``class`` statement of the module written above.
    expected = f"{module_path!s}:5: PR02 Unknown parameters {{'x'}}"
    assert return_code == 1
    assert capsys.readouterr().err.strip() == expected


def test_validate_hook_class_with_init_and_annotations(tmp_path, capsys):
    """
    Test that a regular class takes its parameters from ``__init__`` only.

    The class is not a dataclass, so its annotated attribute is not a
    parameter and does not have to be documented. The hook must report
    neither PR01 (parameter not documented) for the attribute nor PR02
    (unknown parameter) for the documented ``__init__`` argument.
    """

    source = '''
        class Example:
            """
            A regular class with an annotated attribute.

            Parameters
            ----------
            name : str
                The argument of the constructor.
            """

            x: float

            def __init__(self, name):
                self.name = name
        '''

    return_code, _ = run_hook_on_source(source, tmp_path)

    assert return_code == 0
    assert capsys.readouterr().err == ""


def test_validate_hook_annotations_without_dataclass(tmp_path, capsys):
    """
    Test that annotated attributes are parameters only in a dataclass.

    A class without the ``dataclass`` decorator and without ``__init__`` takes
    no arguments, so documenting its annotated attribute as a parameter must
    give PR02 (unknown parameter).
    """

    source = '''
        class Example:
            """
            A regular class without a constructor.

            Parameters
            ----------
            x : float
                An attribute, not a parameter.
            """

            x: float
        '''

    return_code, module_path = run_hook_on_source(source, tmp_path)

    # Line 1 is the ``class`` statement of the module written above.
    expected = f"{module_path!s}:1: PR02 Unknown parameters {{'x'}}"
    assert return_code == 1
    assert capsys.readouterr().err.strip() == expected
