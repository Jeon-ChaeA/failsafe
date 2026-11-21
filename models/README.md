# 모델 등록부

모델 파일은 레포에 올리지 않고 등록부만 둔다. 해시로 같은 모델인지 확인한다.

- 등록부: [registry.json](registry.json). 생성 스크립트: [scripts/register_models.py](../scripts/register_models.py)
- 모델 파일(수 GB)은 Ollama가 `~/.ollama/models`에 두고, `.gitignore`가 레포에서 뺀다([데이터 원칙](../docs/data-policy.md)).
- `sha256`은 Ollama 로컬 manifest의 모델 레이어(weights) digest다. 다른 장비에서 `ollama pull` 후 같은 digest가 나오면 같은 모델이다.
- `source`의 Ollama 태그로 받는다. 예: `ollama pull qwen3:14b`.

## 다시 만들기

```
python3 scripts/register_models.py
```

manifest에서 해시·파일 크기·받은 날짜를 채운다. 네트워크를 쓰지 않는다. Ollama에 아직 안 받은 모델은 `sha256`이 `null`이고 `note`로 표시된다.

## 받는 방법

```
ollama pull qwen3:14b
ollama pull gemma3:12b
ollama pull exaone3.5:7.8b
```

원산지·라이선스·상업 이용 조건은 [research/models.md](../research/models.md)를 본다.
