#!/usr/bin/env python3
"""문서 조항 분할. data/raw의 PDF 7개를 조항·절 단위로 나눠 data/chunks.jsonl로.

Docling이 있으면 쓰고, 없으면 내장 stdlib 추출기를 쓴다(현재 장비엔 Docling 미설치라
내장 추출기로 돈다). 내장 추출기는 폰트 인식 PDF 텍스트 추출이다:
- 간접 객체·압축 객체 스트림(ObjStm)을 풀고 /Catalog→/Pages→/Kids로 페이지 순서를 얻는다.
- 폰트별 /ToUnicode CMap으로 글리프→유니코드(Type0=2바이트, 단순폰트=1바이트).
- 위치 이동 연산자에서 줄바꿈을 넣어 단락 경계를 복원한다.

조각마다: id, doc_id, doc_title, page, section_no, section_title, lang, text.

data/chunks.jsonl은 문서 원문을 담으므로 레포에 올리지 않는다(.gitignore, data-policy).
통계만 research/chunking.md에 남긴다.

씀: python3 scripts/parse_docs.py
"""
import json
import re
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw"
OUT = ROOT / "data/chunks.jsonl"
STATS = ROOT / "research/chunking.md"


# ---------- PDF 추출기 (stdlib) ----------

def _objects(data):
    objs = {}
    for m in re.finditer(rb'(\d+)\s+\d+\s+obj\b(.*?)\bendobj', data, re.S):
        num = int(m.group(1)); body = m.group(2)
        sm = re.search(rb'stream\r?\n(.*?)\r?\nendstream', body, re.S)
        if sm:
            raw = sm.group(1)
            if b'/FlateDecode' in body[:sm.start()]:
                try:
                    raw = zlib.decompress(raw)
                except zlib.error:
                    try:
                        raw = zlib.decompress(raw[:-1])
                    except zlib.error:
                        raw = b''
            objs[num] = (body[:sm.start()], raw)
        else:
            objs[num] = (body, None)
    _expand_objstm(objs)
    return objs


def _expand_objstm(objs):
    for _num, (h, s) in list(objs.items()):
        if b'/ObjStm' not in h or not s:
            continue
        N = int(re.search(rb'/N\s+(\d+)', h).group(1))
        First = int(re.search(rb'/First\s+(\d+)', h).group(1))
        nums = list(map(int, re.findall(rb'\d+', s[:First])))[:2 * N]
        pairs = [(nums[k], nums[k + 1]) for k in range(0, 2 * N, 2)]
        for idx, (onum, off) in enumerate(pairs):
            start = First + off
            end = First + pairs[idx + 1][1] if idx + 1 < len(pairs) else len(s)
            if onum not in objs:
                objs[onum] = (s[start:end], None)


def _ref(s):
    m = re.search(rb'(\d+)\s+\d+\s+R', s)
    return int(m.group(1)) if m else None


def _page_order(objs):
    cat = next((n for n, (h, _) in objs.items() if b'/Catalog' in h), None)
    root = None
    if cat:
        pm = re.search(rb'/Pages\s+(\d+\s+\d+\s+R)', objs[cat][0])
        if pm:
            root = _ref(pm.group(1))
    order = []

    def walk(n, seen):
        if n in seen or n not in objs:
            return
        seen.add(n)
        h = objs[n][0]
        if b'/Pages' in h and b'/Kids' in h:
            kids = re.search(rb'/Kids\s*\[(.*?)\]', h, re.S).group(1)
            for km in re.finditer(rb'(\d+)\s+\d+\s+R', kids):
                walk(int(km.group(1)), seen)
        else:
            order.append(n)

    if root:
        walk(root, set())
    if not order:
        order = [n for n, (h, _) in objs.items() if re.search(rb'/Type\s*/Page\b', h)]
    return order


def _pad(h):
    return ('0' + h) if len(h) % 2 else h


