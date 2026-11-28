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
        chunks.append((None, '머리말', 1, head))
    for i, (start, sec, sectitle) in enumerate(bounds):
        end = bounds[i + 1][0] if i + 1 < len(bounds) else len(full)
        body = _clean(full[start:end])
        if len(body) < 10:
            continue
        chunks.append((sec, sectitle, page_at(start), body))
    return chunks


# NRC 영어: 절 제목 감지(A. Introduction / 1.2 ...)
_EN_HEAD = re.compile(r'^\s*([A-Z]\.|\d+(?:\.\d+)*\.?)\s+([A-Z][A-Za-z][^\n]{1,58})\s*$')
_SENT = re.compile(r'(?<=[.;:])\s+')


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
    chunks = []
    cur_sec, cur_title = None, None
    for pn, raw in pages:
        raw = _clean(raw)
        for line in raw.split('\n'):
            hm = _EN_HEAD.match(line)
            if hm and len(line) < 64:
                cur_sec = hm.group(1).rstrip('.')
                cur_title = hm.group(2).strip()
        flat = re.sub(r'\s+', ' ', raw).strip()
        if len(flat) < 60:
            continue
        for seg in _split_len(flat):
            if len(seg) >= 40:
                chunks.append((cur_sec, cur_title, pn, seg))
    return chunks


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
        for seq, (sec, sectitle, page, text) in enumerate(chunks, 1):
            records.append({
                "id": f"{doc_id}::p{page}::{seq:03d}",
                "doc_id": doc_id,
                "doc_title": title,
                "page": page,
                "section_no": sec,
                "section_title": sectitle or None,
                "lang": lang,
                "text": text,
            })
        per_doc[doc_id] = {
            "lang": lang, "pages": len(pages), "chunks": len(chunks),
            "avg_len": round(sum(len(c[3]) for c in chunks) / len(chunks)) if chunks else 0,
            "title": title,
        }

    with OUT.open("w") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    _write_stats(per_doc, len(records))
    print(f"조각 {len(records)}개 -> {OUT} (레포 미포함)")
    for d, s in per_doc.items():
        print(f"  {d:22} {s['lang']}  pages={s['pages']:>3}  chunks={s['chunks']:>3}  avg_len={s['avg_len']}")


def _write_stats(per_doc, total):
    lines = ["# 조항 분할 통계", "",
             "`scripts/parse_docs.py`가 `data/raw`의 PDF를 조항·절 단위로 나눈 결과다. "
             "`data/chunks.jsonl`은 문서 원문을 담아 레포에 올리지 않는다([데이터 원칙](../docs/data-policy.md)). "
             "여기엔 통계만 남긴다.", "",
             "- 추출: Docling 미설치로 내장 stdlib 추출기 사용(폰트 인식 PDF 텍스트 추출, 쪽 번호 보존).",
             "- 한국어 문서: `제N조` 조항 단위. 영어(NRC) 문서: 절 제목을 잇고 ~800자 문장 경계로 자른 절 단위.",
             "", f"- 생성일: 2026-11-28", f"- 전체 조각: **{total}개**", "",
             "| 문서 | 언어 | 쪽 | 조각 수 | 평균 길이(자) |", "|---|---|---|---|---|"]
    for d, s in per_doc.items():
        lines.append(f"| {d} | {s['lang']} | {s['pages']} | {s['chunks']} | {s['avg_len']} |")
    lines += ["", "## 메모", "",
              "- 영어 절 제목 감지는 줄 단위 정규식(`A. Introduction`, `1.2 ...`)이라 완벽하지 않다. "
              "제목을 못 찾은 조각은 `section_title`이 비고, 직전 절 제목을 잇는다. 3주차 검색·인용에서 쪽 번호로 보완한다.",
              "- Docling을 설치하면 표·쪽 경계가 더 정확해진다. 그때 재생성한다."]
    STATS.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
