"""The Research Kingdom Skill rolls its middle version number over after nine."""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guide


class ReleaseVersionTests(unittest.TestCase):
    def test_feature_rollover(self):
        source = guide.entry().read_text(encoding="utf-8-sig")
        metadata = source.split("---", 2)[1]
        versions = re.findall(r'^\s*version:\s*["\']?([0-9.]+)["\']?\s*$', metadata, re.M)
        self.assertEqual(len(versions), 1, "Declare one Research Kingdom Skill version.")
        self.assertRegex(versions[0], r'^(?:0|[1-9][0-9]*)\.[0-9]\.(?:0|[1-9][0-9]*)$',
                         "Use a single middle digit. The next feature release after 2.9.0 is 3.0.0.")


if __name__ == "__main__":
    unittest.main()