def _build_cmap(stream):
    cmap, width = {}, 2
    for blk in re.findall(rb'beginbfchar(.*?)endbfchar', stream, re.S):
        for src, dst in re.findall(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            if len(src) <= 2:
                width = 1
            cmap[int(src, 16)] = bytes.fromhex(_pad(dst.decode())).decode('utf-16-be', 'ignore')
    for blk in re.findall(rb'beginbfrange(.*?)endbfrange', stream, re.S):
        for lo, hi, dst in re.findall(rb'<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>', blk):
            if len(lo) <= 2:
                width = 1
            a, b2, base = int(lo, 16), int(hi, 16), int(dst, 16)
            for k in range(b2 - a + 1):
                cmap[a + k] = chr(base + k)
    return cmap, width


def _page_fonts(objs, page_header):
    res = page_header
    rm = re.search(rb'/Resources\s+(\d+\s+\d+\s+R)', page_header)
    if rm:
        res = objs[_ref(rm.group(1))][0]
    fm = re.search(rb'/Font\s*(<<.*?>>|\d+\s+\d+\s+R)', res, re.S)
    if not fm:
        return {}
    fb = fm.group(1)
    fontdict = fb if fb.startswith(b'<<') else objs[_ref(fb)][0]
    fonts = {}
    for name, fref in re.findall(rb'/([A-Za-z0-9_+\-.,]+)\s+(\d+)\s+\d+\s+R', fontdict):
        fobj = objs.get(int(fref))
        if not fobj:
            continue
        fh = fobj[0]
        is_type0 = b'/Type0' in fh
        tu = re.search(rb'/ToUnicode\s+(\d+)\s+\d+\s+R', fh)
        if tu and objs.get(int(tu.group(1))) and objs[int(tu.group(1))][1]:
            cmap, w = _build_cmap(objs[int(tu.group(1))][1])
        else:
            cmap, w = {}, 2 if is_type0 else 1
        if is_type0:
            w = 2
        fonts['/' + name.decode()] = (cmap, w)
    return fonts


def _decode(raw, font):
    if not font:
        return ''
    cmap, w = font
    out = []
    if w == 2:
        for i in range(0, len(raw) - 1, 2):
            out.append(cmap.get((raw[i] << 8) | raw[i + 1], ''))
    else:
        for b in raw:
            out.append(cmap.get(b, chr(b) if 32 <= b < 127 else ''))
    return ''.join(out)


_ESC = {0x6e: 0x0a, 0x72: 0x0d, 0x74: 0x09, 0x62: 0x08, 0x66: 0x0c,
        0x28: 0x28, 0x29: 0x29, 0x5c: 0x5c}


def _lit(s, i):
    i += 1; depth = 1; buf = bytearray(); n = len(s)
    while i < n and depth > 0:
        ch = s[i]
        if ch == 0x5c:
            nx = s[i + 1]
            if nx in _ESC:
                buf.append(_ESC[nx]); i += 2
            elif 0x30 <= nx <= 0x37:
                j = i + 1; o = b''
                while j < n and len(o) < 3 and 0x30 <= s[j] <= 0x37:
                    o += bytes([s[j]]); j += 1
                buf.append(int(o, 8) & 0xff); i = j
            elif nx in (0x0a, 0x0d):
                i += 2
            else:
                buf.append(nx); i += 2
        elif ch == 0x28:
            depth += 1; buf.append(ch); i += 1
        elif ch == 0x29:
            depth -= 1
            if depth > 0:
                buf.append(ch)
            i += 1
        else:
            buf.append(ch); i += 1
    return bytes(buf), i


def _page_text(content, fonts):
    out = []; i = 0; n = len(content); cur = None; pending = []
    while i < n:
        c = content[i]
        if c == 0x28:
            raw, i = _lit(content, i); pending.append(('s', raw)); continue
        if c == 0x3c and i + 1 < n and content[i + 1] != 0x3c:
            j = content.find(b'>', i)
            if j < 0:
                i += 1; continue
            hx = re.sub(rb'[^0-9A-Fa-f]', b'', content[i + 1:j]).decode()
            if len(hx) % 2:
                hx += '0'
            if hx:
                pending.append(('s', bytes.fromhex(hx)))
            i = j + 1; continue
        if c == 0x2f:
            j = i + 1
            while j < n and content[j] not in b' \t\r\n/[]<>()':
                j += 1
            pending.append(('n', content[i:j])); i = j; continue
        if c in (0x5b, 0x5d):
            pending.append(('o', bytes([c]))); i += 1; continue
        if (0x41 <= c <= 0x5a) or (0x61 <= c <= 0x7a) or c in (0x27, 0x22):
            j = i
            while j < n and ((0x41 <= content[j] <= 0x5a) or (0x61 <= content[j] <= 0x7a) or content[j] in b"*01'\""):
                j += 1
            op = content[i:j]; i = j
            if op == b'Tf':
                for t, v in reversed(pending):
                    if t == 'n':
                        cur = fonts.get('/' + v[1:].decode('latin-1')); break
            elif op in (b'Tj', b"'", b'"'):
                if op != b'Tj':
                    out.append('\n')
                for t, v in reversed(pending):
                    if t == 's':
                        out.append(_decode(v, cur)); break
            elif op == b'TJ':
                seq = []
                for t, v in reversed(pending):
                    if t == 'o' and v == b'[':
                        break
                    if t == 's':
                        seq.append(v)
                for v in reversed(seq):
                    out.append(_decode(v, cur))
            elif op in (b'Td', b'TD', b'T*'):
                out.append('\n')
            pending = []; continue
        i += 1
    return ''.join(out)


def pdf_pages(path):
    """[(page_no, text)]. page_no는 1부터."""
    objs = _objects(Path(path).read_bytes())
    res = []
    for idx, pn in enumerate(_page_order(objs), 1):
        h = objs[pn][0]
        cm = re.search(rb'/Contents\s+(\d+)\s+\d+\s+R', h) or re.search(rb'/Contents\s*\[(.*?)\]', h, re.S)
        content = b''
        if cm:
            g = cm.group(1)
            refs = [int(x) for x in re.findall(rb'(\d+)\s+\d+\s+R', g)]
            if not refs and g.strip().isdigit():
                refs = [int(g.strip())]
            for r in refs:
                st = objs.get(r)
                if st and st[1]:
                    content += st[1] + b'\n'
        res.append((idx, _page_text(content, _page_fonts(objs, h))))
    return res


# ---------- 청킹 ----------

def _clean(t):
    return re.sub(r'[ \t]*\n[ \t]*', '\n', re.sub(r'[ \t]+', ' ', t)).strip()


# 한국 법령: 한 줄짜리 반복 머리말/꼬리말 제거
_KR_NOISE = re.compile(r'^법제처\s+\d+\s+국가법령정보센터\s*$', re.M)

# 조문 제목만 경계로. 줄 시작 + 제N조(제목). 본문 속 상호참조(제63조에 따른 …)는 괄호가 없어 제외된다.
_KR_BOUND = re.compile(r'(?m)^\s*(제\d+조(?:의\d+)?)\(([^)]{1,40})\)')


def chunk_korean(doc_id, title, pages):
    # 쪽 경계를 표시하며 전체 텍스트를 잇는다.
    marks = []  # (offset, page)
    buf = []
    pos = 0
    for pn, raw in pages:
        txt = _KR_NOISE.sub('', raw)
        buf.append(txt)
        marks.append((pos, pn))
        pos += len(txt) + 1
    full = '\n'.join(buf)

    def page_at(off):
        p = 1
        for o, pn in marks:
            if o <= off:
                p = pn
            else:
                break
        return p

    bounds = [(m.start(), m.group(1), (m.group(2) or '').strip()) for m in _KR_BOUND.finditer(full)]
    chunks = []
    if not bounds:
        return chunks
    # 첫 조 앞 머리말
    head = _clean(full[:bounds[0][0]])
    if len(head) > 30:
        chunks.append((None, '머리말', 1, head, 'body'))
    for i, (start, sec, sectitle) in enumerate(bounds):
        end = bounds[i + 1][0] if i + 1 < len(bounds) else len(full)
        body = _clean(full[start:end])
        if len(body) < 10:
            continue
        chunks.append((sec, sectitle, page_at(start), body, 'body'))
    return chunks


# NRC 영어: 절 제목 감지(A. Introduction / 1.2 ...)
_EN_HEAD = re.compile(r'^\s*([A-Z]\.|\d+(?:\.\d+)*\.?)\s+([A-Z][A-Za-z][^\n]{1,58})\s*$')
_SENT = re.compile(r'(?<=[.;:])\s+')

# 3b 수정: 분할 오류를 줄인다(research/chunking.md "알려진 문제").
# (B) 참조성 줄은 절 제목으로 잡지 않는다: "10 CFR", "NUREG", "RG 1.", "ASME", "CSA" 시작.
_REF_LINE = re.compile(r'(?i)^\s*(?:o\s+)?(?:10\s*CFR|NUREG|RG\s*1\.|ASME|CSA)\b')
# (A) 목차·그림 목록·표 목록: 점선 리더(....)가 반복되는 조각.
# (참고문헌 구역 제외는 안 한다: NUREG-1855는 References가 챕터마다 반복돼
#  "문서 끝 한 번" 전제가 깨지고 본문 근거까지 지워진다. research/chunking.md 메모 참고.)
_TOC_LEADER = re.compile(r'\.{5,}')


def _is_toc(seg):
    """점선 리더가 2번 이상이면 목차/그림목록/표목록으로 본다(본문 산문엔 없다)."""
    return len(_TOC_LEADER.findall(seg)) >= 2


def _split_len(text, target=800):
    parts = _SENT.split(text)
    chunks, cur = [], ''
    for p in parts:
        if cur and len(cur) + len(p) > target:
            chunks.append(cur.strip()); cur = ''
        cur += (' ' if cur else '') + p
    if cur.strip():
        chunks.append(cur.strip())
    return chunks


def chunk_english(doc_id, title, pages):
    chunks = []  # (sec, sectitle, page, text, kind)  kind: body | toc
    cur_sec, cur_title = None, None
    for pn, raw in pages:
        raw = _clean(raw)
        for line in raw.split('\n'):
            hm = _EN_HEAD.match(line)
            if hm and len(line) < 64 and not _REF_LINE.match(line):  # (B) 참조성 줄은 제목 아님
                cur_sec = hm.group(1).rstrip('.')
                cur_title = hm.group(2).strip()
        flat = re.sub(r'\s+', ' ', raw).strip()
        if len(flat) < 60:
            continue
        for seg in _split_len(flat):
            if len(seg) < 40:
                continue
            kind = 'toc' if _is_toc(seg) else 'body'  # (A) 점선 목차/그림·표 목록 제외
            chunks.append((cur_sec, cur_title, pn, seg, kind))
    return chunks


def _emit(doc_id, title, lang, n_pages, chunks):
    """조각 목록 -> (records, 통계). id 안정화의 핵심:
    seq는 원본 순서로 매기고 제외 조각(toc)도 번호를 "소비"만 한다. 그래서 본문 경계가
    그대로인 구역의 본문 조각 id는 재청킹 후에도 변하지 않는다."""
    records, kept_len, excl = [], [], {"toc": 0, "refs": 0}
    seq = 0
    for sec, sectitle, page, text, kind in chunks:
        seq += 1
        if kind != "body":
            excl[kind] = excl.get(kind, 0) + 1
            continue
        kept_len.append(len(text))
        records.append({
            "id": f"{doc_id}::p{page}::{seq:03d}",
            "doc_id": doc_id, "doc_title": title, "page": page,
            "section_no": sec, "section_title": sectitle or None,
            "lang": lang, "text": text,
        })
    stats = {"lang": lang, "pages": n_pages, "chunks": len(kept_len),
             "excluded": excl, "candidates": len(chunks),
             "avg_len": round(sum(kept_len) / len(kept_len)) if kept_len else 0,
             "title": title}
    return records, stats


def main():
    sources = {s["id"]: s for s in json.loads((ROOT / "data/sources.json").read_text())}
    records = []
    per_doc = {}
    for pdf in sorted(RAW.glob("*.pdf")):
        doc_id = pdf.stem
        src = sources.get(doc_id, {})
        title = src.get("title", doc_id)
        lang = src.get("language", "en")
        pages = pdf_pages(pdf)
        chunker = chunk_korean if lang == "ko" else chunk_english
        chunks = chunker(doc_id, title, pages)
        recs, per_doc[doc_id] = _emit(doc_id, title, lang, len(pages), chunks)
        records.extend(recs)

    with OUT.open("w") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    _write_stats(per_doc, len(records))
    print(f"조각 {len(records)}개 -> {OUT} (레포 미포함)")
    for d, s in per_doc.items():
        print(f"  {d:22} {s['lang']}  pages={s['pages']:>3}  chunks={s['chunks']:>3}  avg_len={s['avg_len']}")


def _write_stats(per_doc, total):
    tot_toc = sum(s["excluded"].get("toc", 0) for s in per_doc.values())
    tot_cand = sum(s["candidates"] for s in per_doc.values())
    lines = ["# 조항 분할 통계", "",
             "`scripts/parse_docs.py`가 `data/raw`의 PDF를 조항·절 단위로 나눈 결과다. "
             "`data/chunks.jsonl`은 문서 원문을 담아 레포에 올리지 않는다([데이터 원칙](../docs/data-policy.md)). "
             "여기엔 통계만 남긴다.", "",
             "- 추출: Docling 미설치로 내장 stdlib 추출기 사용(폰트 인식 PDF 텍스트 추출, 쪽 번호 보존).",
             "- 한국어 문서: `제N조` 조항 단위. 영어(NRC) 문서: 절 제목을 잇고 ~800자 문장 경계로 자른 절 단위.",
             "", f"- 생성일: 2026-12-07", f"- 본문 조각: **{total}개** "
             f"(후보 {tot_cand}개 중 목차·그림/표 목록 {tot_toc}개 제외)", "",
             "| 문서 | 언어 | 쪽 | 본문 조각 | 목차 제외 | 평균 길이(자) |",
             "|---|---|---|---|---|---|"]
    for d, s in per_doc.items():
        e = s["excluded"]
        lines.append(f"| {d} | {s['lang']} | {s['pages']} | {s['chunks']} | "
                     f"{e.get('toc', 0)} | {s['avg_len']} |")
    lines += ["", "## 3b 수정 반영 (2026-12-07)", "",
              "평가셋 검토([eval/review.md](../eval/review.md))에서 드러난 분할 문제를 고쳤다. "
              "본문이 아닌 부분이 본문 조각으로 잡히던 문제다.",
              "",
              "- **(A) 목차·그림/표 목록 제외**: 점선 리더(`.....`)가 반복되는 조각을 `toc`로 보고 본문에서 뺀다. "
              "`nrc-nureg-1855-r1::p13::030`류(목록 한 줄)가 사라진다.",
              "- **(B) 절 제목 오탐 수정**: `10 CFR`·`NUREG`·`RG 1.`·`ASME`·`CSA`로 시작하는 참조성 줄은 "
              "`section_title`로 잡지 않는다. RG 1.28·RG 1.200 p2의 `CFR ...` 오탐 제목이 없어진다.",
              "- **참고문헌(References) 구역 제외는 하지 않는다**: NUREG-1855는 References가 챕터마다 반복돼 "
              "\"문서 끝에 한 번\" 전제가 깨진다. 처음 시도에서 첫 References 이후 본문 전체(p127 근거 포함)가 "
              "지워져, 근거 id 무결성을 위해 뺐다. 참고문헌 구분은 Docling 도입 때 구역 정보로 다시 본다.",
              "",
              "**id 안정화**: 제외해도 `seq`는 원본 순서로 매기고 제외 조각도 번호를 소비만 한다. "
              "그래서 본문 경계가 그대로인 구역의 본문 조각 id는 재청킹 뒤에도 변하지 않는다. "
              "평가셋 근거 id는 `data/chunks.baseline.jsonl`과 대조해 검증한다.",
              "",
              "## 메모", "",
              "- 영어 절 제목 감지는 줄 단위 정규식(`A. Introduction`, `1.2 ...`)이라 완벽하지 않다. "
              "제목을 못 찾은 조각은 `section_title`이 비고, 직전 절 제목을 잇는다. 검색·인용에서 쪽 번호로 보완한다.",
              "- Docling을 설치하면 표·쪽 경계가 더 정확해진다. 그때 재생성한다."]
    STATS.write_text("\n".join(lines) + "\n")


def _selfcheck():
    """PDF 없이 도는 분할 로직 자가검증. 씀: python3 scripts/parse_docs.py --check"""
    # (B) 참조성 줄은 제목이 아니고, 평범한 절 제목은 통과한다.
    assert _REF_LINE.match("o 10 CFR 52.157(f)(17) requires ...")
    assert _REF_LINE.match("10 CFR Part 50 Appendix B")
    assert _REF_LINE.match("NUREG-0800, Standard Review Plan")
    assert _REF_LINE.match("RG 1.200, Rev. 3")
    assert not _REF_LINE.match("B. Discussion")
    assert not _REF_LINE.match("1.2 Scope and Applicability")
    # (A) 점선 목차/목록은 toc, 산문은 아니다.
    assert _is_toc("Figure 7-1 Overview ...... 65 Figure 7-2 ...... 70")
    assert not _is_toc("Figure 7-4 NRC Regulatory Guide 1.174 acceptance guidelines for CDF and LERF.")
    # id 안정화: 가운데 toc를 끼워도 뒤 본문 조각의 seq가 밀리지 않는다.
    chunks = [("A", "Intro", 1, "x" * 50, "body"),      # seq 1 -> ::001
              (None, None, 2, "toc ... 5 ... 9", "toc"),  # seq 2 소비(제외)
              ("B", "Body", 3, "y" * 50, "body")]         # seq 3 -> ::003 (밀리지 않음)
    recs, st = _emit("doc", "T", "en", 3, chunks)
    ids = [r["id"] for r in recs]
    assert ids == ["doc::p1::001", "doc::p3::003"], ids
    assert st["chunks"] == 2 and st["excluded"]["toc"] == 1 and st["candidates"] == 3
    print("자가검증 통과: _REF_LINE / _is_toc / seq 보존(제외 조각도 번호 소비)")


if __name__ == "__main__":
    import sys
    if "--check" in sys.argv:
        _selfcheck()
    else:
        main()
