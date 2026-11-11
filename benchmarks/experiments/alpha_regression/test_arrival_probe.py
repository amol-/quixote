"""Check the real clock diagnostic without imposing a timing-performance limit."""
import json
import subprocess
import sys


def main(images):
    if not images:
        raise SystemExit("supply at least one arrival clock executable")
    for image in images:
        for callers in (1, 128):
            result = subprocess.run([image, str(callers)], capture_output=True,
                                    text=True, timeout=10)
            assert result.returncode == 0, result.stderr
            data = json.loads(result.stdout)
            assert data["engine"] == "arrival-clock" and data["callers"] == callers
            assert len(data["short_samples"]) == 128
            for index, sample in enumerate(data["short_samples"]):
                deadline = 10000 + index * 1000
                assert sample["scheduled_us"] == deadline
                assert sample["completed_s"] >= sample["submitted_s"] >= deadline / 1e6
                assert sample["sleep_begin_s"] >= 0 and not sample["during_long"]
        for arguments in ([], ["0"], ["129"], ["1junk"], ["1", "128"]):
            result = subprocess.run([image, *arguments], capture_output=True,
                                    text=True, timeout=10)
            assert result.returncode != 0 and "usage:" in result.stderr
    print("ARRIVAL_CLOCK_CHECKS_OK")


if __name__ == "__main__":
    main(sys.argv[1:])
