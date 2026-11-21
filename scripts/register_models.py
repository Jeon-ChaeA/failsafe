#!/usr/bin/env python3
"""모델 등록부 생성. ~/.ollama/models의 manifest에서 해시·크기·받은 날짜를 채운다.

네트워크를 쓰지 않는다. 정적 메타데이터(원산지·라이선스 등)는 research/models.md에서
확인한 값을 아래 META에 둔다. 해시와 파일 크기는 Ollama 로컬 manifest에서 읽는다.

씀: python3 scripts/register_models.py
결과: models/registry.json
"""
import json
from datetime import datetime, timezone
from pathlib import Path

MANIFEST_ROOT = Path.home() / ".ollama/models/manifests/registry.ollama.ai"
OUT = Path(__file__).resolve().parent.parent / "models/registry.json"

# research/models.md에서 확인한 값 (확인 날짜 2026-11-21).
META = {
    "qwen3:14b": {
        "name": "Qwen3 14B",
        "origin": {"country": "중국", "company": "Alibaba"},
        "params": "14.8B",
        "quant": "Q4_K_M",
        "license": "Apache-2.0",
        "license_url": "https://ollama.com/library/qwen3:14b/blobs",
    },
    "gemma3:12b": {
        "name": "Gemma 3 12B",
        "origin": {"country": "미국", "company": "Google"},
        "params": "11.8B",
        "quant": "Q4_K_M",
        "license": "Gemma Terms of Use",
        "license_url": "https://gemma.ai/resources/terms/",
    },
    "exaone3.5:7.8b": {
        "name": "EXAONE 3.5 7.8B",
        "origin": {"country": "한국", "company": "LG AI Research"},
        "params": "7.82B",
        "quant": "Q4_K_M",
        "license": "EXAONE AI Model License Agreement 1.1 - NC",
        "license_url": "https://huggingface.co/LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct/blob/main/LICENSE",
    },
}


def read_manifest(tag):
    """manifest에서 (모델 레이어 sha256, 전체 바이트, 받은 날짜)를 돌려준다. 없으면 None."""
    name, ver = tag.split(":")
    path = MANIFEST_ROOT / "library" / name / ver
    if not path.exists():
        return None
    layers = json.loads(path.read_text())["layers"]
    model_digest = next(
        (l["digest"] for l in layers
         if l["mediaType"] == "application/vnd.ollama.image.model"), None)
    total = sum(l["size"] for l in layers)
    mtime = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
    return model_digest, total, mtime.date().isoformat()


def gib(n):
    return round(n / 1024**3, 2)


def main():
    entries, missing = [], []
    for tag, m in META.items():
        got = read_manifest(tag)
        entry = {
            "tag": tag,
            "name": m["name"],
            "origin": m["origin"],
            "params": m["params"],
            "quantization": m["quant"],
            "license": m["license"],
            "license_url": m["license_url"],
            "source": "Ollama registry (ollama.com/library)",
        }
        if got:
            digest, total, date = got
            entry["file_size_bytes"] = total
            entry["file_size_gib"] = gib(total)
            entry["sha256"] = digest  # 모델 레이어 weights 해시
            entry["retrieved"] = date
        else:
            entry["file_size_bytes"] = None
            entry["file_size_gib"] = None
            entry["sha256"] = None
            entry["retrieved"] = None
            entry["note"] = "Ollama에 아직 받지 않았다. ollama pull 후 다시 실행한다."
            missing.append(tag)
        entries.append(entry)

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n")
    print(f"등록: {len(entries) - len(missing)}/{len(entries)} -> {OUT}")
    for e in entries:
        mark = "·" if e["sha256"] else "✗(미설치)"
        print(f"  {mark} {e['tag']}  {e['file_size_gib'] or '-'} GiB  {e['sha256'] or ''}")
    if missing:
        print(f"미설치: {', '.join(missing)}")


if __name__ == "__main__":
    main()
