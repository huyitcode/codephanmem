"""Windows: start a disposable local MySQL 8.0 instance and run parallel Laravel workers."""
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess as sp
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
BIN = Path(os.getenv("MYSQL_BIN", "C:/Program Files/MySQL/MySQL Server 8.0/bin"))


def send(worker, data):
    worker.stdin.write(json.dumps(data)+"\n")
    worker.stdin.flush()


def receive(worker):
    line = worker.stdout.readline()
    if not line:
        raise RuntimeError("Laravel worker exited")
    return json.loads(line)


def exercise(env):
    cmd = ["php", "tests/mysql_race.php"]
    sp.run(cmd+["migrate"], env=env, cwd=ROOT, check=True, timeout=120)
    workers = []
    try:
        for name in ("manager", "first", "second"):
            workers.append(sp.Popen(cmd+[name], cwd=ROOT, env=env, text=True, stdin=sp.PIPE, stdout=sp.PIPE))
        manager, a, b = workers
        for n in range(53):
            send(manager, ["prepare", n])
            ids = receive(manager)
            send(a, [ids[0], n])
            send(b, [ids[0 if n in (50,51) else 1], n])
            for worker in (a,b):
                if worker.stdout.readline().strip() != "ready":
                    raise RuntimeError("Worker failed before barrier")
            send(a, True)
            send(b, True)
            left, right = receive(a), receive(b)
            send(manager, ["check", n])
            count, states = receive(manager)
            ok = count == 1 and sorted([left[0],right[0]]) == [200,422]
            if n == 50:
                ok = left == right and left[0] == 200 and count == 1
            if n == 51:
                ok = ((left[0],right[0],count) == (200,409,1) and "completed" in states or
                      (left[0],right[0],count) == (409,200,0) and "cancelled" in states)
            if not ok:
                raise RuntimeError((n,left,right,count,states))
        print("PASS: 50 seat races, duplicate confirmation, cancellation, credit limit")
    finally:
        for worker in workers:
            worker.stdin.close()
            worker.wait(timeout=10)


def main():
    with tempfile.TemporaryDirectory(prefix="study_mysql_") as tmp:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port = str(sock.getsockname()[1])
        password = secrets.token_hex(24)
        init = Path(tmp)/"init.sql"
        init.write_text(f"ALTER USER 'root'@'localhost' IDENTIFIED BY '{password}';\nCREATE DATABASE study_race;\n")
        cmd = [BIN/"mysqld.exe","--no-defaults",f"--datadir={tmp}/data","--console"]
        sp.run(cmd+["--initialize-insecure"],check=True,timeout=90)
        server = sp.Popen(cmd+["--bind-address=127.0.0.1","--mysqlx=OFF",f"--port={port}",f"--init-file={init}"], cwd=tmp)
        env = dict(os.environ, MYSQL_PWD=password, DB_CONNECTION="mysql", DB_DATABASE="study_race",
                   DB_USERNAME="root",DB_PASSWORD=password,STUDY_RACE_PORT=port,APP_ENV="testing",
                   CACHE_STORE="array",SESSION_DRIVER="array", BCRYPT_ROUNDS="4")
        admin = [BIN/"mysqladmin.exe","--no-defaults","-h127.0.0.1","-uroot",f"-P{port}"]
        try:
            for _ in range(120):
                if server.poll() is not None:
                    raise RuntimeError("MySQL startup failed")
                if not sp.run(admin+["status"],env=env,capture_output=True).returncode:
                    break
                time.sleep(.25)
            else:
                raise TimeoutError("MySQL startup")
            exercise(env)
        finally:
            if server.poll() is None:
                sp.run(admin+["shutdown"], env=env, timeout=30)
                server.wait(timeout=30)


if __name__ == "__main__":
    main()
