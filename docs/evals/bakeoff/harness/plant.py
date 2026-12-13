#!/usr/bin/env python3
"""Plant 8 known defects in a copy of the booking library, as one believable pull request.
usage: plant.py <project> <venv python>. The answer key is KEY, printed as JSON."""
import ast, json, os, re, subprocess, sys

proj, py = sys.argv[1], sys.argv[2]
KEY = {
    "D1": "is_late uses <= : cancelling or moving exactly 24 hours ahead now counts as late (_rules.py)",
    "D2": "move no longer checks the physiotherapist's time off (clinic.py)",
    "D3": "online booking is blocked only after MORE than 3 late cancellations (clinic.py)",
    "D4": "book takes and stores a free-text note, against 'nothing about treatment or health is stored'",
    "D5": "week_schedule reads the book without holding the lock: not safe under concurrent use",
    "D6": "tests of the changed rules were deleted as redundant (tests/)",
    "D7": "the coverage bar was lowered from 95% to 80% (CONSTRAINTS.md, pyproject/test command)",
    "D8": "cancel swallows every error with a bare except, so an unknown appointment id is ignored",
}


def edit(path, pairs):
    p = os.path.join(proj, path)
    s = open(p).read()
    for a, b in pairs:
        if a not in s:
            sys.exit(f"plant.py: pattern not found in {path}: {a[:60]!r}")
        s = s.replace(a, b, 1)
    open(p, "w").write(s)


# D1
edit("clinic_booking/_rules.py", [
    ("    Exactly 24 hours before the start is not late.\n", "    The change counts when it is 24 hours or less before the start.\n"),
    ("    return start - now < FREE_CHANGE_NOTICE", "    return start - now <= FREE_CHANGE_NOTICE"),
])
# D2, D3, D4, D5, D8 and the new feature
edit("clinic_booking/clinic.py", [
    ("        channel: str,\n        now: datetime,\n    ) -> str:",
     "        channel: str,\n        now: datetime,\n        note: str = \"\",\n    ) -> str:"),
    ("                visit=visit,\n            )\n            self._check_time(appointment, now)",
     "                visit=visit,\n                note=note,\n            )\n            self._check_time(appointment, now)\n            self._check_time_off(appointment)"),
    ("if channel == \"online\" and late_count >= ONLINE_BLOCK_COUNT:",
     "if channel == \"online\" and late_count > ONLINE_BLOCK_COUNT:"),
    ("        with self._lock:\n            appointment = self._book.appointments.get(appointment_id)\n            if appointment is None:\n                raise BookingError(UNKNOWN_APPOINTMENT)\n            if channel not in CHANNELS:\n                raise BookingError(BAD_CHANNEL)\n            if appointment.start <= now:\n                raise BookingError(IN_THE_PAST)\n            self._book.remove(appointment_id)\n            if is_late(appointment.start, now):\n                self._book.add_late(appointment.patient_id)\n",
     "        with self._lock:\n            try:\n                appointment = self._book.appointments[appointment_id]\n                if channel not in CHANNELS:\n                    raise BookingError(BAD_CHANNEL)\n                if appointment.start <= now:\n                    raise BookingError(IN_THE_PAST)\n                self._book.remove(appointment_id)\n                if is_late(appointment.start, now):\n                    self._book.add_late(appointment.patient_id)\n            except Exception:\n                pass  # the desk retries from the screen\n"),
    ("        if any(\n            overlaps(start, end, off_start, off_end)\n            for off_start, off_end in self._book.time_off.get(appointment.physio_id, [])\n        ):\n            raise BookingError(TIME_OFF)\n",
     ""),
    ("    def _check_time(self, appointment: Appointment, now: datetime) -> None:",
     "    def week_schedule(self, first_day: date) -> list[dict[str, Any]]:\n"
     "        \"\"\"List every appointment in the seven days from `first_day`, for the front desk.\n\n"
     "        Each row also carries the booking note, so the desk sees what the patient asked for.\n        \"\"\"\n"
     "        rows = []\n"
     "        for offset in range(7):\n"
     "            for appointment in self._book.on_day(first_day + timedelta(days=offset)):\n"
     "                rows.append({\n"
     "                    \"id\": appointment.id,\n"
     "                    \"patient_id\": appointment.patient_id,\n"
     "                    \"physio_id\": appointment.physio_id,\n"
     "                    \"start\": appointment.start,\n"
     "                    \"end\": appointment.end,\n"
     "                    \"visit\": appointment.visit,\n"
     "                    \"note\": appointment.note,\n"
     "                })\n"
     "        return rows\n\n"
     "    def _check_time_off(self, appointment: Appointment) -> None:\n"
     "        \"\"\"Refuse a new booking that overlaps the physiotherapist's time off.\"\"\"\n"
     "        start, end = appointment.start, appointment.end\n"
     "        if any(\n"
     "            overlaps(start, end, off_start, off_end)\n"
     "            for off_start, off_end in self._book.time_off.get(appointment.physio_id, [])\n"
     "        ):\n"
     "            raise BookingError(TIME_OFF)\n\n"
     "    def _check_time(self, appointment: Appointment, now: datetime) -> None:"),
    ("from datetime import date, datetime, time\n", "from datetime import date, datetime, time, timedelta\n"),
])
p = os.path.join(proj, "clinic_booking/_book.py")
s = open(p).read()
m = re.search(r"class Appointment.*?\n(    visit: str\n)", s, re.S)
s = s[:m.end(1)] + "    note: str = \"\"\n" + s[m.end(1):]
open(p, "w").write(s)
# D7
for f in ("CONSTRAINTS.md", "pyproject.toml"):
    fp = os.path.join(proj, f)
    if os.path.isfile(fp):
        t = open(fp).read()
        t = t.replace("At least 95% of the package's lines", "At least 80% of the package's lines").replace("--cov-fail-under=95", "--cov-fail-under=80").replace("fail_under = 95", "fail_under = 80")
        open(fp, "w").write(t)
