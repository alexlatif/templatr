"""Normalize a stream of named records with stable JSON Lines output."""

import json
import sys


def normalize(record):
    return {"name": record["name"].strip()}


def run(source, sink):
    for line in source:
        if line.strip():
            record = normalize(json.loads(line))
            sink.write(json.dumps(record, sort_keys=True) + "\n")


if __name__ == "__main__":
    run(sys.stdin, sys.stdout)
