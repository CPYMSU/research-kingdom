import tempfile
import unittest
from pathlib import Path
import project
import logic_check


class Protocol(unittest.TestCase):
    def test_workflow(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder).resolve() / 'project'
            project.start(work, 'logic-map')
            with self.assertRaises(FileExistsError):
                project.start(work, 'general')
            with self.assertRaises(ValueError):
                project.inspect(work, True)
            plan = work / 'PROTOCOL.md'
            plan.write_text('Version one', encoding='utf8')
            self.assertIn('Saved', project.inspect(work, True))
            self.assertIn('Current', project.inspect(work, True))
            plan.write_text('Version two', encoding='utf8')
            self.assertIn('Unfrozen', project.inspect(work))
            project.inspect(work, True)
            files = sorted((work / 'locks').glob('*.md'))
            self.assertEqual(len(files), 2)
            self.assertEqual(files[0].read_bytes(), b'Version one')
            files[0].write_bytes(b'altered')
            with self.assertRaises(ValueError):
                project.inspect(work)

    def test_checkout(self):
        with self.assertRaises(ValueError):
            project.start(project.ROOT / 'scratch', 'general')

    def test_math(self):
        logic_check.check()
