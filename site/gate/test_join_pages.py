#!/usr/bin/env python3
"""site/gate/join_pages.py: two notes with one number are named (the join stops on them). Exit 1 if not."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import join_pages   # noqa: E402
sys.exit(0 if join_pages.twice([("1", "N9", "a"), ("2", "N10", "b"), ("3", "N9", "c")]) == ["N9"] and not join_pages.twice([("1", "N9", "a")]) else 1)
