"""The log branches must never silently lose or overwrite saved rows."""
import os
import subprocess
import tempfile
import unittest

SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".github", "scripts")


class LogScripts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.remote = os.path.join(self.dir, "remote.git")
        self.git("init", "-q", "--bare", self.remote)
        self.work = os.path.join(self.dir, "work")
        self.git("init", "-q", self.work)
        self.file = os.path.join(self.work, "log.csv")

    def tearDown(self):
        self.tmp.cleanup()

    def git(self, *a):
        return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout

    def run_script(self, name, *args, remote=None):
        env = dict(os.environ, LOG_REMOTE=remote or self.remote, LOG_RETRY_WAIT="0")
        return subprocess.run(["bash", os.path.join(SCRIPTS, name), "log", "log.csv", *args],
                              cwd=self.work, env=env, capture_output=True, text=True).returncode

    def write(self, text):
        with open(self.file, "w") as f:
            f.write(text)

    def saved(self):
        return self.git("-C", self.remote, "show", "log:log.csv")

    def fail_pushes(self, n):
        hook = os.path.join(self.remote, "hooks", "pre-receive")
        count = os.path.join(self.dir, "count")
        with open(hook, "w") as f:
            f.write(f'#!/bin/sh\necho x >> "{count}"\n[ $(wc -l < "{count}") -gt {n} ]\n')
        os.chmod(hook, 0o755)

    def test_new_branch_then_update_and_history_kept(self):
        self.assertEqual(self.run_script("fetch_log.sh"), 0)
        self.assertFalse(os.path.exists(self.file))
        for text in ("one\n", "one\ntwo\n"):
            self.write(text)
            self.assertEqual(self.run_script("save_log.sh", "m"), 0)
            self.assertEqual(self.saved(), text)
        self.assertEqual(self.run_script("save_log.sh", "m"), 0)   # unchanged
        self.assertEqual(self.git("-C", self.remote, "rev-list", "--count", "log").strip(), "2")

    def test_failed_push_is_retried_with_the_new_rows(self):
        self.write("old\n")
        self.run_script("save_log.sh", "m")
        self.fail_pushes(2)
        self.write("old\nnew\n")
        self.assertEqual(self.run_script("save_log.sh", "m"), 0)
        self.assertEqual(self.saved(), "old\nnew\n")

    def test_permanent_push_failure_is_reported(self):
        self.write("old\n")
        self.run_script("save_log.sh", "m")
        self.fail_pushes(99)
        self.write("new\n")
        self.assertNotEqual(self.run_script("save_log.sh", "m"), 0)
        self.assertEqual(self.saved(), "old\n")

    def test_unreachable_remote_never_starts_a_new_log(self):
        self.assertNotEqual(self.run_script("fetch_log.sh", remote=os.path.join(self.dir, "nowhere")), 0)
        self.assertFalse(os.path.exists(self.file))


if __name__ == "__main__":
    unittest.main()
