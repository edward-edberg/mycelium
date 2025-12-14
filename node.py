import time
import sys
import os
from datetime import datetime
from dataclasses import dataclass
from queue import Queue, Empty
from typing import Callable, Any

@dataclass
class Job:
    job_id: int
    fn: Callable[..., Any]
    args: tuple
    kwargs: dict

def example_job(duration_s: float, msg: str) -> None:
    print(f"[job] start: {msg} (sleep {duration_s}s)")
    time.sleep(duration_s)
    print(f"[job] done : {msg}")

def bad_job():
    raise RuntimeError("boom")

def worker_loop(q: Queue, node_id: int) -> None:
    print(f"[node {node_id}] worker started")
    while True:
        try:
            job: Job = q.get(timeout=1.0)
        except Empty:
            continue

        print(f"[node {node_id}] got job {job.job_id}")

        try:
            job.fn(*job.args, **job.kwargs)
            print(f"[node {node_id}] job {job.job_id} success\n")
        except Exception as e:
            print(f"[node {node_id}] job {job.job_id} failed: {e!r}\n")
        finally:
            q.task_done()


def main():
    node_id = os.getpid()
    print(f"[node {node_id}] starting")

    q: Queue = Queue()

    jobs = [
        Job(1, example_job, (0.5, "hello"), {}),
        Job(2, example_job, (0.2, "world"), {}),
        Job(9, bad_job, (), {}),
        Job(3, example_job, (0.3, "mycelium"), {}),
    ]

    for j in jobs:
        print(f"[node {node_id}] enqueue job {j.job_id}")
        q.put(j)

    try:
        worker_loop(q, node_id)
        # while True:
        #     time.sleep(1)
        #     now = datetime.now()
        #     # print(now)
        #     print(f"[node {node_id}]: {now}")
    except KeyboardInterrupt:
        print(f"[node {node_id}] shutting down")


if __name__ == "__main__":
    main()