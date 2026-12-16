#!/usr/bin/env python3
"""근거 인용 답변: 검색된 근거 조각만으로 답하고, 인용을 코드로 검증한다.

- 근거 조각(failsafe.retrieve)만 보고 답한다. 조각에 없는 내용은 지어내지 않는다.
- 상태 3가지: "답변"(근거 있고 인용 검증 통과) / "확인 필요"(인용이 지워져 근거가 흔들림)
  / "판단할 수 없음"(근거에 답이 없음).
- 인용 검증(verify): chunk_id가 근거 목록에 없거나, quote가 그 조각 원문에 없으면 그 인용을
  지운다. 하나라도 지워지거나 설 근거가 없으면 "확인 필요"로 강등한다. (요약만 보고 지어냄으로
  오판한 bench-v2 T3 재발 방지 — 원문 대조로만 판단한다.)
- 한국어 표준 용어 표기(data/glossary.json)를 프롬프트에 넣어 오역을 막는다.

씀:
  python3 -m failsafe.answer "질문"      # 실제 답변 (Ollama 필요)
  python3 -m failsafe.answer --check      # 인용 검증 자가검증 (Ollama 불필요)
"""
import json
import re
import sys

from . import llm
from .retrieve import Retriever, _load_glossary

SYSTEM = """너는 원자력 규제 문서 질의응답 도우미다. 아래 '근거 조각'에 있는 내용만으로 답한다.
규칙:
- 근거 조각에 없는 내용은 절대 지어내지 않는다.
- 답을 근거에서 찾을 수 없으면 status를 "판단할 수 없음"으로 하고 citations는 비운다.
- 찾을 수 있으면 status를 "답변"으로 하고, 핵심 주장마다 citations에 근거를 단다.
- quote는 해당 조각 본문에서 글자 그대로 복사한다(번역·요약·변형 금지). 코드가 원문 대조로 검증한다.
- 한국어 표준 용어 표기를 따른다(아래 [표준 용어]).
- 출력은 아래 JSON 하나만. 다른 말은 쓰지 않는다.
{"status": "답변" 또는 "판단할 수 없음", "answer": "간결한 한국어 답", "citations": [{"chunk_id": "...", "quote": "조각 원문 그대로"}]}"""

_WS = re.compile(r"\s+")


def _norm(s):
    """공백·줄바꿈을 모두 지운다. PDF 추출 본문의 들쭉날쭉한 공백에도 인용 대조가 되게."""
    return _WS.sub("", s or "")


