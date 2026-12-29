"""Stub: places an order."""

import json
import sys

sys.stdin.readline()
sys.stdout.write(json.dumps({"type": "order", "side": "buy", "quantity": 1}) + "\n")
sys.stdout.flush()
sys.stdin.readline()
