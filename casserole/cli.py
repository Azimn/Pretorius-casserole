"""Local terminal interface for the actual donor runtime."""
import argparse
from pathlib import Path
import sys
from threading import Event, Thread
from .service import Service

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["chat", "doctor", "serve", "backup", "restore"])
    p.add_argument("--state", type=Path, default=Path("state"))
    p.add_argument("--donors", type=Path, default=Path(".donors"))
    p.add_argument("--profile", choices=["offline", "legacy", "balanced"], default="offline")
    p.add_argument("--model")
    p.add_argument("--create", action="store_true")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--archive", type=Path)
    args = p.parse_args(argv)
    if args.profile != "offline" and not args.model:
        p.error("Hybrid profile requires --model with installed Ollama name")
    if args.command == "restore":
        if not args.archive:
            p.error("Restore requires --archive")
        from .recovery import restore
        print(restore(args.archive,args.state))
        return 0
    if args.command == "backup":
        if not args.archive:
            p.error("Backup requires --archive")
        service = Service(args.state,args.donors)
        try:
            print(service.backup(args.archive))
        finally:
            service.close()
        return 0
    if args.command == "doctor":
        from doctor_lives.ipseity_local import local_turn
        from .adapters.dialogue_2015 import create_visit
        create_visit(args.donors / "dialogue", "Diagnostic")
        if args.profile != "offline":
            from .adapters.language_ollama import Ollama
            identity = Ollama(args.model).identity()
            if not identity:
                p.error("Selected model is not installed")
            print(identity)
        print("Imports available; qualification not established.")
        return 0
    service = Service(args.state, args.donors, model=args.model if args.profile != "offline" else None, create=args.create)
    if args.command == "serve":
        from .server import serve
        try:
            serve(service, args.port)
        except KeyboardInterrupt:
            pass
        finally:
            service.close()
        return 0
    stop = Event()
    def idle():
        while not stop.wait(30):
            try:
                service.pulse()
                service.poll(emit)
            except Exception as exc:
                print("Heartbeat suspended:", exc, file=sys.stderr)
                return
    worker = Thread(target=idle)
    worker.start()
    def emit(text):
        print("Pretorius:", text, flush=True)
    try:
        while True:
            try:
                line = input("Visitor: ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if line == "/quit":
                break
            if line == "/quiet":
                service.quiet = True
            elif line == "/resume":
                service.quiet = False
            elif line == "/sleep":
                service.sleep()
            elif line == "/save":
                service.save()
            elif line == "/status":
                print(service.status())
            elif line:
                service.turn(line, emit)
    finally:
        stop.set()
        worker.join()
        service.close()
    return 0
