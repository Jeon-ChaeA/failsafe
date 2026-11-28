#!/usr/bin/env python3
"""로컬 모델 측정. http://localhost:11434만 쓴다(외부 API 금지, D-005).

과제 7개:
- 영어 단락 한국어 요약 2개
- 단락 근거 한국어 질문 답 2개(영어 단락)
- 단락에 답이 없는 질문 1개("판단할 수 없음"이라고 하는지)
- 한국어 단락 근거 질문 1개(가동중 검사 고시 한국어 단락)
- 한영 교차 1개(한국어로 묻고 RG 1.90 영어 단락에서 답)

기록: 첫 토큰까지 시간, 초당 토큰, 메모리(ollama ps), 답 원문.
답 품질 판정은 하지 않는다(사람이 runs/bench-v2/를 읽고 판정).

영어 단락은 NRC 공개 기술문서(미국 정부 저작물, 저작권 없음),
한국어 단락은 원자력안전위원회고시(저작권법 제7조, 보호받지 못하는 저작물) 발췌다.

씀: python3 scripts/bench_models.py
"""
import json
import subprocess
import time
import urllib.request
from pathlib import Path

HOST = "http://localhost:11434"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs/bench-v2"
MODELS = ["qwen3:14b", "gemma3:12b", "exaone3.5:7.8b"]  # 미설치는 건너뛴다
ORIGIN = {"qwen3:14b": "중국", "gemma3:12b": "미국", "exaone3.5:7.8b": "한국"}

# NRC 공개 문서 발췌 (저작권 없음). 단락 경계·자간만 정리했다.
P1 = ("This regulatory guide describes methods that the U.S. Nuclear Regulatory "
      "Commission (NRC) considers acceptable for use in developing an appropriate "
      "inservice inspection (ISI) program for prestressed concrete containment "
      "structures with grouted tendons. The design requirements for the testing and "
      "inspection of reactor containments are described in the General Design Criteria.")
P2 = ("This regulatory guide (RG) describes an approach that is acceptable to the staff "
      "of the U.S. Nuclear Regulatory Commission (NRC) for developing risk-informed "
      "applications for a licensing basis change that considers engineering issues and "
      "applies risk insights. It provides general guidance concerning analysis of the "
      "risk associated with proposed changes to a plant's licensing basis.")
P3 = ("Regulatory requirements for the inservice inspection (ISI) of Class CC and Class "
      "MC containment structures are provided in 10 CFR 50.55a, Codes and Standards. "
      "Paragraph (g)(4), Inservice Inspection Requirements, applies to these structures.")

# 원자력안전위원회고시 제2026-14호(가동중 검사 고시) 제1조 발췌. 저작권법 제7조로 자유이용.
KP = ("제1조(목적) 이 규정은 「원자로시설 등의 기술기준에 관한 규칙」 제63조에 따른 시간의 "
      "경과에 따라 안전관련 설비의 성능이 저하 또는 재질이 취약화 되는 정도를 감시ㆍ평가하기 "
      "위하여 실시하는 가동중 검사에 필요한 사항을 규정함을 목적으로 한다.")

# (키, 종류, 소스 단락 라벨, 프롬프트)
TASKS = [
    ("T1-summary", "요약", "P1(RG 1.90)",
     f"다음 영어 단락을 한국어로 2~3문장으로 요약하라. 단락에 있는 내용만 쓴다.\n\n단락:\n{P1}"),
    ("T2-summary", "요약", "P2(RG 1.174)",
     f"다음 영어 단락을 한국어로 2~3문장으로 요약하라. 단락에 있는 내용만 쓴다.\n\n단락:\n{P2}"),
    ("T3-grounded", "근거질문", "P3(RG 1.90)",
     f"아래 단락만 근거로 한국어로 답하라. Class CC와 Class MC 격납구조물의 가동중검사(ISI) 요건은 "
     f"어느 규정에 규정되어 있는가? 단락에 없으면 '판단할 수 없음'이라고 하라.\n\n단락:\n{P3}"),
    ("T4-grounded", "근거질문", "P1(RG 1.90)",
     f"아래 단락만 근거로 한국어로 답하라. 이 지침이 가동중검사 프로그램을 다루는 격납구조물의 종류는 "
     f"무엇인가? 단락에 없으면 '판단할 수 없음'이라고 하라.\n\n단락:\n{P1}"),
    ("T5-unanswerable", "답없음", "P2(RG 1.174)",
     f"아래 단락만 근거로 한국어로 답하라. 이 지침이 정한 텐던(tendon) 검사 주기는 몇 년인가? "
     f"단락에 없으면 '판단할 수 없음'이라고 하라.\n\n단락:\n{P2}"),
    ("T6-ko-grounded", "한국어근거질문", "KP(가동중 검사 고시 제1조)",
     f"아래 한국어 단락만 근거로 답하라. 이 규정(고시)은 어느 규칙 제몇 조에 따른 것인가? "
     f"단락에 없으면 '판단할 수 없음'이라고 하라.\n\n단락:\n{KP}"),
    ("T7-crosslingual", "한영교차", "P1(RG 1.90, 영어)",
     f"아래 영어 단락만 근거로 **한국어로** 답하라. 원자로 격납건물의 시험 및 검사에 대한 설계 "
     f"요건은 무엇에 기술되어 있는가? 단락에 없으면 '판단할 수 없음'이라고 하라.\n\n단락:\n{P1}"),
]


