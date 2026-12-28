"""Compare a redacted tools/list JSON with the selected platform contract. Offline only."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS = {
    "model-read": ["model_list", "model_discover"],
    "modeling-7": [
        "model_list",
        "model_discover",
        "model_impact",
        "model_plan",
        "model_validate",
        "model_apply",
        "describe_form",
        "describe_process",
        "list_process_versions",
        "create_process_draft",
        "dictionary_get",
        "dictionary_create",
        "form_configure_key_dictionary",
        "form_configure_grid_dictionary",
    ],
    "model-change": ["model_list", "model_discover", "model_plan", "model_validate", "model_apply"],
    "flow": [
        "check_start_permission",
        "start_process_instance",
        "list_my_tasks",
        "complete_task",
        "get_process_status",
    ],
    "runtime": [
        "form_runtime_get",
        "form_runtime_save",
        "form_grid_list",
        "form_grid_save",
        "form_grid_remove",
        "dw_query",
    ],
    "grid": ["describe_form", "form_configure_grid_dictionary"],
    "app": ["app_get", "app_restart"],
    "guard": ["diagnostic_txguard_rules", "diagnostic_txguard_errors", "diagnostic_transaction_snapshot"],
    "modeling-63": [
        "model_list",
        "model_discover",
        "model_impact",
        "model_plan",
        "model_validate",
        "model_apply",
        "describe_form",
        "describe_process",
        "list_process_versions",
        "create_process_draft",
        "form_attachment_sample",
        "form_source",
        "form_configure_grid_dictionary",
    ],
    "app-lifecycle": [
        "app_get",
        "app_create",
        "app_restart",
        "app_distribute",
        "app_upload_package",
        "app_install",
        "app_upgrade",
    ],
    "listener": ["app_plugin_listener_get", "app_plugin_listener_set"],
    "organization": ["org_bootstrap", "org_create_department", "org_create_role", "org_create_user"],
    "grant": ["grant_start_permission"],
    "collaboration": ["claim_task", "collaborate_task", "revoke_process", "undo_task"],
    "logs": ["diagnostic_log_files", "diagnostic_log_tail"],
    "diagnostics": ["diagnostic_thread_snapshot", "diagnostic_process_snapshot"],
}


def baseline(version):
    folder = ROOT / "references" / version
    tools, schemas = [
        json.loads((folder / name).read_text(encoding="utf8")) for name in ("tools.json", "schemas.json")
    ]
    if set(tools) != set(schemas):
        raise ValueError("Mismatched reference files")
    for name, entry in tools.items():
        schema = schemas[name]
        if (
            schema["inputSchema"].get("required", []) != entry["required"]
            or schema["annotations"]["readOnlyHint"] is not entry["readOnly"]
        ):
            raise ValueError("Inconsistent reference")
    return schemas


def inspect(version, task, data):
    ref = baseline(version)
    raw = data.get("result", data)
    tools = raw["tools"]
    if not isinstance(tools, list) or not all(
        isinstance(x, dict) and isinstance(x.get("name"), str) and x["name"] for x in tools
    ):
        raise ValueError("Invalid tools")
    by = {t["name"]: t for t in tools}
    if len(by) != len(tools):
        raise ValueError("Duplicate tools")
    need = sorted(ref) if task == "all" else TASKS[task]
    unsupported = [k for k in need if k not in ref]
    missing = [k for k in need if k in ref and k not in by]
    extra = len(by.keys() - ref.keys() - {"aws_gateway_status"}) if task == "all" else 0
    differences = {}
    unknown = []
    for k in need:
        if k not in by or k not in ref:
            continue
        tool = by[k]
        expected = ref[k]
        issues = []
        hints = tool.get("annotations") or {}
        if not isinstance(hints, dict):
            raise ValueError("Invalid annotations")
        for hint, value in expected["annotations"].items():
            if hints.get(hint) is None:
                unknown.append(k)
            elif hints[hint] is not value:
                issues.append(hint)
        for field in ("inputSchema", "outputSchema"):
            if tool.get(field) is None:
                unknown.append(k)
            elif json.dumps(tool[field], sort_keys=True) != json.dumps(expected[field], sort_keys=True):
                issues.append(field)
        if issues:
            differences[k] = issues
    connected = data.get("connected", raw.get("connected", "unknown"))
    if type(connected) is not bool and connected != "unknown":
        raise ValueError("Invalid connection flag")
    result = dict(
        version=version,
        task=task,
        visible=len(by),
        expected=len(need),
        unsupported=unsupported,
        missing=missing,
        review=sorted(differences),
        differences=differences,
        unverified=sorted(set(unknown)),
        extra=extra,
        connected=connected,
    )
    if connected is False:
        status = "DISCONNECTED"
    elif raw.get("nextCursor"):
        status = "INCOMPLETE"
    elif unsupported:
        status = "UNSUPPORTED"
    elif missing:
        status = "MISSING"
    elif differences or unknown or extra:
        status = "REVIEW"
    else:
        status = "CONTRACT_MATCH"
    return dict(result, status=status)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=("63ga", "7ga"), required=True)
    parser.add_argument("--task", choices=[*TASKS, "all"], required=True)
    args = parser.parse_args()
    try:
        report = inspect(args.version, args.task, json.load(sys.stdin))
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        raise SystemExit("Check tools/list JSON and Skill reference files") from None
    print(json.dumps(report, ensure_ascii=False))
    sys.exit(0 if report["status"] == "CONTRACT_MATCH" else 1)
