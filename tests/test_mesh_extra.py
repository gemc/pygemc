"""Mesh commands remain usable for help and explain how to install their optional backend."""

from contextlib import redirect_stdout
import importlib.util
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


UTILITIES = Path(__file__).resolve().parents[1] / 'src/pygemc/utilities'


def load_command(name):
    spec = importlib.util.spec_from_file_location(name, UTILITIES / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MeshExtraTests(unittest.TestCase):
    def test_help_works_without_pymeshlab(self):
        for name in ('cure_mesh', 'remove_holes'):
            with self.subTest(command=name), patch.dict(sys.modules, {'pymeshlab': None}), \
                 redirect_stdout(io.StringIO()) as output:
                command = load_command(name)
                with self.assertRaises(SystemExit) as exit_status:
                    command.main(['--help'])
                self.assertEqual(exit_status.exception.code, 0)
                self.assertIn('usage:', output.getvalue())

    def test_missing_backend_explains_extra_and_interpreter_requirement(self):
        for name in ('cure_mesh', 'remove_holes'):
            with self.subTest(command=name), patch.dict(sys.modules, {'pymeshlab': None}):
                command = load_command(name)
                with self.assertRaises(SystemExit) as exit_status:
                    command.main(['input.stl'])
                message = str(exit_status.exception)
                self.assertIn('pygemc[mesh]', message)
                self.assertIn('Python version supported by pymeshlab', message)


if __name__ == '__main__':
    unittest.main()
