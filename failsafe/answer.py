#!/usr/bin/env python3
"""근거 인용 답변: 검색된 근거 조각만으로 답하고, 인용을 코드로 검증한다.

- 근거 조각(failsafe.retrieve)만 보고 답한다. 조각에 없는 내용은 지어내지 않는다.
- 상태 3가지: "답변"(근거 있고 인용 검증 통과) / "확인 필요"(인용이 지워져 근거가 흔들림)
  / "판단할 수 없음"(근거에 답이 없음).
- 인용 검증(verify): chunk_id가 근거 목록에 없거나, quote가 그 조각 원문에 없으면 그 인용을
  지운다. 하나라도 지워지거나 설 근거가 없으면 "확인 필요"로 강등한다. (요약만 보고 지어냄으로
  오판한 bench-v2 T3 재발 방지 — 원문 대조로만 판단한다.)
- 한국어 표준 용어 표기(data/glossary.json)를 프롬프트에 넣어 오역을 막는다.
- 답 생성 후 로컬 모델이 본문 문장 ID를 별도로 고른다. 코드가 그 문장의 원문·출처를 붙이고
  다시 검증한다. 문장이 실제 주장을 뒷받침하는지에 대한 최종 평가는 원문 검토로 한다.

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
- 한국어 표준 용어 표기를 복합어에도 적용한다(아래 [표준 용어]).
- 문서의 주제를 물으면 문서 자체의 설명을 답한다. 참조 문서의 목적을 질문 대상 문서의 목적으로 바꾸지 않는다.
- 질문의 모든 요구에 답한다. 근거에 구체적인 날짜가 있으면 연월일까지 답하고, 요청한 수치·단위가 없으면 판단할 수 없음으로 답한다.
- 출력은 아래 JSON 하나만. 다른 말은 쓰지 않는다.
{"status": "답변" 또는 "판단할 수 없음", "answer": "간결한 한국어 답", "citations": [{"chunk_id": "...", "quote": "조각 원문 그대로"}]}"""

_WS = re.compile(r"\s+")


def _norm(s):
    """공백과 이중 이스케이프된 공백만 정규화한다. 인용 내용은 고치지 않는다."""
    s = (s or "").replace("\\n", "\n").replace("\\r", "\r").replace("\\t", "\t")
    return _WS.sub("", s)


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
        elif not _norm(quote) or _norm(quote) not in _norm(by_id[cid]["text"]):
            dropped.append({"chunk_id": cid, "quote": quote, "reason": "인용문이 조각 원문에 없음"})
        else:
            kept.append({"chunk_id": cid, "quote": quote})
    # 인용이 하나라도 지워졌거나, 설 근거(검증된 인용)가 없으면 '확인 필요'로 강등한다.
    final = "답변" if (kept and not dropped) else "확인 필요"
    return {"status": final, "answer": ans, "citations": kept, "dropped": dropped}


def _glossary_lines(question, evidence, glossary):
    """질문·근거에 등장하는 용어의 표준 한국어 표기를 'en = ko' 줄로."""
    blob = question + " " + " ".join(
        " ".join((c.get("doc_title", ""), c.get("section_title") or "", c["text"]))
        for c in evidence)
    low = blob.lower()
    return [f'- {g["en"]} = {g["ko"]}'
            + (f' (금지 번역: {g["common_mistranslation"]})' if g.get("common_mistranslation") else "")
            for g in glossary
            if g["ko"] in blob or g["en"].lower() in low]


