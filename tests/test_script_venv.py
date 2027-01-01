# -*- coding: utf-8 -*-

""" Test script_venv routines """
from unittest.mock import Mock, ANY

from click import echo

from script_venv import cli

from .test_config import VenvConfigFixtures
from .utils import config_read, venv_exists, CliObjectRunner, StringContaining


class TestCliScripts(VenvConfigFixtures):
    def test_verbose_script(self, venv_deps: Mock, config_deps: Mock):
        config_read(config_deps, {self.CWD_sv_cfg: "[SCRIPTS]\nSample.py = test"})
        venv_exists(venv_deps, self.CWD_sv_test)
        venv_deps.echo.side_effect = echo

        def run(cmd, env):
            echo("child output")
            return 7

        venv_deps.runner.side_effect = run
        result = CliObjectRunner(config_deps).invoke(
            cli.main, ['--verbose', 'Sample.py', 'two words'])

        assert result.exit_code == 7
        lines = result.output.splitlines()
        assert lines[0].startswith("Running ")
        assert "Sample.py 'two words'" in lines[0]
        assert lines[1:] == ["child output", "Exit code: 7"]
        venv_deps.runner.assert_called_once_with(
            [ANY, 'Sample.py', 'two words'], env=ANY)

    def test_verbose_install(self, venv_deps: Mock, config_deps: Mock):
        config_read(config_deps, {self.CWD_sv_cfg: "[test]\nrequirements = wheel"})
        venv_exists(venv_deps, self.CWD_sv_test)
        venv_deps.echo.side_effect = echo
        venv_deps.runner.return_value = 0

        result = CliObjectRunner(config_deps).invoke(
            cli.main, ['-V', ':create', 'test'])

        assert result.exit_code == 0
        assert ' -m pip install wheel\nExit code: 0\n' in result.output

    def test_cli_script_exists(self, venv_deps: Mock, config_deps: Mock):
        config_read(config_deps, {self.CWD_sv_cfg: "[SCRIPTS]\nSample.py = test\n\n[test]"})
        venv_exists(venv_deps, self.CWD_sv_test)

        CliObjectRunner(config_deps).invoke(cli.main, ['Sample.py', '--version'])

        assert not venv_deps.creator.called
        venv_deps.runner.assert_called_once_with([ANY, 'Sample.py', '--version'], env=ANY)
        venv_deps.echo.assert_not_called()

    def test_cli_script_missing(self, venv_deps: Mock, config_deps: Mock):
        config_read(config_deps, {self.CWD_sv_cfg: "[SCRIPTS]\nSample.py = test\n\n[test]"})
        venv_exists(venv_deps)

        CliObjectRunner(config_deps).invoke(cli.main, ['Sample.py', '--version'])

        assert venv_deps.creator.called
        venv_deps.runner.assert_any_call([ANY, 'Sample.py', '--version'], env=ANY)

    def test_cli_venv_exists(self, venv_deps: Mock, config_deps: Mock):
        config_read(config_deps, {self.CWD_sv_cfg: "[SCRIPTS]\nSample.py = test\n\n[test]"})
        venv_exists(venv_deps, self.CWD_sv_test)

        CliObjectRunner(config_deps).invoke(cli.main, ['test', '--version'])

        assert not venv_deps.creator.called
        venv_deps.runner.assert_called_once_with([StringContaining('test'), '--version'], env=ANY)

    def test_cli_venv_missing(self, venv_deps: Mock, config_deps: Mock):
        config_read(config_deps, {self.CWD_sv_cfg: "[SCRIPTS]\nSample.py = test\n\n[test]"})
        venv_exists(venv_deps)

        CliObjectRunner(config_deps).invoke(cli.main, ['test', '--version'])

        assert venv_deps.creator.called
        venv_deps.runner.assert_any_call([StringContaining('test'), '--version'], env=ANY)
