# 로컬 모델 후보 비교

실행 경로의 모든 모델은 로컬에서 돌린다(D-005). 기준 장비는 맥북 Apple Silicon, 통합 메모리 24GB다(D-006). 라이선스는 공식 라이선스 문서나 모델 카드에서 확인했고, 확인한 URL을 적는다. 성능은 2주차에 맥북에서 측정한다.

- 확인 날짜: 2026-11-21 (아래 모든 항목 공통)

## 1. 메모리 예산

24GB 안에 LLM, 임베딩, 리랭커, 벡터DB, 앱, macOS가 함께 올라가야 한다.

| 항목 | 예상 메모리 | 근거 |
|---|---|---|
| macOS + 앱 + 벡터DB | 6\~8GB | 추정, 2주차 측정 |
| bge-m3 (임베딩) | 약 1.2GB | Ollama `bge-m3:567m` F16 크기 |
| bge-reranker-v2-m3 | 약 1.2GB | 추정(bge-m3와 같은 크기대), 2주차 측정 |
| **LLM에 쓸 수 있는 양** | **약 13\~15GB** | 위를 뺀 값 |

그래서 주력 후보는 4비트 양자화 기준 7B\~14B로 정한다. 20B대는 시험 후보 1개만 두고, 30B 이상은 제외한다. macOS가 GPU에 할당하는 메모리 한도는 전체 메모리보다 작다. 정확한 한도는 **확인 필요**하며, 2주차에 측정한다.

## 2. LLM 후보

"예상 메모리"는 Ollama 4비트(Q4_K_M) 파일 크기에 컨텍스트(KV 캐시) 1\~2GB를 더한 추정치다.

| 구분 | 모델 (Ollama 태그) | 원산지 | 크기 | 4비트 파일 | 예상 메모리 | 라이선스 | 상업 이용 | 한국어 | Ollama |
|---|---|---|---|---|---|---|---|---|---|
| 주력 | Qwen3 14B (`qwen3:14b`) | 중국 (Alibaba) | 14.8B | 9.3GB | 약 11GB | Apache-2.0 | 가능 | 지원(119개 언어 목록에 Korean) | 지원, 40K 컨텍스트 |
| 주력 | Gemma 3 12B (`gemma3:12b`) | 미국 (Google) | 11.8B | 8.2GB (비전 인코더 포함) | 약 10GB | Gemma Terms of Use | 약관에 금지 조항 없음. 금지 용도 정책 준수 조건 | 140개 이상 언어 지원. 한국어 명시는 확인 필요 | 지원, 128K 컨텍스트 |
| 주력 | EXAONE 3.5 7.8B (`exaone3.5:7.8b`) | **한국 (LG, 국산 대표)** | 7.82B | 4.8GB | 약 6GB | EXAONE AI Model License 1.1 - NC | **불가**(연구 목적만) | 한영 이중 언어 모델 | 지원, 32K 컨텍스트 |
| 시험 | Gemma 3 27B (`gemma3:27b`) | 미국 (Google) | 27B | 17GB | 약 19GB | Gemma Terms of Use | 12B와 같음 | 12B와 같음 | 지원, 128K 컨텍스트 |

### 2주차에 맥북에서 측정

측정(v2): `scripts/bench_models.py`, 2026-11-22. `http://localhost:11434`만 사용(D-005). 과제 7개(영어 단락 한국어 요약 2, 영어 단락 근거 한국어 질문 2, 답 없는 질문 1, 한국어 단락 근거 질문 1, 한영 교차 1). 토큰/초·첫 토큰까지는 7과제 평균, 메모리는 `ollama ps`값이다. 답 원문은 [runs/bench-v2/](../runs/bench-v2/)에 있다(v1 5과제는 [runs/bench-v1/](../runs/bench-v1/)에 보존). 답 품질·한영 교차 칸은 bench-v2 사람 판정 집계다([grading.md](../runs/bench-v2/grading.md), 7과제 O/△/X/지어냄/과한 조심). 7과제는 적어 잠정이며 3주차 30문항 평가로 확정한다.

| 모델 | 원산지 | 실제 메모리 | 토큰/초(평균) | 첫 토큰까지(평균) | 한국어 답 품질(O/△/X) | 한영 교차(T7) | 비고 |
|---|---|---|---|---|---|---|---|
| Qwen3 14B | 중국 | 9.7 GB | 26.0 | 0.59s | O6 △0 X1 | O | eval 182\~948토큰(사고과정 길다) |
| Qwen3 14B (생각 끔) | 중국 | 9.7 GB | 27.0 | 0.60s | O5 △0 X2 | O | `think=false`, eval 7\~101토큰 |
| Gemma 3 12B | 미국 | 8.1 GB | 31.2 | 0.58s | O5 △1 X1 | O | eval 7\~76토큰 |
| EXAONE 3.5 7.8B | 한국 | 4.7 GB | 51.4 | 0.30s | O5 X1 + 과한조심1 | O | 가장 빠름. T4에서 과한 조심 1건 |
| Gemma 3 27B (시험) | 미국 | | | | | | 미설치(시험 후보) |

