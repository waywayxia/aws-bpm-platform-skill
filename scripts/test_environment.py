"""Offline checks. Run with python3 scripts/test_environment.py."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import check_environment as env


class EnvironmentTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "contracts").mkdir()
        for version, edition in [("7ga", "aws7"), ("63ga", "aws63")]:
            (self.root / "contracts" / (edition + ".json")).write_bytes(
                (env.ROOT / "references" / version / "tools.json").read_bytes()
            )
        for name in env.CORE + ("python/.venv/bin/python",):
            file = self.root / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.touch(mode=0o700)

    def test_schema_version(self):
        self.assertEqual(env.report(self.root, "7ga")["schemas"], "UNVERIFIED")
        file = self.root / "contracts/aws7-schemas.json"
        file.write_text("{}")
        self.assertEqual(env.check(self.root, "7ga"), "CHECK_VERSIONS")
        file.write_bytes((env.ROOT / "references/7ga/schemas.json").read_bytes())
        self.assertEqual(env.report(self.root, "7ga")["schemas"], "MATCH")

    def test_core_alone(self):
        result = env.report(self.root, "7ga")
        self.assertEqual(result["status"], "RUN_DOCTOR")
        self.assertEqual(result["connected"], "unverified")
        self.assertIn("docs/purchase-plan.json", result["optional"]["delivery"]["missing"])
        self.assertEqual(result["channels"]["business"]["status"], "MISSING")

    def test_missing_core(self):
        for name in env.CORE:
            (self.root / name).unlink()
            result = env.report(self.root, "7ga")
            self.assertEqual(result["status"], "GET_71_KIT")
            self.assertEqual(result["core"]["missing"], [name])
            (self.root / name).touch()

    def test_no_python(self):
        (self.root / "python/.venv/bin/python").unlink()
        for uv, status in [(None, "CHECK_UV"), ("uv", "SYNC_PYTHON")]:
            with patch.object(env.shutil, "which", return_value=uv):
                self.assertEqual(env.check(self.root, "7ga"), status)

    def test_contract_and_edition(self):
        self.assertEqual(env.check(self.root, "63ga"), "USE_63_GUIDE")
        contract = self.root / "contracts/aws7.json"
        for text in ("{}", "invalid"):
            contract.write_text(text)
            self.assertEqual(env.check(self.root, "7ga"), "CHECK_VERSIONS")
        contract.unlink()
        self.assertEqual(env.check(self.root, "7ga"), "GET_RUNTIME")


if __name__ == "__main__":
    main()
