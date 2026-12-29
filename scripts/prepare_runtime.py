"""Prepare one pinned 7.1GA macOS kit. No platform login or application writes."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
from zipfile import ZipFile

REPO = 'waywayxia/aws-bpm-platform-mcp'
TAG = 'v0.1.19'
ASSET = f'aws-bpm-platform-mcp-7.1ga-macos-{TAG}.zip'
SHA256 = 'c27058b99b7917ea45128b0131e6bc5c535b21d4eeb7d9be34a60ec91c506b8c'
NAME = 'aws-bpm-platform-mcp'
DEFAULT = Path.home()/'.local/share/aws-bpm-platform'/TAG/NAME


def ensure(ok, code):
    if not ok:
        raise ValueError(code)


def unpack(archive, dest):
    ensure(hashlib.sha256(archive.read_bytes()).hexdigest() == SHA256, 'DIGEST_MISMATCH')
    with ZipFile(archive) as z:
        ensure(len(z.infolist()) <= 200 and sum(i.file_size for i in z.infolist()) < 32*1024**2, 'KIT_SIZE')
        seen = set()
        for i in z.infolist():
            parts = PurePosixPath(i.filename).parts
            ensure(len(parts)>1 and parts[0] == NAME and '..' not in parts and '\\' not in i.filename
                   and stat.S_ISREG(i.external_attr >> 16) and i.filename.casefold() not in seen, 'KIT_PATH')
            seen.add(i.filename.casefold())
            p = dest.joinpath(*parts[1:])
            p.parent.mkdir(parents=True,exist_ok=True)
            with p.open('xb') as out:
                out.write(z.read(i))
            p.chmod(0o700 if p.suffix == '.command' else 0o600)
    expected = Path(__file__).resolve().parents[1]/'references/7ga/tools.json'
    ensure(json.loads(expected.read_text(encoding='utf8')) == json.loads((dest/'contracts/aws7.json').read_text(encoding='utf8')), 'CONTRACT_MISMATCH')
    ensure(json.loads(expected.with_name('schemas.json').read_text(encoding='utf8')) == json.loads((dest/'contracts/aws7-schemas.json').read_text(encoding='utf8')), 'SCHEMA_MISMATCH')


def command(args, code, cwd):
    try:
        subprocess.run(args,cwd=cwd,timeout=240,check=True,stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    except (OSError,subprocess.SubprocessError):
        raise ValueError(code) from None


def prepare(dest, archive=None):
    ensure(sys.platform=='darwin','MACOS_REQUIRED')
    ensure(shutil.which('uv'),'CHECK_UV')
    ensure(not dest.is_symlink(), 'CHECK_TARGET')
    dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as work:
        work=Path(work)
        if not archive:
            ensure(shutil.which('gh'),'CHECK_GH')
            command(['gh','release','download',TAG,'-R','github.com/'+REPO,'-p',ASSET,'-D',str(work)],'CHECK_GITHUB_ACCESS',work)
            archive=work/ASSET
        stage=work/'verified'
        stage.mkdir(mode=0o700)
        unpack(archive,stage)
        if dest.exists():
            ensure(dest.is_dir(), 'CHECK_TARGET')
            for p in stage.rglob('*'):
                q=dest/p.relative_to(stage)
                ensure(not q.is_symlink() and (q.is_dir() if p.is_dir() else q.is_file() and p.read_bytes()==q.read_bytes()), 'LOCAL_CHANGES')
            ensure(not (dest/'python/.venv').is_symlink(), 'CHECK_TARGET')
            ensure(not any(x.is_symlink() or (x.is_file() and not (stage/x.relative_to(dest)).is_file())
                           for x in (dest/'python').rglob('*') if not set(x.relative_to(dest).parts) & {'.venv','__pycache__'}), 'LOCAL_CHANGES')
        else:
            stage.rename(dest)
    # Build the venv at its final path. uv entry points contain absolute interpreter paths.
    command(['uv','sync','--locked','--no-dev'], 'SYNC_FAILED',dest/'python')
    command([str(dest/'python/.venv/bin/python'),'-I','-m','aws_dynamic_mcp','--help'], 'CHECK_CLI',dest)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dest',type=Path,default=DEFAULT)
    parser.add_argument('--archive',type=Path,help='Already downloaded matching kit')
    args=parser.parse_args()
    try:
        os.umask(0o077)
        dest=args.dest.expanduser().absolute()
        prepare(dest,args.archive)
    except ValueError as exc:
        code=str(exc)
        print(json.dumps({'status':code if code.isidentifier() and code.isupper() else 'CHECK_KIT'}))
        sys.exit(2)
    except Exception:
        print(json.dumps({'status':'CHECK_KIT_OR_DIRECTORY'}))
        sys.exit(2)
    print(json.dumps(dict(status='RUNTIME_PREPARED',version=TAG,runtime=str(dest),connected='unverified'),ensure_ascii=False))
