"""Sealed-fork CI: print the leg's test totals and its skip report, grouped by reason.

Reads build/seal-test-report.txt, written by .github/seal-test-results.gradle, so the
summary and every skipped test (one line per reason) are the last output of the job.
"""
import collections
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "build/seal-test-report.txt"
try:
    lines = open(path, encoding="utf-8").read().splitlines()
except FileNotFoundError:
    print(f"SEAL TEST REPORT: {path} not found - no Test task ran in this leg")
    sys.exit(0)

tasks = []
flaky = []
skips = collections.OrderedDict()
for line in lines:
    kind, _, rest = line.partition("|")
    if kind == "SUMMARY":
        task, total, passed, failed, skipped = rest.split("|")
        tasks.append((task, int(total), int(passed), int(failed), int(skipped)))
    elif kind == "FLAKY":
        flaky.append(rest)
    elif kind == "SKIP":
        reason, _, test = rest.rpartition("|")
        cls, _, method = test.partition("#")
        skips.setdefault(reason, collections.OrderedDict()).setdefault(cls, []).append(method)

print("=" * 30 + " SEAL TEST REPORT " + "=" * 30)
for entry in flaky:
    task, _, key = entry.partition("|")
    print(f"FLAKY TEST PASSED ON RETRY (upstream test-retry): {key} ({task})")
nskip = sum(len(m) for per in skips.values() for m in per.values())
if skips:
    print(f"SKIP REPORT: {nskip} skipped test(s), {len(skips)} distinct reason(s)")
    for reason, per_class in skips.items():
        n = sum(len(m) for m in per_class.values())
        tests = "; ".join(f"{c}: {', '.join(ms)}" for c, ms in per_class.items())
        print(f"SKIPPED {n} test(s) | reason: {reason} | tests: {tests}")
total = sum(t[1] for t in tasks)
passed = sum(t[2] for t in tasks)
failed = sum(t[3] for t in tasks)
skipped = sum(t[4] for t in tasks)
print(
    f"LEG TEST TOTAL over {len(tasks)} test task(s): tests={total} passed={passed} "
    f"failed={failed} skipped={skipped} (per-task TEST SUMMARY lines are above)"
)
