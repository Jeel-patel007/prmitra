"""Week 1: git diff main | python review_local.py"""
import sys
from app.llm import review_diff

for f in review_diff(sys.stdin.read()) :
    print(f"{f.path}:{f.line} [{f.severity}] {f.body}")
