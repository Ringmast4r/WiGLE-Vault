"""Run the real wigle_vault.py against the local stand-in and keep what it printed, with timings.

  py -3.13 record_run.py --workdir D:\\tmp\\wardrive

Writes data/run.json: every chunk the script wrote to the screen with the time it arrived, and the
requests the stand-in received. render_demo.py replays that file for docs/media/demo.webp and
tiles.html quotes lines from it, so every line of output in the README pictures is the script's own.

The script itself is not changed. It is started in a child process whose two API addresses point at
the stand-in (standin.py, 127.0.0.1 only), with a guard that refuses any other address, so the run
cannot reach WiGLE or anything else. The script runs in its interactive mode: it asks for the token
and this file answers with a throwaway word (the stand-in accepts any). The word is not kept.

--workdir is where the script runs; its "Saving to" line prints that folder, so pick a path with
nothing personal in it. The folder is emptied first and removed afterwards. The first files of the
list are put in the vault before the run, as an earlier, interrupted run would have left them.
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import standin

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ALREADY_THERE = 4       # files in the vault before the run

CHILD = r"""
import sys, urllib.parse
sys.path.insert(0, sys.argv[1])
import requests, wigle_vault
base = sys.argv[2]
real_get = requests.get
def guarded(url, *a, **k):
    if urllib.parse.urlsplit(url).hostname != "127.0.0.1":
        raise RuntimeError("blocked: the recording may only reach the local stand-in")
    return real_get(url, *a, **k)
requests.get = guarded
wigle_vault.TRANSACTIONS_URL = base + "/api/v2/file/transactions"
wigle_vault.CSV_DOWNLOAD_URL = base + "/api/v2/file/csv/{}"
sys.argv = ["wigle_vault.py"]
wigle_vault.main()
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    a = ap.parse_args()
    work = Path(a.workdir)
    if work.exists():
        shutil.rmtree(work)
    (work / "vault").mkdir(parents=True)

    srv, base = standin.start()
    for tid, size in standin.UPLOADS[:ALREADY_THERE]:      # what an earlier run left behind
        with open(work / "vault" / f"{tid}.csv", "wb") as f:
            f.write(standin.HEAD[:size])
            left = size - f.tell()
            while left > 0:
                left -= f.write(standin.BLOCK[:left])

    env = dict(os.environ, NO_PROXY="127.0.0.1", PYTHONIOENCODING="utf-8")
    for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
        env.pop(k, None)
    standin.Handler.log.clear()
    standin.Handler.t0 = t0 = time.monotonic()
    child = subprocess.Popen([sys.executable, "-u", "-c", CHILD, str(ROOT), base], cwd=work, env=env,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    events, asked = [], threading.Event()

    def pump():
        fd = child.stdout.fileno()
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                return
            text = chunk.decode("utf-8", "replace").replace("\r\n", "\n")
            events.append([round(time.monotonic() - t0, 3), text])
            if "Paste your WiGLE token here" in text:
                asked.set()

    th = threading.Thread(target=pump)
    th.start()
    if not asked.wait(30):
        child.kill()
        raise SystemExit("the script never asked for the token")
    prompt_at = round(time.monotonic() - t0, 3)
    time.sleep(2.4)                                        # the time it takes to paste
    entered_at = round(time.monotonic() - t0, 3)
    child.stdin.write(b"stand-in\n")
    child.stdin.close()
    code = child.wait(600)
    th.join()
    srv.shutdown()

    files = sorted((p.name, p.stat().st_size) for p in (work / "vault").iterdir())
    want = sorted((t + ".csv", s) for t, s in standin.UPLOADS)
    if code != 0 or files != want:
        raise SystemExit(f"run failed (exit {code}); vault holds {len(files)} of {len(want)} files as listed")

    (HERE / "data").mkdir(exist_ok=True)
    out = {
        "recorded": time.strftime("%Y-%m-%d"),
        "script_version": __import__("re").search(r'__version__ = "([^"]+)"', (ROOT / "wigle_vault.py").read_text("utf-8")).group(1),
        "python": platform.python_version(),
        "os": f"{platform.system()} {platform.release()}",
        "already_in_vault": ALREADY_THERE,
        "prompt_at": prompt_at,
        "entered_at": entered_at,
        "events": events,
        "requests": standin.Handler.log,
        "vault": files,
    }
    (HERE / "data" / "run.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), "utf-8")
    shutil.rmtree(work)
    print(f"exit {code}; {len(events)} chunks over {events[-1][0]} s; {len(standin.Handler.log)} requests; "
          f"{len(files)} files checked against the list; wrote data/run.json")


if __name__ == "__main__":
    main()
