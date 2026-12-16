#!/usr/bin/env python3
"""하이브리드 검색: BM25 + bge-m3 벡터(Qdrant 로컬·디스크) → bge-reranker-v2-m3 재정렬 → top-k.

- 후보 = BM25 상위 20 ∪ 벡터 상위 20 ∪ 참조 따라가기. 점수 융합은 안 한다 — 리랭커가 최종 순위를 정한다.
- 한국어 질문이면 data/glossary.json으로 영어 용어를 덧붙여 검색한다(한영 교차).
- 참조 따라가기: 근거 조각이 코퍼스의 다른 문서를 인용하면 그 문서 조각도 후보에 넣되,
  판본이 다른 쌍(research/findings.md 발견 1)이면 "판본 불일치" 표시를 붙인다.

실행 경로는 로컬만 쓴다 (D-005): 임베딩은 로컬 Ollama, 리랭커는 로컬 파이썬.

씀:
  python3 -m failsafe.retrieve --index           # Qdrant 색인 (재청킹 후 한 번)
  python3 -m failsafe.retrieve "질문"            # 검색
  python3 -m failsafe.retrieve --check           # 자가검증
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

from . import llm

ROOT = Path(__file__).resolve().parent.parent
CHUNKS = ROOT / "data" / "chunks.jsonl"
GLOSSARY = ROOT / "data" / "glossary.json"
QDRANT_PATH = ROOT / "qdrant_storage"   # 디스크 저장, .gitignore
COLLECTION = "chunks_bgem3"

# 코퍼스 문서 인용 → doc_id. 참조 따라가기용(research/findings.md, eval cross-ref 문항 기준).
REF_PATTERNS = [
    (re.compile(r"(?:RG|규제지침|Regulatory Guide)\s*1\.90"), "nrc-rg-1.90-r2"),
    (re.compile(r"(?:RG|Regulatory Guide)\s*1\.174"), "nrc-rg-1.174-r3"),
    (re.compile(r"(?:RG|Regulatory Guide)\s*1\.200"), "nrc-rg-1.200-r3"),
    (re.compile(r"(?:RG|Regulatory Guide)\s*1\.28"), "nrc-rg-1.28-r6"),
    (re.compile(r"NUREG[-\s]?1855"), "nrc-nureg-1855-r1"),
    (re.compile(r"기술기준에? 관한 규칙|기술기준\s*규칙"), "kr-nssc-rule-37"),
]
# 판본 불일치 쌍 (출발 doc, 도착 doc). findings.md 발견 1: 인용 당시 판본이 코퍼스 판본과 다름.
VERSION_MISMATCH = {
    ("nrc-rg-1.174-r3", "nrc-rg-1.200-r3"),   # RG 1.174 → RG 1.200
    ("nrc-nureg-1855-r1", "nrc-rg-1.174-r3"),  # NUREG-1855 → RG 1.174 (Figure 7-4)
}

_TOKEN = re.compile(r"[a-z0-9]+|[가-힣]+")


def _tokenize(text):
    return _TOKEN.findall(text.lower())


def _ctx(c):
    """조각에 문서 문맥(제목·절 제목)을 붙인다. 임베딩·리랭킹에 함께 쓴다.
    "RG 1.200이 다루는 주제" 같은 질문은 본문이 아니라 문서명·주제로 맞춰야 하고,
    "NUREG-1855가 다루는 주제"가 같은 주제의 다른 문서(RG 1.174 등)로 새는 문서 혼동도 막는다."""
    return f"{c['doc_title']} — {c.get('section_title') or ''}\n{c['text']}"


def load_chunks():
    chunks = [json.loads(l) for l in CHUNKS.read_text(encoding="utf-8").splitlines() if l.strip()]
    return chunks


def embed(texts, cfg):
    """로컬 Ollama bge-m3 임베딩. [[float]] 반환."""
    llm.check_local(cfg["host"])  # D-005
    model = cfg["embedding"]["model"]
    body = json.dumps({"model": model, "input": texts}).encode()
    req = urllib.request.Request(cfg["host"].rstrip("/") + "/api/embed", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())["embeddings"]


# ---------- 용어 사전 한영 교차 ----------

_HANGUL = re.compile(r"[가-힣]")


def _load_glossary():
    return json.loads(GLOSSARY.read_text(encoding="utf-8"))


def augment(query, glossary):
    """한국어 질문이면 사전의 ko 표기가 든 항목의 en 용어를 덧붙인다(한영 교차 검색용)."""
    if not _HANGUL.search(query):
        return query
    extra = [g["en"] for g in glossary if g.get("ko") and g["ko"] in query]
    return query + (" " + " ".join(extra) if extra else "")


# ---------- 색인 ----------

def _client():
    from qdrant_client import QdrantClient
    return QdrantClient(path=str(QDRANT_PATH))


def ensure_index(cfg=None, force=False):
    """Qdrant 컬렉션이 없거나 조각 수가 안 맞으면 다시 만든다."""
    from qdrant_client.models import Distance, VectorParams, PointStruct
    cfg = cfg or llm.load_config()
    chunks = load_chunks()
    client = _client()
    have = {c.name for c in client.get_collections().collections}
    if not force and COLLECTION in have and client.count(COLLECTION).count == len(chunks):
        return client, chunks
    if COLLECTION in have:
        client.delete_collection(COLLECTION)
    dim = len(embed(["probe"], cfg)[0])
    client.create_collection(COLLECTION, VectorParams(size=dim, distance=Distance.COSINE))
    B = 64
    for i in range(0, len(chunks), B):
        batch = chunks[i:i + B]
        vecs = embed([_ctx(c) for c in batch], cfg)  # 문서 문맥을 함께 임베딩
        client.upsert(COLLECTION, [
            PointStruct(id=i + j, vector=v,
                        payload={"cid": c["id"], "doc_id": c["doc_id"]})
            for j, (c, v) in enumerate(zip(batch, vecs))
        ])
        print(f"  색인 {min(i + B, len(chunks))}/{len(chunks)}")
    return client, chunks


# ---------- 리랭커 (로컬 파이썬) ----------

_RERANKER = None


def _reranker(cfg):
    global _RERANKER
    if _RERANKER is None:
        from sentence_transformers import CrossEncoder
        _RERANKER = CrossEncoder(cfg["reranker"]["model"])  # 첫 호출 시 모델 내려받아 로컬 캐시
    return _RERANKER


# ---------- 검색 ----------

class Retriever:
    def __init__(self, cfg=None):
        self.cfg = cfg or llm.load_config()
        self.client, self.chunks = ensure_index(self.cfg)
        self.by_id = {c["id"]: c for c in self.chunks}
        self.glossary = _load_glossary()
        from rank_bm25 import BM25Okapi
        self.bm25 = BM25Okapi([_tokenize(c["text"]) for c in self.chunks])

    def _bm25_top(self, aug, n):
        scores = self.bm25.get_scores(_tokenize(aug))
        idx = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:n]
        return [self.chunks[i]["id"] for i in idx if scores[i] > 0]

    def _vec_top(self, aug, n, doc_id=None):
        from qdrant_client.models import Filter, FieldCondition, MatchValue
        qv = embed([aug], self.cfg)[0]
        flt = Filter(must=[FieldCondition(key="doc_id", match=MatchValue(value=doc_id))]) if doc_id else None
        hits = self.client.query_points(COLLECTION, query=qv, limit=n, query_filter=flt).points
        return [h.payload["cid"] for h in hits]

    def search(self, query, k=5, pool=20, follow_refs=True):
        aug = augment(query, self.glossary)
        # "X가 다루는 주제/종류"처럼 문서 자체를 묻는 질문은 답이 그 문서 안에만 있다.
        # 이때만 그 문서를 top-k에서 우선해 다른 문서 잡음을 뺀다(dev-12 교차문서 잡음).
        # 문서를 '언급'만 하고 다른 문서를 묻는 질문(dev-05/07/09 등)은 "다루-"가 없어 안 걸린다.
        # ponytail: "다루" 한국어 부분문자열 트리거뿐 — "범위는?"·"What does X cover?" 등엔
        #   안 걸린다. dev엔 충분. holdout/일반 질문에서 새면 트리거 용어를 넓히거나 의도 분류기로.
        about_docs = ({doc for pat, doc in REF_PATTERNS if pat.search(query)}
                      if "다루" in query else set())
        # 후보 모으기: BM25 ∪ 벡터
        cand = {}  # cid -> {"via_ref": src|None, "version_mismatch": bool}
        for cid in self._bm25_top(aug, pool) + self._vec_top(aug, pool):
            cand.setdefault(cid, {"via_ref": None, "version_mismatch": False})
        # doc 스코핑: 질문이 코퍼스 문서를 특정하면(RG 1.200 등) 그 문서 조각을 보강한다.
        # "NUREG-1855가 다루는 주제"가 같은 주제의 다른 문서를 끌어오는 문서 혼동을 줄인다.
        for pat, doc_id in REF_PATTERNS:
            if pat.search(query):
                for cid in self._vec_top(aug, 12, doc_id=doc_id):
                    cand.setdefault(cid, {"via_ref": None, "version_mismatch": False})
        # 참조 따라가기: 후보 조각이 인용한 다른 문서의 조각을 후보에 추가
        if follow_refs:
            for cid in list(cand):
                c = self.by_id[cid]
                for pat, tgt in REF_PATTERNS:
                    if tgt == c["doc_id"] or not pat.search(c["text"]):
                        continue
                    mism = (c["doc_id"], tgt) in VERSION_MISMATCH
                    for tcid in self._vec_top(aug, 5, doc_id=tgt):
                        if tcid not in cand:
                            cand[tcid] = {"via_ref": cid, "version_mismatch": mism}
        if not cand:
            return []
        # 리랭킹(원 질문 기준, bge-reranker는 한영 교차 지원) → top-k
        ids = list(cand)
        ce = _reranker(self.cfg)
        scores = ce.predict([[query, _ctx(self.by_id[i])] for i in ids])
        # about_docs가 있으면 그 문서 조각을 먼저, 그 안에서 리랭커 점수순. 없으면 점수순뿐.
        pr = lambda j: 1 if self.by_id[ids[j]]["doc_id"] in about_docs else 0
        order = sorted(range(len(ids)), key=lambda j: (pr(j), scores[j]), reverse=True)[:k]
        out = []
        for j in order:
            c = self.by_id[ids[j]]
            out.append({**c, "score": float(scores[j]), **cand[ids[j]]})
        return out


def _fmt(r):
    tag = " [판본 불일치]" if r["version_mismatch"] else ""
    ref = f" (←{r['via_ref']})" if r["via_ref"] else ""
    return f"{r['score']:+.2f} {r['id']}{ref}{tag}  {r['section_title'] or ''} | {r['text'][:80]}"


def _check():
    r = Retriever()
    # 쉬운 ko-grounded: 근거가 top-5에 들어야 한다.
    res = r.search("가동중 검사 고시의 목적은 무엇인가?", k=5)
    ids = [x["id"] for x in res]
    assert "kr-nssc-notice-2026-14::p1::002" in ids, ids
    # cross-ref: 고시가 준용하는 RG 1.90 조각이 참조 따라가기로 들어오는지.
    res2 = r.search("가동중 검사 고시는 격납건물 텐돈 검사에 미국의 어느 규제지침을 준용하는가?", k=5)
    assert any(x["doc_id"] == "nrc-rg-1.90-r2" for x in res2), [x["id"] for x in res2]
    # about 스코핑: "RG 1.200이 다루는 주제" → top-5가 전부 그 문서여야 한다(교차문서 잡음 제거).
    res3 = r.search("RG 1.200이 다루는 주제는 무엇인가?", k=5)
    assert all(x["doc_id"] == "nrc-rg-1.200-r3" for x in res3), [x["id"] for x in res3]
    print("자가검증 통과: ko-grounded 재현 + cross-ref 참조 따라가기 + about 스코핑")
    for x in res2:
        print("   ", _fmt(x))


def main():
    if "--check" in sys.argv:
        _check(); return
    if "--index" in sys.argv:
        ensure_index(force="--force" in sys.argv)
        print("색인 완료:", QDRANT_PATH); return
    q = next((a for a in sys.argv[1:] if not a.startswith("-")), None)
    if not q:
        print("씀: python3 -m failsafe.retrieve \"질문\"  |  --index  |  --check"); return
    for r in Retriever().search(q, k=5):
        print(_fmt(r))


if __name__ == "__main__":
    main()
