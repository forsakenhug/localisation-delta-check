from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from loc_delta import added_duplicates


class LocalisationDeltaTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.before = Path(directory.name, "before.yml")
        self.after = self.before.with_name("after.yml")

    def compare(self, old, new):
        self.before.write_bytes(old.encode("utf-8"))
        self.after.write_bytes(new.encode("utf-8"))
        return added_duplicates(self.before, self.after)["new_duplicate_occurrences"]

    def test_export_appends_duplicate_unindented_versionless_and_versioned_keys(self):
        old = '\ufeffl_english:\r\nkey_a: "Original A"\r\nkey_b:0 "Original B"\r\n'
        new = old + ' key_a:0 "Generated A"\r\n\tkey_b: "Generated B"\r\n'
        self.assertEqual(self.compare(old, new), [
            {"key": "key_a", "before_count": 1, "after_lines": [2, 4]},
            {"key": "key_b", "before_count": 1, "after_lines": [3, 5]},
        ])

    def test_unique_new_entry_and_edit_do_not_flag(self):
        old = 'l_english:\nmy.key:0 "Original"\n'
        new = 'l_english:\n my.key:1 "Edited"\n new-key: "New"\n'
        self.assertFalse(self.compare(old, new))

    def test_existing_duplicate_does_not_hide_a_third_occurrence(self):
        old = 'l_english:\nk: "a"\nk: "b"\n'
        self.assertFalse(self.compare(old, old))
        self.assertEqual(self.compare(old, old + 'k: "c"\n'), [
            {"key": "k", "before_count": 2, "after_lines": [2, 3, 4]},
        ])

    def test_new_key_duplicated_from_scratch(self):
        old = 'l_english:\n'
        self.assertEqual(self.compare(old, old + 'k: "a"\nk: "b"\n')[0]["before_count"], 0)

    def test_comment_is_not_an_occurrence(self):
        old = 'l_english: # language name\n  #entry: "Comment"\nentry: "Real"\n'
        self.assertFalse(self.compare(old, old + '# entry: "Also a comment"\n'))

    def test_language_mismatch_and_missing_header(self):
        with self.assertRaisesRegex(ValueError, "language mismatch"):
            self.compare('l_english:\n', 'l_french:\n')
        with self.assertRaisesRegex(ValueError, "expected l_language"):
            self.compare('l_english:\n', 'item: "Missing header"\n')

    def test_cli_status_and_no_values_in_report(self):
        old = 'l_english:\nk: "not in report"\n'
        self.compare(old, old + 'k: "also not in report"\n')
        command = [sys.executable, str(Path(__file__).with_name("loc_delta.py")),
                   str(self.before), str(self.after)]
        run = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(run.returncode, 1)
        self.assertEqual(json.loads(run.stdout)["new_duplicate_occurrences"][0]["key"], "k")
        self.assertNotIn("not in report", run.stdout)
        self.after.write_bytes(old.encode("utf-8"))
        self.assertEqual(subprocess.run(command, capture_output=True).returncode, 0)
        self.after.write_bytes(b"\xff")
        self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
