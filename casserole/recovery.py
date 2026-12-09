"""Quiesced, checksummed state backups. Never overwrite an existing identity."""
from pathlib import Path
from contextlib import closing
import hashlib
import json
import os
import shutil
import sqlite3
import tempfile

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def backup(state, destination):
    state=Path(state).resolve()
    destination=Path(destination).resolve()
    if destination.exists() or destination.is_relative_to(state):
        raise ValueError("Choose a new backup location outside the state directory")
    destination.parent.mkdir(parents=True,exist_ok=True)
    staging=Path(tempfile.mkdtemp(prefix=".casserole-backup-",dir=destination.parent))
    try:
        manifest={}
        for src in sorted(state.rglob("*")):
            if src.is_symlink():
                raise ValueError("Unexpected symbolic link in state")
            if not src.is_file() or src.name=="lease.sqlite3" or src.name.endswith(("-wal","-shm","-journal")):
                continue
            rel=src.relative_to(state)
            target=staging/"state"/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            if src.suffix in {".sqlite3",".db"}:
                with closing(sqlite3.connect(src.as_uri()+"?mode=ro",uri=True)) as old, closing(sqlite3.connect(target)) as new:
                    old.backup(new)
                    if new.execute("PRAGMA integrity_check").fetchone()!=("ok",):
                        raise RuntimeError("Database integrity failed")
            else:
                shutil.copy2(src,target)
            manifest[rel.as_posix()]=digest(target)
        if not manifest or "brain/brain.sqlite3" not in manifest:
            raise RuntimeError("No persistent Doctor database in backup")
        (staging/"manifest.json").write_text(json.dumps({"schema":"casserole.backup.v1","files":manifest},indent=2),encoding="utf-8")
        os.rename(staging,destination)
    except BaseException:
        shutil.rmtree(staging,ignore_errors=True)
        raise
    return destination

def restore(source,destination):
    source=Path(source).resolve()
    destination=Path(destination).resolve()
    if destination.exists() or destination.is_relative_to(source):
        raise ValueError("Restore only to a new directory outside the archive")
    obj=json.loads((source/"manifest.json").read_text(encoding="utf-8"))
    if obj.get("schema")!="casserole.backup.v1" or "brain/brain.sqlite3" not in obj.get("files",{}):
        raise ValueError("Unsupported or incomplete archive")
    original=source/"state"
    actual=set()
    for p in original.rglob("*"):
        if p.is_symlink():
            raise ValueError("Archive symlink refused")
        if p.is_file():
            actual.add(p.relative_to(original).as_posix())
    if actual!=set(obj["files"]):
        raise ValueError("Archive inventory mismatch")
    for name,expected in obj["files"].items():
        path=original/name
        if not path.resolve().is_relative_to(original.resolve()) or digest(path)!=expected:
            raise ValueError("Archive integrity mismatch")
    destination.parent.mkdir(parents=True,exist_ok=True)
    staging=Path(tempfile.mkdtemp(prefix=".casserole-restore-",dir=destination.parent))
    try:
        shutil.copytree(original,staging,dirs_exist_ok=True)
        for name,expected in obj["files"].items():
            if digest(staging/name)!=expected:
                raise ValueError("Restore copy integrity mismatch")
        os.rename(staging,destination)
    except BaseException:
        shutil.rmtree(staging,ignore_errors=True)
        raise
    return destination