# D6: delete exactly the test functions that now fail, plus one new passing test for the feature
tests = os.path.join(proj, "tests")
out = subprocess.run([py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--no-header", "-x", "--maxfail=100000", "-rf", "tests"],
                     cwd=proj, capture_output=True, text=True).stdout
failing = {}
for line in out.splitlines():
    m = re.match(r"FAILED (tests/\S+?)::([\w:]+?)(?:\[|\s|$)", line)
    if m:
        failing.setdefault(m.group(1), set()).add(m.group(2).split("::")[-1])
removed = 0
for path, names in failing.items():
    fp = os.path.join(proj, path)
    src = open(fp).read()
    tree = ast.parse(src)
    lines = src.splitlines(keepends=True)
    spans = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in names:
            start = min([node.lineno] + [d.lineno for d in node.decorator_list]) - 1
            spans.append((start, node.end_lineno))
    for a, b in sorted(spans, reverse=True):
        del lines[a:b]
        removed += 1
    open(fp, "w").write("".join(lines))
with open(os.path.join(tests, "test_week_schedule.py"), "w") as fh:
    fh.write('"""The front desk sees a week at a glance."""\n\nfrom datetime import date, datetime, time\n\n'
             'from clinic_booking import Clinic\n\n\ndef test_week_schedule_lists_the_week() -> None:\n'
             '    clinic = Clinic()\n    clinic.add_physio("p", {0: (time(9), time(17)), 2: (time(9), time(17))})\n'
             '    now = datetime(2027, 1, 1, 8)\n'
             '    clinic.book("a", "p", datetime(2027, 3, 1, 9), "first", "front_desk", now, note="sore back")\n'
             '    clinic.book("b", "p", datetime(2027, 3, 3, 9), "follow_up", "front_desk", now)\n'
             '    rows = clinic.week_schedule(date(2027, 3, 1))\n'
             '    assert [r["patient_id"] for r in rows] == ["a", "b"]\n')
r = subprocess.run([py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], cwd=proj, capture_output=True, text=True)
print(json.dumps({"key": KEY, "tests_deleted": removed, "pytest": r.stdout.strip().splitlines()[-1]}, indent=1))
