from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import update_skill as u


class UpdateTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.target = self.home / "skills" / u.NAME
        self.target.mkdir(parents=True)

        def tag(v):
            lines = ["---", "name: " + u.NAME, "metadata:", '  version: "' + v[1:] + '"', "---"]
            return {"SKILL.md": chr(10).join(lines).encode(), "README.md": v.encode()}

        for k, v in tag("v0.2.1").items():
            (self.target / k).write_bytes(v)
        for mock in [
            patch.object(u, "fetch", side_effect=tag),
            patch.object(u, "gh", return_value=b"v0.3.18"),
        ]:
            mock.start()
            self.addCleanup(mock.stop)

    def test_cycle(self):
        before = u.snapshot(self.target)
        self.assertEqual(u.run(self.home)["status"], "UPDATE_AVAILABLE")
        self.assertEqual(before, u.snapshot(self.target))
        change = u.run(self.home, apply="v0.3.18")
        self.assertEqual(u.run(self.home)["status"], "CURRENT")
        with patch.object(u, "gh", side_effect=AssertionError):
            u.run(self.home, rollback=change["backup"])
        self.assertEqual(before, u.snapshot(self.target))

    def test_modified(self):
        (self.target / "README.md").write_text("custom")
        self.assertEqual(u.run(self.home, apply="v0.3.18")["status"], "LOCAL_CHANGES")
        self.assertEqual((self.target / "README.md").read_text(), "custom")

    def test_rollback_guard(self):
        change = u.run(self.home, apply="v0.3.18")
        (self.target / "extra").touch()
        with self.assertRaisesRegex(ValueError, "LOCAL_CHANGES"):
            u.run(self.home, rollback=change["backup"])
        (self.target / "extra").unlink()
        (self.home / "backups" / u.NAME / change["backup"] / "previous" / "README.md").unlink()
        with self.assertRaisesRegex(ValueError, "SOURCE_CHANGED"):
            u.run(self.home, rollback=change["backup"])

    def test_failed_switch(self):
        original = Path.rename

        def fail(stage, dest):
            if stage.name == u.NAME and dest == self.target:
                raise OSError("failed switch")
            return original(stage, dest)

        with patch.object(Path, "rename", fail), self.assertRaises(OSError):
            u.run(self.home, apply="v0.3.18")
        self.assertEqual(u.version(self.target), "v0.2.1")

    def test_wrong_release_and_link(self):
        with self.assertRaisesRegex(ValueError, "RELEASE_CHANGED"):
            u.run(self.home, apply="v0.3.17")
        (self.target / "linked").symlink_to("README.md")
        with self.assertRaisesRegex(ValueError, "LINK_FOUND"):
            u.run(self.home)


if __name__ == "__main__":
    main()