### 모델별 메모

**Qwen3 14B**
- 라이선스: Apache-2.0
- 확인 URL: https://huggingface.co/Qwen/Qwen3-14B (라이선스 필드), https://ollama.com/library/qwen3:14b (라이선스 파일: Apache License 2.0)
- 한국어: https://qwenlm.github.io/blog/qwen3/ 의 언어 목록에 Korean이 있다.
- 사용자 수 제한 같은 조건이 없다.

**Gemma 3 12B / 27B**
- 라이선스 확인 URL: https://gemma.ai/resources/terms/ (ai.google.dev/gemma/terms에서 이동, 최종 수정 2026-04-01), 금지 용도는 https://gemma.ai/resources/prohibited-use/
- 사용·복제·수정·배포는 약관을 따르는 범위에서 허용된다(2.2). 금지 용도 정책을 지켜야 한다(3.2). 사용자 수 기준은 없다.
- 배포할 때는 "Gemma is provided under and subject to the Gemma Terms of Use" 고지를 넣어야 한다(3.1).
- Ollama 태그에 들어 있는 라이선스는 2024-02-21판으로, 현재 약관(2026-04-01)과 다르다. 공개 전 재확인(D-003) 때 현재판 기준으로 다시 본다.
- 한국어: https://huggingface.co/google/gemma-3-12b-it 는 "over 140 languages"라고만 적는다. 한국어 명시는 **확인 필요**하다.
- 27B는 예상 메모리가 약 19GB다. LLM 예산(13\~15GB)을 넘으므로, 임베딩·리랭커를 내리고 따로 돌려 보는 시험용으로만 둔다.

**EXAONE 3.5 7.8B**
- 라이선스: EXAONE AI Model License Agreement 1.1 - NC
- 확인 URL: https://huggingface.co/LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct/blob/main/LICENSE
- 사용 범위는 "solely for research purposes"(2.1(a))다. 모델, 파생물, 출력의 상업적 사용은 금지된다(3.1). 상업 이용에는 별도 계약이 필요하다.
- 한국어 성능을 비교하는 기준점으로 넣는다. 공개 결과물(D-008)의 기본 모델로는 쓰지 않는다.
- 개인 공개 레포와 데모 영상에서 쓰는 것이 "연구 목적" 범위에 드는지는 **확인 필요**하다.
- EXAONE 4.0 라이선스는 확인하지 않았다(**확인 필요**).

## 3. 검토했지만 주력에서 뺀 것

| 모델 | 이유 | 확인 URL |
|---|---|---|
| Llama 3.1 8B (`llama3.1:8b`, 4.9GB) | 공식 지원 언어(English, German, French, Italian, Portuguese, Hindi, Spanish, Thai)에 한국어가 없다. 라이선스(Llama 3.1 Community License)는 상업 이용을 허용하지만, 월 사용자 7억 명 초과 시 별도 허가가 필요하다. 쓸 때는 "Built with Llama"를 표시해야 한다. | https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct (llama.com 라이선스 페이지는 다른 도메인으로 이동해 끝까지 열지 못함) |
| 30B 이상 모델 (Qwen3 30B-A3B, EXAONE 4.0 32B 등) | 24GB에서 임베딩·앱과 함께 돌릴 수 없다 | - |

## 4. 임베딩과 리랭커

| 모델 | 용도 | 라이선스 | 상업 이용 | Ollama | 확인 URL |
|---|---|---|---|---|---|
| bge-m3 (567M) | 임베딩, 다국어 | MIT | 가능 | 지원 (`bge-m3:567m`, 1.2GB, F16) | https://huggingface.co/BAAI/bge-m3, https://ollama.com/library/bge-m3 |
| bge-reranker-v2-m3 | 리랭킹, 다국어 | Apache-2.0 | 가능 | **공식 라이브러리에 없음** | https://huggingface.co/BAAI/bge-reranker-v2-m3, https://ollama.com/library?q=reranker ("No models") |

- 두 라이선스는 Hugging Face 모델 카드의 라이선스 필드로 확인했다. bge-m3는 Ollama 라이선스 파일(MIT License)로도 확인했다. 리랭커의 LICENSE 원문은 **확인 필요**하다.
- 리랭커는 Ollama 밖에서 로컬로 돌려야 한다. 방법은 4주차 전에 스택 결정(D-00x)에서 정한다.

## 5. 확인 필요 목록

- macOS의 GPU 메모리 할당 한도 (2주차 측정)
- Gemma 3의 한국어 공식 지원 명시 여부
- EXAONE 3.5 연구용 라이선스가 이 프로젝트의 공개 레포와 데모 영상에 맞는지
- EXAONE 4.0 라이선스
- bge-reranker-v2-m3 LICENSE 원문
- Gemma 약관 판 차이 (Ollama 내장 2024-02-21판, 현재 2026-04-01판)
