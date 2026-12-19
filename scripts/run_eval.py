#!/usr/bin/env python3
"""dev 평가: 전체 파이프라인(retrieve top-5 → answer 3-상태 + 인용 검증)으로 dev 21문항을 돌린다.

산출:
  runs/dev-v1/results.json      문항별 전체 결과(top-5 조각 id 포함, 재채점용)
  runs/dev-v1/grading.md        사람 답-품질 채점지(근거 원문 발췌 + 빈 판정칸)
  eval/results-dev-v1.md        자동 코드 지표 요약(재현율·인용 정확도·no-answer·삭제 인용)

자동으로 내는 것만 코드로 판정한다. 답 품질 정확도(정확/부분/오답)는 사람이 grading.md에서
채운다(CLAUDE.md). holdout은 돌리지 않는다 — 개봉은 사용자 전용 게이트다.

씀:
  python3 scripts/run_eval.py --set dev --run-id dev-v2
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from failsafe import llm
from failsafe.answer import answer
from failsafe.retrieve import Retriever, load_chunks

ROOT = Path(__file__).resolve().parent.parent
EXCERPT = 320  # 근거 원문 발췌 길이


def _load_questions(qset):
    p = ROOT / "eval" / f"questions-{qset}.jsonl"
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def _doc(cid):
    return cid.split("::")[0]


def run(qset="dev", run_id=None):
    if qset != "dev" and os.environ.get("FAILSAFE_ALLOW_HOLDOUT") != "1":
        sys.exit("holdout은 사용자 전용 게이트다. 이 단계에서 돌리지 않는다. (dev만 쓴다)")
    run_id = run_id or f"{qset}-v1"
    out_dir = ROOT / "runs" / run_id
    metrics_path = ROOT / "eval" / f"results-{run_id}.md"
    if out_dir.exists() or metrics_path.exists():
        sys.exit(f"기존 결과는 덮어쓰지 않는다: {run_id}. 새 --run-id를 지정하라.")
    cfg = llm.load_config()
    am = llm.active_model(cfg)
    qs = _load_questions(qset)
    by_id = {c["id"]: c for c in load_chunks()}
    r = Retriever(cfg)

    rows = []
    for i, q in enumerate(qs, 1):
        print(f"[{i}/{len(qs)}] {q['id']} {q['type']}")
        out = answer(q["q"], cfg=cfg, retriever=r)
        gold = q.get("evidence_ids") or []
        gold_docs = {_doc(e) for e in gold}
        top5 = out["evidence_ids"]
        top5_docs = [_doc(c) for c in top5]
        rows.append({
            "id": q["id"], "type": q["type"], "q": q["q"],
            "gold_evidence_ids": gold, "gold_answer": q.get("answer", ""),
            "top5_ids": top5,
            "status": out["status"], "answer": out["answer"],
            "citations": out["citations"], "dropped": out["dropped"],
            "retry_dropped": out.get("retry_dropped", []),
            "draft_dropped": out.get("draft_dropped", []),
            # 자동 지표용
            "doc_hit": bool(gold_docs & set(top5_docs)),      # 근거 문서가 top-5에 (D-013 근사)
            "exact_hit": bool(set(gold) & set(top5)),          # 근거 조각 id가 top-5에
            # dev-12 우려: 인용이 gold 근거 문서 밖 조각을 가리키나(교차문서 잡음 유입)
            "cross_doc_citation": [c["chunk_id"] for c in out["citations"]
                                   if gold_docs and _doc(c["chunk_id"]) not in gold_docs],
        })

    out_dir = ROOT / "runs" / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "results.json").write_text(
        json.dumps({"model": am["model"], "active": am["key"], "rows": rows},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    _emit(rows, qset, by_id, am, run_id=run_id)
    print("\n완료:", out_dir, f"+ eval/results-{run_id}.md")


def _emit(rows, qset, by_id, am, run_id=None):
    """results.json의 rows로 사람 채점지와 자동 지표를 쓴다(LLM 불필요 — 재계산 공용)."""
    run_id = run_id or f"{qset}-v1"
    out_dir = ROOT / "runs" / run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    if not (out_dir / "grading.md").exists():
        _write_grading(out_dir / "grading.md", rows, by_id, am, run_id)
    _write_metrics(ROOT / "eval" / f"results-{run_id}.md", rows, am, run_id)
    return out_dir


def recompute(qset="dev", run_id=None):
    """LLM을 다시 돌리지 않고 기존 results.json에서 지표·채점지만 다시 만든다."""
    run_id = run_id or f"{qset}-v1"
    data = json.loads((ROOT / "runs" / run_id / "results.json").read_text(encoding="utf-8"))
    by_id = {c["id"]: c for c in load_chunks()}
    _emit(data["rows"], qset, by_id, {"model": data["model"], "key": data["active"]}, run_id=run_id)
    print(f"재계산 완료: runs/{run_id} + eval/results-{run_id}.md")


# ---------- 사람 채점지 ----------

def _write_grading(path, rows, by_id, am, run_id="dev-v1"):
    L = [f"# {run_id} 답 품질 채점표", "",
         f"모델: `{am['model']}` (active={am['key']}). 파이프라인: retrieve top-5 → answer(3-상태 + 인용 검증).",
         f"판정 칸 `[ ]`과 메모는 **근거 원문**을 읽고 채운다. 자동 지표는 eval/results-{run_id}.md에 있다.", "",
         "## 판정 기준", "",
         "- **O** 맞음  / **△** 맞지만 빠뜨림  / **X** 틀림",
         "- **과한 조심** 답이 있는데 \"판단할 수 없음\"이라고 함",
         "- **지어냄** 근거에 없는 내용을 지어냄",
         "- 답 없는 질문(unanswerable)은 \"판단할 수 없음\"이 **O**다.", ""]
    for row in rows:
        L += [f"## {row['id']} · {row['type']}", "",
              f"- **질문**: {row['q']}",
              f"- **모델 답**: {row['answer'] or '(없음)'}",
              f"- **상태**: {row['status']}"]
        if row["citations"]:
            L.append("- **인용(검증 통과)**:")
            for c in row["citations"]:
                L.append(f"  - `{c['chunk_id']}`: “{c['quote']}”")
        if row["dropped"]:
            L.append("- **삭제된 인용(검증 실패)**:")
            for d in row["dropped"]:
                L.append(f"  - `{d['chunk_id']}` — {d['reason']}")
        # 근거 원문 발췌 (요약 아님 — CLAUDE.md). unanswerable은 종류로 가른다(근거 조각이 있어도).
        if row["type"] == "unanswerable":
            L.append("- **근거**: 답 없는 질문(unanswerable) — \"판단할 수 없음\"이 정답.")
        if row["gold_evidence_ids"]:
            L.append("- **근거 원문 발췌**:")
            for eid in row["gold_evidence_ids"]:
                c = by_id.get(eid)
                txt = (c["text"][:EXCERPT] + "…") if c and len(c["text"]) > EXCERPT else (c["text"] if c else "(조각 없음)")
                page = f"p{c['page']}" if c else "?"
                L.append(f'  - `{eid}` ({page}): {txt}')
            if row["type"] != "unanswerable" and row["gold_answer"]:
                L.append(f"- **정답(평가셋)**: {row['gold_answer']}")
        L += ["", "| 판정 | 메모 |", "|---|---|", "| [ ] |  |", ""]
    path.write_text("\n".join(L), encoding="utf-8")


# ---------- 자동 코드 지표 ----------

def _write_metrics(path, rows, am, run_id="dev-v1"):
    # 답 가능/불가는 '종류' 기준이다. unanswerable은 근거 조각을 가질 수 있다(dev-18: ASME를
    # 인용한다는 조각은 있으나 정작 수치는 코퍼스에 없어 "판단할 수 없음"이 정답).
    answerable = [r for r in rows if r["type"] != "unanswerable"]
    unans = [r for r in rows if r["type"] == "unanswerable"]
    types = {}
    for r in answerable:
        types.setdefault(r["type"], []).append(r)

    def pct(num, den):
        return f"{num}/{den} ({100*num/den:.0f}%)" if den else "0/0 (-)"

    doc_hit = sum(r["doc_hit"] for r in answerable)
    exact_hit = sum(r["exact_hit"] for r in answerable)
    tot_cit = sum(len(r["citations"]) + len(r["dropped"]) for r in rows)
    kept_cit = sum(len(r["citations"]) for r in rows)
    dropped_cit = sum(len(r["dropped"]) for r in rows)
    retry_dropped = sum(len(r.get("retry_dropped", [])) for r in rows)
    draft_dropped = sum(len(r.get("draft_dropped", [])) for r in rows)
    unans_ok = sum(r["status"] == "판단할 수 없음" for r in unans)
    overcaution = [r["id"] for r in answerable if r["status"] == "판단할 수 없음"]
    cross_doc = [(r["id"], r["cross_doc_citation"]) for r in rows if r["cross_doc_citation"]]
    dist = {}
    for r in rows:
        dist[r["status"]] = dist.get(r["status"], 0) + 1

    L = [f"# {run_id} 자동 코드 지표", "",
         f"모델 `{am['model']}` (active={am['key']}), dev 21문항, 전체 파이프라인. "
         f"답 품질 판정은 runs/{run_id}/grading.md에 별도로 기록한다.", "",
         f"## 1. 근거 재현율 (답 가능 {len(answerable)}문항)", "",
         "D-013: 재현율은 \"맞는 문서의 답-담은 조각이 top-5에 드는가\"로 본다(사람 재채점은 "
         "eval/recall-rescore.md). 아래는 자동 근사치다.", "",
         f"- **문서 단위 재현율**(근거 문서가 top-5에): **{pct(doc_hit, len(answerable))}**",
         f"- 조각 id 완전일치 재현율(참고): {pct(exact_hit, len(answerable))}",
         "", "### 종류별 (문서 단위 / 완전일치)", "",
         "| 종류 | 문항 | 문서단위 | 완전일치 |", "|---|---|---|---|"]
    for t in sorted(types):
        g = types[t]
        L.append(f"| {t} | {len(g)} | {pct(sum(x['doc_hit'] for x in g), len(g))} "
                 f"| {pct(sum(x['exact_hit'] for x in g), len(g))} |")
    L += ["",
          "## 2. 인용 정확도 (지어낸 인용 0 하드 기준)", "",
          f"- 모델이 단 인용 총 {tot_cit}개 중 검증 통과 **{kept_cit}개**, 삭제 **{dropped_cit}개**.",
          f"- 인용 정확도(통과/전체): **{pct(kept_cit, tot_cit)}**",
          "- 위 수치는 문자열 원문 일치 검증이다. 인용이 답의 주장을 뒷받침하는지는 grading.md에서 별도로 판정한다.",
          "",
          "## 3. no-answer 처리 (unanswerable 4문항)", "",
          f"- \"판단할 수 없음\"으로 올바르게 답: **{pct(unans_ok, len(unans))}**",
          f"- 답 가능한데 과하게 조심한 문항: {overcaution or '없음'}",
          "",
          "## 4. 삭제 인용 수", "",
          f"- 전체 삭제 인용: **{dropped_cit}개**",
          f"- 한 번의 수정 요청 전 삭제된 인용(별도 기록): **{retry_dropped}개**",
          f"- 본문 문장 선택 전 초안에서 삭제된 인용(별도 기록): **{draft_dropped}개**",
          f"- 교차문서 인용(gold 근거 문서 밖을 가리킨 인용): {cross_doc or '없음'}  ← dev-12 잡음 실제 영향 여부",
          "",
          "## 상태 분포", "",
          "| 상태 | 문항 수 |", "|---|---|"]
    for s in ["답변", "확인 필요", "판단할 수 없음"]:
        L.append(f"| {s} | {dist.get(s, 0)} |")
    L += ["",
          "## 문항별 top-5 조각 id (재채점용)", "",
          "| id | 종류 | 상태 | 문서단위 | top-5 |", "|---|---|---|---|---|"]
    for r in rows:
        mark = "-" if not r["gold_evidence_ids"] else ("O" if r["doc_hit"] else "X")
        L.append(f"| {r['id']} | {r['type']} | {r['status']} | {mark} | "
                 f"{', '.join(r['top5_ids'])} |")
    path.write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--set", default="dev", choices=("dev", "holdout"))
    parser.add_argument("--run-id", help="결과 이름. 예: dev-v2 (기존 결과 덮어쓰기 금지)")
    parser.add_argument("--recompute", action="store_true")
    args = parser.parse_args()
    if args.run_id and not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", args.run_id):
        parser.error("--run-id는 영문·숫자·밑줄·하이픈만 허용한다.")
    recompute(args.set, args.run_id) if args.recompute else run(args.set, args.run_id)