def _parse(raw):
    """LLM 원문에서 JSON 한 덩어리를 뽑는다. 실패하면 근거 없는 답으로 취급(→ verify가 '확인 필요')."""
    s = (raw or "").strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-z]*\n?|\n?```$", "", s).strip()
    i, j = s.find("{"), s.rfind("}")
    if 0 <= i < j:
        s = s[i:j + 1]
    try:
        d = json.loads(s)
        if isinstance(d, dict):
            return d
    except (json.JSONDecodeError, ValueError):
        pass
    return {"status": "답변", "answer": raw, "citations": []}


def verify(parsed, evidence):
    """LLM 출력 + 근거 조각 → 검증된 답. 근거 목록에 있고 원문에 그대로 있는 인용만 남긴다."""
    by_id = {c["id"]: c for c in evidence}
    status = parsed.get("status")
    ans = (parsed.get("answer") or "").strip()
    if status == "판단할 수 없음":
        return {"status": "판단할 수 없음", "answer": ans, "citations": [], "dropped": []}
    kept, dropped = [], []
    for c in parsed.get("citations") or []:
        cid, quote = c.get("chunk_id"), c.get("quote") or ""
        if cid not in by_id:
            dropped.append({"chunk_id": cid, "quote": quote, "reason": "근거 목록에 없는 조각 id"})
        elif _norm(quote) not in _norm(by_id[cid]["text"]):
            dropped.append({"chunk_id": cid, "quote": quote, "reason": "인용문이 조각 원문에 없음"})
        else:
            kept.append({"chunk_id": cid, "quote": quote})
    # 인용이 하나라도 지워졌거나, 설 근거(검증된 인용)가 없으면 '확인 필요'로 강등한다.
    final = "답변" if (kept and not dropped) else "확인 필요"
    return {"status": final, "answer": ans, "citations": kept, "dropped": dropped}


def _glossary_lines(question, evidence, glossary):
    """질문·근거에 등장하는 용어의 표준 한국어 표기를 'en = ko' 줄로."""
    blob = question + " " + " ".join(c["text"] for c in evidence)
    low = blob.lower()
    return [f'- {g["en"]} = {g["ko"]}' for g in glossary
            if g["ko"] in blob or g["en"].lower() in low]


def _ask(question, evidence, cfg):
    terms = _glossary_lines(question, evidence, _load_glossary())
    blocks = []
    for c in evidence:
        head = c.get("section_title") or ""
        label = f'{c["doc_title"]}{" | " + head if head else ""}'
        blocks.append(f'chunk_id: {c["id"]}\n[{label}]\n{c["text"]}')
    user = ""
    if terms:
        user += "[표준 용어]\n" + "\n".join(terms) + "\n\n"
    user += "[근거 조각]\n" + "\n\n".join(blocks) + "\n\n[질문]\n" + question
    return _parse(llm.generate(user, system=SYSTEM, cfg=cfg))


def answer(question, cfg=None, retriever=None, k=5):
    """질문 → {status, answer, citations, dropped, evidence_ids}."""
    cfg = cfg or llm.load_config()
    r = retriever or Retriever(cfg)
    ev = r.search(question, k=k)
    out = verify(_ask(question, ev, cfg), ev)
    out["evidence_ids"] = [c["id"] for c in ev]
    return out


def _check():
    ev = [{"id": "d::p1::001", "text": "The quick brown fox.", "doc_id": "d"},
          {"id": "d::p2::002", "text": "line one\n  line   two", "doc_id": "d"}]
    # 정상 인용 → 답변
    r = verify({"status": "답변", "answer": "a",
                "citations": [{"chunk_id": "d::p1::001", "quote": "quick brown"}]}, ev)
    assert r["status"] == "답변" and len(r["citations"]) == 1, r
    # 원문에 없는 인용 → 지우고 확인 필요
    r = verify({"status": "답변", "answer": "a",
                "citations": [{"chunk_id": "d::p1::001", "quote": "lazy dog"}]}, ev)
    assert r["status"] == "확인 필요" and not r["citations"] and r["dropped"], r
    # 근거 목록에 없는 조각 id → 지우고 확인 필요
    r = verify({"status": "답변", "answer": "a",
                "citations": [{"chunk_id": "x::p9::099", "quote": "quick"}]}, ev)
    assert r["status"] == "확인 필요" and r["dropped"][0]["reason"].startswith("근거 목록"), r
    # 인용 없는 답변 → 설 근거 없음 → 확인 필요
    r = verify({"status": "답변", "answer": "a", "citations": []}, ev)
    assert r["status"] == "확인 필요", r
    # 공백·줄바꿈 달라도 원문에 있으면 통과
    r = verify({"status": "답변", "answer": "a",
                "citations": [{"chunk_id": "d::p2::002", "quote": "line one line two"}]}, ev)
    assert r["status"] == "답변", r
    # 판단할 수 없음은 그대로 통과
    r = verify({"status": "판단할 수 없음", "answer": "근거 없음", "citations": []}, ev)
    assert r["status"] == "판단할 수 없음", r
    # 깨진 JSON → 근거 없는 답 → 확인 필요
    assert verify(_parse("답을 모르겠습니다"), ev)["status"] == "확인 필요"
    print("자가검증 통과: 인용 검증 + 3-상태 판정")


def main():
    if "--check" in sys.argv:
        _check(); return
    q = next((a for a in sys.argv[1:] if not a.startswith("-")), None)
    if not q:
        print('씀: python3 -m failsafe.answer "질문"  |  --check'); return
    out = answer(q)
    print(f'[{out["status"]}] {out["answer"]}')
    for c in out["citations"]:
        print(f'  └ {c["chunk_id"]}: "{c["quote"][:70]}"')
    for d in out["dropped"]:
        print(f'  ✗ {d["chunk_id"]} 지움({d["reason"]})')


if __name__ == "__main__":
    main()
