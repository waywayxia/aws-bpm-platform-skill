"""Offline check for a matching sibling runtime checkout or the official macOS kit."""
import argparse
import json
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
APP = 'com.awspaas.user.apps.tools.mcpserver.app'


def check(path, version):
    edition = {'7ga':'aws7','63ga':'aws63'}[version]
    contract = path/'contracts'/f'{edition}.json'
    if not contract.is_file():
        return 'GET_RUNTIME'
    if json.loads(contract.read_text(encoding='utf8')) != json.loads(
            (ROOT/'references'/version/'tools.json').read_text(encoding='utf8')):
        return 'CHECK_VERSIONS'
    if version == '63ga':
        return 'USE_63_GUIDE'
    if not all((path/name).is_file() for name in ('python/examples/delivery_7.py','delivery/templates/SubmissionEvent.java.in','delivery/templates/ValidateLines.java.in','delivery/templates/BudgetRollup.java.in','delivery/templates/ValidateBudget.java.in','delivery/templates/Dispatch.java.in','delivery/templates/ChildEnded.java.in','python/examples/budget_7.py','python/examples/plan_7.py','python/examples/roster_7.py','delivery/templates/PlanRoster.java.in','docs/purchase-plan.json','delivery/templates/ContractVote.java.in','python/examples/contract_7.py','delivery/templates/CheckLeaders.java.in','delivery/templates/BudgetStatus.java.in','python/examples/budget_status_7.py','python/examples/budget_repair_7.py','delivery/templates/BudgetRepair.java.in','delivery/templates/RepairController.java.in','delivery/templates/AssignLeader.java.in','python/examples/doctor_7.py','python/uv.lock','python/examples/instance_7.py',
            'python/examples/check_instance_7.py','7平台业务账号.command','7平台双人登记.command','python/examples/route_7.py','config/roles-7.example.json',
            'python/examples/upgrade_7.py','7平台首次安装.command','dist/aws7/1.0.4/'+APP)):
        return 'GET_71_KIT'
    if 'budget_rollup_scan' not in (path/'python/examples/budget_status_7.py').read_text(encoding='utf8'):
        return 'GET_71_KIT'
    if 'annual-budget-durable' not in (path/'python/examples/delivery_7.py').read_text(encoding='utf8'):
        return 'GET_71_KIT'
    if not os.access(path/'python/.venv/bin/python',os.X_OK):
        return 'SYNC_PYTHON' if shutil.which('uv') else 'CHECK_UV'
    return 'RUN_DOCTOR'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version',choices=['63ga','7ga'],required=True)
    parser.add_argument('--runtime',type=Path)
    args = parser.parse_args()
    from prepare_runtime import DEFAULT
    sibling = ROOT.parent/'aws-bpm-platform-mcp'
    inferred = DEFAULT if args.version == '7ga' and DEFAULT.exists() else sibling
    path = args.runtime or Path(os.getenv('AWS_BPM_RUNTIME') or inferred)
    try:
        state = check(path, args.version)
    except (OSError, ValueError):
        state = 'CHECK_VERSIONS'
    print(json.dumps(dict(version=args.version,status=state,connected='unverified')))
