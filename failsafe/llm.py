#!/usr/bin/env python3
"""모델 교체 계층. config/models.yaml의 active 한 줄로 주력/대체/국산 모델을 고른다 (D-010).

실행 경로는 로컬 Ollama만 쓴다 (D-005): host가 localhost가 아니면 거부한다.
그래서 "외부 통신 0건" 주장을 코드로 지킨다 — 외부 주소를 설정에 넣어도 호출되지 않는다.

씀:
  from failsafe import llm
  cfg = llm.load_config()
  print(llm.active_model(cfg))         # 지금 active 모델
  ans = llm.generate("질문", cfg=cfg)   # active 모델로 생성

자가검증: python3 -m failsafe.llm
"""
import json
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "models.yaml"

# D-005: 실행 경로에서 허용하는 호스트. 루프백뿐. LAN·외부 주소는 막는다.
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def check_local(host: str) -> None:
    """host가 로컬이 아니면 ValueError. D-005를 코드로 지키는 지점."""
    hostname = urlparse(host).hostname
    if hostname not in LOCAL_HOSTS:
        raise ValueError(
            f"D-005 위반: 실행 경로는 로컬만 허용된다. host={host!r} "
            f"(hostname={hostname!r})는 외부다. config/models.yaml을 확인하라."
        )


def load_config(path: Path = CONFIG) -> dict:
    cfg = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    check_local(cfg["host"])  # 불러오는 즉시 외부 주소를 거른다
    return cfg


def active_model(cfg: dict) -> dict:
    """지금 고른 모델: {"key","model","origin",...}."""
    key = cfg["active"]
    return {"key": key, **cfg["llm"][key]}


def generate(prompt: str, system: str = None, cfg: dict = None,
             model_key: str = None, timeout: int = 600, json_output: bool = False) -> str:
    """로컬 Ollama로 생성한다. model_key를 주면 그 모델, 아니면 active.

    온도 0(재현 가능), think는 모델 설정에 있을 때만 전달(qwen 생각 끔 등)."""
    cfg = cfg or load_config()
    check_local(cfg["host"])  # 호출 직전에 한 번 더
    m = {"key": model_key, **cfg["llm"][model_key]} if model_key else active_model(cfg)

    payload = {"model": m["model"], "prompt": prompt, "stream": False,
               "options": {"temperature": 0}}
    if json_output:
        payload["format"] = "json"
    if system:
        payload["system"] = system
    if "think" in m:
        payload["think"] = m["think"]  # 생각 모드 끄기/켜기 (qwen3 등)

    req = urllib.request.Request(
        cfg["host"].rstrip("/") + "/api/generate",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read()).get("response", "").strip()


def _demo():
    # D-005 가드: 외부 주소는 거부, 로컬은 통과.
    for bad in ["http://api.openai.com", "https://1.2.3.4:11434", "http://192.168.0.5:11434"]:
        try:
            check_local(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"외부 주소를 통과시켰다: {bad}")
    for ok in ["http://localhost:11434", "http://127.0.0.1:11434", "http://[::1]:11434"]:
        check_local(ok)  # 예외 없어야 함

    cfg = load_config()
    assert cfg["active"] in cfg["llm"], "active가 llm에 없다"
    am = active_model(cfg)
    print(f"가드 OK. active={am['key']} -> {am['model']} ({am.get('origin','?')})")
    # 로컬 Ollama가 떠 있으면 한 줄 생성해 본다(없으면 건너뜀).
    try:
        ans = generate("한 단어로 답하라: 페일세이프의 반대말은?", cfg=cfg, timeout=120)
        print(f"생성 OK: {ans[:60]!r}")
    except Exception as e:  # noqa: BLE001  (데모용: Ollama 미기동 등은 넘어간다)
        print(f"생성 건너뜀(Ollama 미기동?): {type(e).__name__}: {e}")


if __name__ == "__main__":
    _demo()
