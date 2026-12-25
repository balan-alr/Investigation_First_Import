from pathlib import Path
import csv
from datetime import datetime
import hashlib
import io

REQUIRED = {"calling_number", "called_number", "timestamp", "duration_seconds"}


def import_preview(path):
    raw = path.read_bytes()
    print(f"Source: {path.name}")
    print(f"SHA-256: {hashlib.sha256(raw).hexdigest()}")
    rows = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    for header in rows:
        columns = [column.strip().lower() for column in header]
        if REQUIRED <= set(columns):
            break
    else:
        raise ValueError("No CDR header containing all required columns was found.")

    accepted = rejected = 0
    while True:
        source_line = rows.line_num + 1
        row = next(rows, None)
        if row is None:
            break
        if not any(value.strip() for value in row):
            continue
        try:
            if len(row) != len(columns):
                raise ValueError("column count differs from header")
            record = dict(zip(columns, (value.strip() for value in row)))
            if not record["calling_number"] or not record["called_number"]:
                raise ValueError("missing calling or called number")
            timestamp = datetime.fromisoformat(record["timestamp"])
            duration = int(record["duration_seconds"])
            if duration < 0:
                raise ValueError("duration cannot be negative")
        except ValueError as error:
            rejected += 1
            print(f"Line {source_line} rejected: {error}")
            continue
        accepted += 1
        print(f"Line {source_line}: {record['calling_number']} -> "
              f"{record['called_number']} at {timestamp} ({duration}s)")

    print(f"{accepted} accepted, {rejected} rejected")


if __name__ == "__main__":
    import_preview(Path(__file__).with_name("synthetic_cdr.csv"))
