"""Bounded execution snapshots. Only loaded in the isolated runner."""

import json
import os
import sys
from collections import deque
from itertools import islice
from wire import pack


def snapshot(value, budget, depth=0):
    # Never consume a student iterator or call a user-supplied formatter.
    budget[0] -= 1
    if budget[0] < 0 or depth > 5:
        raise ValueError
    t = type(value)
    if t in (int, bool, float, str, type(None)):
        if t is str and len(value) > 256 or t is int and value.bit_length() > 256:
            raise ValueError
        return value
    if t is dict:
        return {
            snapshot(k, budget, depth + 1): snapshot(v, budget, depth + 1)
            for k, v in value.items()
        }
    if t in (list, tuple, set, deque, frozenset):
        ctor = list if t is deque else set if t is frozenset else t
        return ctor(snapshot(v, budget, depth + 1) for v in value)
    raise ValueError


class Recording:
    def __init__(self, fd, size):
        self.fd = fd
        self.remaining = size - 64
        self.last = {}
        self.count = 0

    def record(self, frame, event, arg):
        if frame.f_code.co_filename not in ("submission.py", "provided.py"):
            return None
        if event not in ("line", "return", "exception"):
            return self.record
        if self.count >= 600:
            self.stop()
            return None
        try:
            # Inner scopes override outer locals. This also picks up changes
            # made through a closure or in a recursive traversal.
            values = {}
            current = frame
            for _ in range(16):
                if current is None or current.f_code.co_filename not in (
                    "submission.py",
                    "provided.py",
                ):
                    break
                for k, v in islice(current.f_locals.items(), 40):
                    if k not in values and not k.startswith(".") and not callable(v):
                        values[k] = v
                current = current.f_back
            if event == "return":
                values["$return"] = arg
            state = {}
            for k, v in islice(values.items(), 48):
                try:
                    state[k] = pack(snapshot(v, [400]))
                except (ValueError, TypeError, RecursionError):
                    state[k] = ["stripped", type(v).__name__]
            encoded = {k: json.dumps(v) for k, v in state.items()}
            delta = {k: v for k, v in state.items() if self.last.get(k) != encoded[k]}
            packet = [
                frame.f_lineno,
                frame.f_code.co_name,
                frame.f_code.co_filename == "provided.py",
                event,
                delta,
                list(self.last.keys() - state.keys()),
            ]
            line = (json.dumps(packet, separators=(",", ":")) + "\n").encode()
            if len(line) > self.remaining:
                self.stop()
                return None
            os.write(self.fd, line)
            self.remaining -= len(line)
            self.last = encoded
            self.count += 1
        except Exception:
            self.stop()
            return None
        return self.record

    def stop(self):
        sys.settrace(None)
        os.write(self.fd, b"null\n")
