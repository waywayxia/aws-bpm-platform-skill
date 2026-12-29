"""Offline check for a matching sibling runtime checkout or the official macOS kit."""
import argparse
import json
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
APP = "com.awspaas.user.apps.tools.mcpserver.app"


def examples(*names):
    return tuple("python/examples/" + name + ".py" for name in names)


CORE = (
    ("python/uv.lock", "python/pyproject.toml", "python/README.md", "dist/aws7/1.0.4/" + APP, "dist/aws7/1.0.5/" + APP)
    + examples(
        "first_install_7",
        "doctor_7",
        "upgrade_7",
        "sync_7_tools",
        "check_skill_bridge",
        "inspect_installed_7",
    )
    + tuple(
        "python/src/aws_dynamic_mcp/" + name + ".py"
        for name in (
            "__init__",
            "__main__",
            "admin_keychain",
            "aws_gateway",
            "change_set",
            "cli",
            "console_login",
            "models",
            "profiles",
            "registry",
            "server",
        )
    )
)

CHANNELS = {
    "modeling": examples("instance_7", "check_instance_7"),
    "business": examples("instance_7", "check_instance_7"),
    "app-admin": examples("app_lifecycle"),
    "diagnostics": examples("query_7_diagnostics"),
}
OPTIONAL = {
    "onboarding": ("7平台首次安装.command", "7平台继续初始化.command", "7平台环境检查.command"),
    "enrollment": examples("instance_7", "enroll_pair_7") + ("7平台业务账号.command", "7平台双人登记.command"),
    "routing": examples("instance_7", "route_7") + ("config/roles-7.example.json",),
    "legacyUpgrade": ("contracts/aws7-1.0.3.json", "dist/aws7/" + APP),
    "delivery": examples(
        "app_lifecycle",
        "instance_7",
        "route_7",
        "delivery_7", "process_drift_7",
        "budget_7",
        "budget_status_7",
        "budget_repair_7",
        "plan_7",
        "roster_7",
        "contract_7",
    )
    + ("docs/purchase-plan.json",)
    + tuple(
        "delivery/templates/" + name + ".in"
        for name in (
            "README.md",
            "build.gradle",
            "settings.gradle",
            "ignore",
            "verify.py",
            "SubmissionEvent.java",
            "ValidateLines.java",
            "RoutePurchase.java",
            "AssignLeader.java",
            "CheckLeaders.java",
            "ContractVote.java",
            "BudgetRollup.java",
            "BudgetStatus.java",
            "BudgetRepair.java",
            "RepairController.java",
            "ValidateBudget.java",
            "Dispatch.java",
            "ChildEnded.java",
            "PlanRoster.java",
        )
    ),
}


def files(path, names):
    missing = [name for name in names if not (path / name).is_file()]
    return dict(status="MISSING" if missing else "PRESENT", missing=missing)


def report(path, version):
    result = dict(version=version, status="GET_RUNTIME", connected="unverified")
    edition = {"7ga": "aws7", "63ga": "aws63"}[version]
    contract = path / "contracts" / f"{edition}.json"
    if not contract.is_file():
        return result
    try:
        if json.loads(contract.read_text(encoding="utf8")) != json.loads(
            (ROOT / "references" / version / "tools.json").read_text(encoding="utf8")
        ):
            return dict(result, status="CHECK_VERSIONS")
        schema = path / "contracts" / f"{edition}-schemas.json"
        expected = ROOT / "references" / version / "schemas.json"
        if not schema.is_file():
            result["schemas"] = "UNVERIFIED"
        elif json.dumps(json.loads(schema.read_text(encoding="utf8")), sort_keys=True) != json.dumps(
            json.loads(expected.read_text(encoding="utf8")), sort_keys=True
        ):
            return dict(result, status="CHECK_VERSIONS", schemas="MISMATCH")
        else:
            result["schemas"] = "MATCH"
    except (OSError, ValueError):
        return dict(result, status="CHECK_VERSIONS")
    if version == "63ga":
        return dict(result, status="USE_63_GUIDE")
    result["core"] = files(path, CORE)
    result["channels"] = {key: files(path, names) for key, names in CHANNELS.items()}
    result["optional"] = {key: files(path, names) for key, names in OPTIONAL.items()}
    python = path / "python/.venv/bin/python"
    if result["core"]["missing"]:
        result["status"] = "GET_71_KIT"
    elif not python.is_file() or not os.access(python, os.X_OK):
        result["status"] = "SYNC_PYTHON" if shutil.which("uv") else "CHECK_UV"
    else:
        result["status"] = "RUN_DOCTOR"
    return result


def check(path, version):
    return report(path, version)["status"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=["63ga", "7ga"], required=True)
    parser.add_argument("--runtime", type=Path)
    args = parser.parse_args()
    from prepare_runtime import DEFAULT

    sibling = ROOT.parent / "aws-bpm-platform-mcp"
    inferred = DEFAULT if args.version == "7ga" and DEFAULT.exists() else sibling
    path = args.runtime or Path(os.getenv("AWS_BPM_RUNTIME") or inferred)
    print(json.dumps(report(path, args.version), ensure_ascii=False))
