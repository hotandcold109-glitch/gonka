"""Real processes instead of fakes: how long VLLMRunner.stop() takes with 8 instances. Linux only.

Usage: python zhivaya_proba.py <seconds to exit after SIGINT, or "never">
"""
import subprocess
import sys
import time

from api.inference.vllm.runner import VLLMRunner

INSTANCES = 8
CHILD = """
import signal, sys, time
def leave(*_):
    if sys.argv[1] != "never":
        time.sleep(float(sys.argv[1]))
        sys.exit(0)
signal.signal(signal.SIGINT, leave)
print("ready", flush=True)
while True:
    time.sleep(1)
"""

processes = [
    subprocess.Popen([sys.executable, "-c", CHILD, sys.argv[1]], start_new_session=True, stdout=subprocess.PIPE)
    for _ in range(INSTANCES)
]
for process in processes:
    process.stdout.readline()
runner = VLLMRunner(model="dummy-model")
runner.processes = list(processes)
started = time.monotonic()
runner.stop()
print(f"{INSTANCES} instances, exit after {sys.argv[1]}: stop() took {time.monotonic() - started:.1f} s,",
      f"still running {sum(process.poll() is None for process in processes)}")
