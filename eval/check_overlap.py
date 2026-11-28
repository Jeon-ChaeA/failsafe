#!/usr/bin/env python3
"""dev와 holdout의 누수를 점검한다.

holdout은 "처음 보는 질문"이라야 한다(eval/README.md). dev로 개선한 것이 holdout에
그대로 통하면 일반화 성능을 못 잰다. 그래서 두 가지를 본다.

(a) 같은 근거 조각을 쓰는 dev×holdout 쌍 — 참고용(같은 조각에서 다른 사실을 물으면 괜찮다).
(b) 그중 정답이 서로 포함관계인 쌍 — 같은 사실을 묻는 누수. 하나라도 있으면 종료 코드 1.

씀: python3 eval/check_overlap.py
문항을 바꾸면 돌린다.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name):
    return [json.loads(l) for l in (HERE / name).open()]


def norm(s):
    return re.sub(r'[\s\W_]+', '', s).lower()


def contained(a, b):
    na, nb = norm(a), norm(b)
    if not na or not nb:
        return False
    return na in nb or nb in na


def main():
    dev = load('questions-dev.jsonl')
    hold = load('questions-holdout.jsonl')
    shared_pairs, leak_pairs = [], []
    for d in dev:
        for h in hold:
            shared = set(d['evidence_ids']) & set(h['evidence_ids'])
            if not shared:
                continue
            shared_pairs.append((d, h, shared))
            if contained(d['answer'], h['answer']):
                leak_pairs.append((d, h, shared))

    print(f"(a) 같은 근거 조각을 쓰는 dev×holdout 쌍: {len(shared_pairs)}건")
    for d, h, sh in shared_pairs:
        print(f"    {d['id']} × {h['id']}  공유={sorted(sh)}")
    print(f"\n(b) 정답이 포함관계인 쌍(누수): {len(leak_pairs)}건")
    for d, h, sh in leak_pairs:
        print(f"    {d['id']} × {h['id']}  공유={sorted(sh)}")
        print(f"      dev답:  {d['answer']}")
        print(f"      hold답: {h['answer']}")

    if leak_pairs:
        print("\n누수 있음. holdout 문항을 바꿔라.")
        return 1
    print("\n누수 없음((b) 0건). (a)에만 나오는 쌍은 같은 조각에서 다른 사실을 묻는 것이다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