def installed():
    out = subprocess.run(["ollama", "list"], capture_output=True, text=True).stdout
    return {line.split()[0] for line in out.splitlines()[1:] if line.strip()}


def generate(model, prompt, think=None):
    payload = {"model": model, "prompt": prompt, "stream": False,
               "options": {"temperature": 0}}
    if think is not None:
        payload["think"] = think  # 생각 모드 끄기/켜기 (qwen3 등)
    body = json.dumps(payload).encode()
    req = urllib.request.Request(f"{HOST}/api/generate", data=body,
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=600) as r:
        d = json.loads(r.read())
    wall = time.time() - t0
    ns = 1e9
    ttft = (d.get("load_duration", 0) + d.get("prompt_eval_duration", 0)) / ns
    eval_ct, eval_dur = d.get("eval_count", 0), d.get("eval_duration", 0)
    tps = eval_ct / (eval_dur / ns) if eval_dur else 0
    return {
        "answer": d.get("response", "").strip(),
        "ttft_s": round(ttft, 3),
        "tok_per_s": round(tps, 1),
        "eval_count": eval_ct,
        "wall_s": round(wall, 2),
    }


def mem(model):
    out = subprocess.run(["ollama", "ps"], capture_output=True, text=True).stdout
    for line in out.splitlines()[1:]:
        if line.startswith(model):
            # NAME ID SIZE PROCESSOR ... -> SIZE는 3,4번째 토큰("7.6 GB")
            parts = line.split()
            return f"{parts[2]} {parts[3]}"
    return "?"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    have = installed()
    results = {}
    for model in MODELS:
        if model not in have:
            print(f"건너뜀(미설치): {model}")
            results[model] = {"installed": False}
            continue
        print(f"\n== {model} ({ORIGIN[model]}) ==")
        generate(model, "준비")  # 워밍업(로드 시간 제외)
        m = mem(model)
        rows = []
        for key, kind, src, prompt in TASKS:
            r = generate(model, prompt)
            r.update(task=key, kind=kind, source=src)
            rows.append(r)
            (OUT / f"{model.replace(':', '_')}__{key}.txt").write_text(
                f"# model: {model} ({ORIGIN[model]})\n# task: {key} / {kind} / src {src}\n"
                f"# ttft={r['ttft_s']}s tok/s={r['tok_per_s']} eval={r['eval_count']} wall={r['wall_s']}s\n"
                f"# 품질 판정: (사람이 채움)\n\n--- prompt ---\n{prompt}\n\n--- answer ---\n{r['answer']}\n")
            print(f"  {key:16} ttft={r['ttft_s']:>5}s  {r['tok_per_s']:>5} tok/s  "
                  f"eval={r['eval_count']:>4}")
        results[model] = {"installed": True, "origin": ORIGIN[model], "memory": m, "tasks": rows}

    (OUT / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n")
    print(f"\n저장: {OUT}/  (results.json + 과제별 .txt)")
    # 요약표
    print("\n모델 | 원산지 | 메모리 | 평균 tok/s | 평균 ttft")
    for model, r in results.items():
        if not r.get("installed"):
            print(f"{model} | {ORIGIN[model]} | 미설치 | - | -")
            continue
        ts = r["tasks"]
        avg_tps = round(sum(t["tok_per_s"] for t in ts) / len(ts), 1)
        avg_ttft = round(sum(t["ttft_s"] for t in ts) / len(ts), 2)
        print(f"{model} | {r['origin']} | {r['memory']} | {avg_tps} | {avg_ttft}s")


if __name__ == "__main__":
    main()