def _ask(question, evidence, cfg, feedback=None):
    # 주제 질문에서는 참조 문서 소개보다 문서 자체의 설명을 우선한다.
    if "다루" in question and len({c["doc_id"] for c in evidence}) == 1:
        own_subject = [c for c in evidence if re.search(
            r"(?:^|[.!?]\s+)This\s+(?:RG|regulatory guide|guide|document|report)\s+"
            r"(?:is|provides|describes|addresses|focuses)\b", c["text"], re.I)]
        if own_subject:
            evidence = own_subject
    terms = _glossary_lines(question, evidence, _load_glossary())
    blocks = []
    for c in evidence:
        head = c.get("section_title") or ""
        label = f'{c["doc_title"]}{" | " + head if head else ""}'
        blocks.append(f'chunk_id: {c["id"]}\n문서·절 제목(문맥 전용, 인용 금지): {label}\n본문(quote는 아래에서만 복사):\n{c["text"]}')
    user = "[근거 조각]\n" + "\n\n".join(blocks)
    if terms:
        user += "\n\n[표준 용어]\n" + "\n".join(terms)
    user += "\n\n[질문]\n" + question
    titles = {c["doc_title"] for c in evidence}
    if "다루" in question and len(titles) == 1:
        user += ("\n[질문 대상의 제목]\n" + next(iter(titles))
                 + "\n문서가 다루는 대상과 접근법을 모두 답하라. 제목 자체를 인용하지 말고 주장을 뒷받침하는 본문 문장을 인용하라. "
                 "제목의 risk-informed는 리스크 정보 활용, plant-specific은 발전소별이다. 해당 표현이 제목에 있으면 답에서도 빠뜨리지 마라. "
                 "참조 문서의 설명이나 개별 예시 목록으로 이 문서의 주제를 대신하지 마라.")
    if re.search(r"언제|시행일|날짜", question):
        for c in evidence:
            for date in re.findall(r"\[시행\s+[^\]]+\]", c["text"]):
                user += f'\n[원문 시행 표기] {c["id"]}: {date}'
        user += "\nInclude the explicit effective date above as year, month and day in the answer. A condition such as 발령한 날 is insufficient."
    user += ("\n질문의 모든 요구에 답하고, 주장을 직접 뒷받침하는 짧은 본문 구절을 인용하여 JSON으로 답하라. "
             "질문 대상 문서와 근거가 다르거나 요청한 수치·단위가 없으면 판단할 수 없음으로 답하라. "
             "주변의 관련 문서를 요약하는 것으로 질문에 대한 답을 대신하지 마라.")
    if feedback:
        user += "\n\n[이전 출력의 수정 요청]\n" + feedback
    return _parse(llm.generate(user, system=SYSTEM, cfg=cfg, json_output=True))


def _select_citations(question, draft, evidence, cfg):
    """답 내용과 별도로 근거 문장을 고른다. 인용문·출처는 모델이 다시 쓰지 않는다."""
    candidates = {}
    for c in evidence:
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])", c["text"]):
            if sentence.strip():
                candidates[f"S{len(candidates)}"] = {"chunk_id": c["id"], "quote": sentence.strip()}
    system = """너는 답변의 근거 문장을 선택하는 편집자다. 답변을 바꾸지 말고 본문 후보 ID만 고른다.
- 답변을 대상·주제·접근법·적용 단계·수치·조건 등 핵심 주장으로 나누고, 모든 주장에 필요한 문장을 빠짐없이 선택한다. 선택 개수를 두 개로 제한하지 않는다.
- 주제가 품질보증이면 품질보증 요구사항을 설명하는 문장을 선택한다. 설계·건설 단계도 답했다면 설계·제작·설치 등 적용 활동이 나오는 문장도 필요하다. 표준 승인 내역, 문서 제공 경로, 일반적인 지침 소개만으로 그 적용 단계를 뒷받침할 수 없다.
- 대상·접근법·조건을 답했으면 각각을 뒷받침한다. 리스크 정보 활용 접근법에는 PRA 결과의 활용이나 정성·정량 분석 등 의사결정 방법을 설명하는 문장이 필요하다. 면제 조건이나 위험 증감 결과만 설명하는 문장으로 그 접근법을 대신하지 않는다.
- 수량을 답했으면 실제 수량과 종류별 조건이 담긴 문장을 선택한다. 목록의 도입부만 선택하지 않는다.
- 질문 대상 문서와 후보가 설명하는 주체를 구분한다. 문서 제목은 본문 근거를 대신하지 않는다.
- 인용문을 새로 쓰거나 합치지 않는다. 후보 ID만 반환한다. 충분한 근거를 찾지 못하면 빈 목록을 반환한다.
출력: {"sentence_ids": []} 형태의 JSON만 반환하며, 목록에는 실제로 선택한 후보 ID를 넣는다."""
    terms = _glossary_lines(question, evidence, _load_glossary())
    prompt = (f"[질문]\n{question}\n[답변]\n{draft['answer']}\n[표준 용어]\n"
              + "\n".join(terms) + "\n[본문 후보]\n"
              + json.dumps(candidates, ensure_ascii=False))
    selected = _parse(llm.generate(prompt, system=system, cfg=cfg, json_output=True)).get("sentence_ids")
    if not isinstance(selected, list) or any(not isinstance(sid, str) for sid in selected):
        return [{"chunk_id": None, "quote": "잘못된 인용 선택 출력"}]
    return [candidates.get(sid, {"chunk_id": None, "quote": sid})
            for sid in dict.fromkeys(selected)]


