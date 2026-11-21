#!/usr/bin/env python3
"""data/sources.json의 후보 문서를 data/raw/에 받고, 텍스트형 여부를 확인해 sources.json을 갱신한다.

원칙:
- 헤더 위조 등 우회를 하지 않는다. 403 등으로 막히면 "브라우저로 직접 받을 목록"으로 출력한다.
- 네트워크로 받은 파일, 또는 이미 data/raw/에 있는 파일 모두 처리한다(브라우저로 받아 둔 뒤 재실행하면 채워진다).
- 받은 파일마다 텍스트 추출을 시도해 is_text, retrieved, sha256을 채운다.

씀: python3 scripts/get_docs.py
"""
import hashlib
import json
import re
import urllib.request
import urllib.error
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data/sources.json"
RAW = ROOT / "data/raw"
UA = "failsafe-doc-fetcher/1 (local research; no proxy)"  # 생성 전용, 개인정보 없음


def local_path(doc_id, data):
    ext = ".pdf" if data[:4] == b"%PDF" else (".html" if b"<html" in data[:2000].lower() else ".bin")
    return RAW / f"{doc_id}{ext}"


def fetch(url):
    """(bytes, None) 또는 (None, 사유). 우회하지 않는다."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return r.read(), None
    except urllib.error.HTTPError as e:
        return None, f"HTTP {e.code}"
    except Exception as e:
        return None, type(e).__name__


def pdf_has_text(data, max_streams=40):
    """PDF 스트림을 zlib로 풀어 텍스트 표시 연산자가 있는지 본다.
    ponytail: 쪽 경계를 세지 않는 조잡한 검사. 정확한 '첫 3쪽'이 필요하면 pypdf로 올린다."""
    found = 0
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
        if found >= max_streams:
            break
        found += 1
        chunk = m.group(1)
        try:
            chunk = zlib.decompress(chunk)
        except zlib.error:
            pass  # 비압축 스트림일 수 있다
        if re.search(rb"\)\s*Tj|\]\s*TJ", chunk):
            return True
    return None if found == 0 else False  # 스트림이 없으면 판단 보류


def html_body_text(data):
    """태그를 떼고 보이는 글자 길이를 돌려준다(JS 셸 판별용)."""
    txt = re.sub(rb"<script.*?</script>|<style.*?</style>", b" ", data, flags=re.S | re.I)
    txt = re.sub(rb"<[^>]+>", b" ", txt)
    return len(txt.decode("utf-8", "ignore").split())


def classify(path, data):
    """(is_text, 메모)."""
    if data[:4] == b"%PDF":
        t = pdf_has_text(data)
        return t, ("텍스트층 있음" if t else "텍스트층 없음(스캔 추정)" if t is False else "스트림 없음, 확인 필요")
    if b"<html" in data[:2000].lower():
        words = html_body_text(data)
        # law.go.kr admRulInfoP.do는 본문을 JS로 그려 정적 HTML이 셸이다.
        # 조항 표지(제N조) 수로 본문이 실렸는지 본다. 셸은 0개, 실린 규칙은 여러 개.
        # ponytail: 법령 HTML 전용 휴리스틱. 다른 HTML이면 기준을 바꾼다.
        arts = len(set(re.findall(r"제\d+조", data.decode("utf-8", "ignore"))))
        if arts < 3:
            return False, f"JS 렌더 셸로 보임(조항 {arts}개, 단어 {words}개). 브라우저/다른 경로 필요"
        return True, f"HTML 본문 텍스트(조항 {arts}개, 단어 {words}개)"
    return None, "형식 미상"


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    sources = json.loads(SRC.read_text())
    browser_list, done = [], []

    for s in sources:
        doc_id, url = s["id"], s["url"]
        existing = next(iter(RAW.glob(f"{doc_id}.*")), None)
        if existing:
            data = existing.read_bytes()
            src = "로컬"
        else:
            data, reason = fetch(url)
            if data is None:
                browser_list.append((doc_id, url, reason))
                continue
            path = local_path(doc_id, data)
            path.write_bytes(data)
            existing, src = path, "받음"

        is_text, note = classify(existing, data)
        s["is_text"] = is_text
        s["sha256"] = hashlib.sha256(data).hexdigest()
        s["retrieved"] = "2026-11-21"
        done.append((doc_id, src, existing.suffix, is_text, note))

    SRC.write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n")

    # 받았으나 텍스트를 못 쓴 것(JS 셸 등)도 브라우저/다른 경로 목록에 넣는다.
    url_by_id = {s["id"]: s["url"] for s in sources}
    need = list(browser_list) + [
        (doc_id, url_by_id[doc_id], note)
        for doc_id, src, ext, is_text, note in done if is_text is not True
    ]
    ok = [d for d in done if d[3] is True]

    print(f"텍스트 확보: {len(ok)}  / 브라우저·다른 경로 필요: {len(need)}  (후보 {len(sources)}개)")
    for doc_id, src, ext, is_text, note in done:
        print(f"  [{src}] {doc_id}{ext}  is_text={is_text}  {note}")
    if need:
        print("\n== 브라우저로 직접 받을 목록 (우회 안 함) ==")
        for doc_id, url, reason in need:
            print(f"  - {doc_id}: {reason}\n      {url}")


if __name__ == "__main__":
    main()
