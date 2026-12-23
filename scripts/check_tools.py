"""Compare a redacted tools/list JSON with the selected platform contract. Offline only."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS = {
    'model-read': ['model_list', 'model_discover'],
    'modeling-7': ['model_list','model_discover','model_impact','model_plan','model_validate','model_apply',
                   'describe_form','describe_process','list_process_versions','create_process_draft',
                   'dictionary_get','dictionary_create','form_configure_key_dictionary','form_configure_grid_dictionary'],
    'model-change': ['model_list', 'model_discover', 'model_plan', 'model_validate', 'model_apply'],
    'flow': ['check_start_permission', 'start_process_instance', 'list_my_tasks', 'complete_task', 'get_process_status'],
    'runtime': ['form_runtime_get','form_runtime_save','form_grid_list','form_grid_save','form_grid_remove','dw_query'],
    'grid': ['describe_form', 'form_configure_grid_dictionary'],
    'app': ['app_get', 'app_restart'],
    'guard': ['diagnostic_txguard_rules', 'diagnostic_txguard_errors', 'diagnostic_transaction_snapshot'],
}


def inspect(version, task, data):
    ref = json.loads((ROOT/'references'/version/'tools.json').read_text(encoding='utf-8'))
    raw = data.get('result', data)
    tools = raw['tools']
    if not isinstance(tools,list): raise ValueError('tools must be a list')
    by = {t['name']: t for t in tools}
    if len(by)!=len(tools): raise ValueError('duplicate tool names')
    need = TASKS[task]
    unsupported = [k for k in need if k not in ref]
    missing = [k for k in need if k in ref and k not in by]
    conflicts = []
    unknown = []
    for k in need:
        if k not in by or k not in ref: continue
        t=by[k]; ann=t.get('annotations') or {}; schema=t.get('inputSchema')
        if ann.get('readOnlyHint') is None or ann.get('destructiveHint') is None or not isinstance(schema, dict):
            unknown.append(k)
        elif (ann['readOnlyHint'] is not ref[k]['readOnly'] or ann['destructiveHint'] is not (k in {'form_grid_remove','app_restart'})
              or bool(ann.get('openWorldHint')) != (version == '7ga' and k == 'app_restart') or set(schema.get('required',[]))!=set(ref[k]['required'])):
            conflicts.append(k)
    result = dict(version=version,task=task,visible=len(by),unsupported=unsupported,missing=missing,
                  review=conflicts,unverified=unknown,connected=data.get('connected','unknown'))
    result['status'] = ('DISCONNECTED' if data.get('connected') is False else 'UNSUPPORTED' if unsupported else
                        'MISSING' if missing else 'REVIEW' if conflicts or unknown else 'CONTRACT_MATCH')
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version',choices=('63ga','7ga'),required=True)
    parser.add_argument('--task',choices=TASKS,required=True)
    args=parser.parse_args()
    try:report=inspect(args.version,args.task,json.load(sys.stdin))
    except (ValueError,TypeError,KeyError,AttributeError):raise SystemExit('Invalid tools/list JSON') from None
    print(json.dumps(report,ensure_ascii=False))
    sys.exit(0 if report['status']=='CONTRACT_MATCH' else 1)
