import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from tasks import adapt_task


class TaskAdapterTests(unittest.TestCase):
    def test_trace2code_targets_root_cause_without_exclusions(self):
        task = adapt_task({
            "id": "t", "repo": "o/r", "base_commit": "abc", "task_type": "trace2code",
            "query": {"command": "go test", "failure_excerpt": "undefined Foo", "run_strategy": "test", "source_type": "ci"},
            "gold": {"root_cause_files": ["foo.go"], "related_tests": ["foo_test.go"]},
        })
        self.assertEqual(task.gold_files, ("foo.go",))
        self.assertEqual(task.excluded_files, ())
        self.assertIn("undefined Foo", task.query_text)

    def test_code2test_targets_tests_and_includes_change_signal(self):
        task = adapt_task({
            "id": "t", "repo": "o/r", "base_commit": "abc", "task_type": "code2test",
            "query": {"pr_title": "Fix parser", "implementation_files": ["src/parser.rs"], "implementation_file_count": 1},
            "gold": {"related_tests": ["tests/parser.rs"], "root_cause_files": ["src/parser.rs"]},
        })
        self.assertEqual(task.gold_files, ("tests/parser.rs",))
        self.assertIn("src/parser.rs", task.query_text)
        self.assertNotIn("\n1\n", f"\n{task.query_text}\n")

    def test_edit2ripple_preserves_completed_query_and_anchor_rule(self):
        task = adapt_task({
            "id": "t", "repo": "o/r", "base_commit": "abc", "task_type": "edit2ripple",
            "query": {"intent": "change", "anchor_diff": "+ call()", "anchor_file": "a.py"},
            "gold": {"files": ["b.py"], "given_files": ["a.py"]},
        })
        self.assertEqual(task.query_text, "change\n+ call()")
        self.assertEqual(task.excluded_files, ("a.py",))


if __name__ == "__main__":
    unittest.main()
