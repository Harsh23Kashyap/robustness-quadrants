import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('prepare_data', Path(__file__).parents[1]/'scripts/prepare_data.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ArchivePaths(unittest.TestCase):
    def test_relative_bird_path(self):
        self.assertEqual(str(module.safe_name('001.Bird/image.jpg')), '001.Bird/image.jpg')

    def test_traversal_and_absolute_paths(self):
        for name in ['../escape', '/escape', 'safe/../../escape', 'safe\\escape']:
            with self.subTest(name=name), self.assertRaises(ValueError):
                module.safe_name(name)