def answer(question, cfg=None, retriever=None, k=5):
    """질문 → {status, answer, citations, dropped, evidence_ids}."""
    cfg = cfg or llm.load_config()
    r = retriever or Retriever(cfg)
    ev = r.search(question, k=k)
    out = verify(_ask(question, ev, cfg), ev)
    problems = []
    if out["status"] == "확인 필요":
        problems.append("인용 검증에 실패했다. 제목·번역·여러 문장의 조합 대신 본문에서 짧고 연속된 원문 구절을 그대로 복사하라.")
    if ("다루" in question and out["status"] != "판단할 수 없음"
            and len({c["doc_id"] for c in ev}) == 1
            and any("risk-informed" in c["doc_title"].lower() for c in ev)
            and not re.search(r"리스크|위험|risk-informed", out["answer"], re.I)):
        problems.append("문서 제목에 명시된 risk-informed(리스크 정보 활용) 접근법을 답에서 빠뜨렸다. 변경 대상과 이 접근법을 모두 답하라.")
    # 잘못된 인용·명시적 누락은 같은 로컬 모델로 한 번만 수정한다.
    if problems:
        previous = out
        feedback = "이전 답: " + previous["answer"] + "\n" + "\n".join(problems)
        failed_ids = {c["chunk_id"] for c in previous["dropped"]}
        quotes = [{"chunk_id": c["id"], "quote": sentence.strip()}
                  for c in ev if c["id"] in failed_ids
                  for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z])", c["text"])
                  if sentence.strip()]
        if quotes:
            feedback += ("\n원문에서 추출한 인용 후보다. 필요한 후보를 그대로 복사하고, 서로 붙이지 마라:\n"
                         + json.dumps(quotes, ensure_ascii=False))
        out = verify(_ask(question, ev, cfg, feedback=feedback), ev)
        out["retry_dropped"] = previous["dropped"]
    if out["status"] != "판단할 수 없음":
        selected = _select_citations(question, out, ev, cfg)
        verified = verify({"status": "답변", "answer": out["answer"], "citations": selected}, ev)
        verified["draft_dropped"] = out["dropped"]
        verified["retry_dropped"] = out.get("retry_dropped", [])
        out = verified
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
    # 빈 인용문은 모든 문자열의 부분 문자열이지만 근거로 인정하지 않는다.
    for quote in ("", " \n "):
        r = verify({"status": "답변", "answer": "a",
                    "citations": [{"chunk_id": "d::p1::001", "quote": quote}]}, ev)
        assert r["status"] == "확인 필요" and not r["citations"] and r["dropped"], r
    # 공백·줄바꿈 달라도 원문에 있으면 통과
    r = verify({"status": "답변", "answer": "a",
                "citations": [{"chunk_id": "d::p2::002", "quote": "line one line two"}]}, ev)
    assert r["status"] == "답변", r
    # 모델이 JSON 줄바꿈을 이중 이스케이프해도 같은 원문 공백으로 대조한다.
    r = verify({"status": "답변", "answer": "a",
                "citations": [{"chunk_id": "d::p2::002", "quote": r"line one\nline two"}]}, ev)
    assert r["status"] == "답변", r
    assert _norm(r"line one\qline two") != _norm("line one line two")
    # 판단할 수 없음은 그대로 통과
    r = verify({"status": "판단할 수 없음", "answer": "근거 없음", "citations": []}, ev)
    assert r["status"] == "판단할 수 없음", r
    # 깨진 JSON → 근거 없는 답 → 확인 필요
    assert verify(_parse("답을 모르겠습니다"), ev)["status"] == "확인 필요"
    # 복합어에도 표준 용어와 금지 번역을 전달한다.
    terms = _glossary_lines("변경은?", [{"text": "plant-specific changes"}],
                            [{"en": "plant", "ko": "발전소", "common_mistranslation": "식물"}])
    assert terms == ["- plant = 발전소 (금지 번역: 식물)"], terms
    terms = _glossary_lines("주제는?", [{"doc_title": "Plant-specific changes", "text": "guidance"}],
                            [{"en": "plant-specific", "ko": "발전소별"}])
    assert terms == ["- plant-specific = 발전소별"], terms
    # 주제 질문은 같은 문서의 자기 설명을 쓰고, 다른 문서 소개와 혼동하지 않는다.
    from unittest.mock import patch
    subject_ev = [
        {"id": "a::1", "doc_id": "a", "doc_title": "A", "text": "This RG describes its own subject."},
        {"id": "a::2", "doc_id": "a", "doc_title": "A", "text": "Reference B provides different guidance."},
    ]
    with patch.object(llm, "generate", return_value='{"status":"판단할 수 없음"}') as gen:
        _ask("A가 다루는 주제는?", subject_ev, {})
        prompt = gen.call_args.args[0]
        assert "own subject" in prompt and "different guidance" not in prompt
        assert gen.call_args.kwargs["system"] == SYSTEM
    class FakeRetriever:
        def search(self, *args, **kwargs):
            return subject_ev
    bad = {"status": "답변", "answer": "a", "citations": [{"chunk_id": "a::1", "quote": "invented"}]}
    good = {"status": "답변", "answer": "a", "citations": [{"chunk_id": "a::1", "quote": "own subject"}]}
    with patch(__name__ + "._ask", side_effect=[bad, good]) as ask, \
            patch(__name__ + "._select_citations", return_value=good["citations"]):
        r = answer("질문", cfg={"test": True}, retriever=FakeRetriever())
        assert ask.call_count == 2 and r["status"] == "답변" and r["retry_dropped"], r
    with patch(__name__ + "._ask", return_value=bad) as ask, \
            patch(__name__ + "._select_citations", return_value=[]):
        r = answer("질문", cfg={"test": True}, retriever=FakeRetriever())
        assert ask.call_count == 2 and r["status"] == "확인 필요", r
    # 선택 ID를 원문으로 변환하므로 숫자·목록·조각 출처가 바뀌지 않는다.
    list_ev = [{"id": "a::3", "doc_id": "a", "text": "(1) three vertical tendons, (2) four gamma tendons."}]
    with patch.object(llm, "generate", return_value='{"sentence_ids":["S0"]}'):
        citations = _select_citations("수량은?", {"answer": "수직 3, 감마 4"}, list_ev, {})
        assert citations == [{"chunk_id": "a::3", "quote": list_ev[0]["text"]}]
    with patch.object(llm, "generate", return_value='{"sentence_ids":["S999"]}'):
        citations = _select_citations("수량은?", {"answer": "수량"}, list_ev, {})
        assert verify({"answer": "수량", "citations": citations}, list_ev)["status"] == "확인 필요"
    with patch(__name__ + "._ask", return_value={"status": "판단할 수 없음", "answer": "", "citations": []}), \
            patch(__name__ + "._select_citations") as select:
        r = answer("없는 수치", cfg={"test": True}, retriever=FakeRetriever())
        assert r["status"] == "판단할 수 없음"
        select.assert_not_called()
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
