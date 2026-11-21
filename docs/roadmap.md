# 로드맵

8주, 2026-11-21 ~ 2027-01-17. 주마다 산출물을 레포에 남긴다.

## 0주차: 계획 (11/21 ~ 11/22)

- [x] 주제·이름·공개 방식·방향 결정 ([배경](background.md), [결정 기록](decision-log.md) D-001~D-009)

## 1주차: 문서와 모델 고르기 (11/23 ~ 11/29)

- [x] 원자력 문서 수집처 조사와 배포 조건 확인, 후보 7개 → `research/sources.md`, `data/sources.json`
- [x] 로컬 모델 후보 조사(원산지·한국어·속도·라이선스) → `research/models.md`
- [x] 기술 스택 결정

산출물: 수집처, 문서 후보 7개, 모델 후보 비교, 스택 결정

## 2주차: 로컬 스택 세팅과 측정 (11/30 ~ 12/6)

- [ ] 로컬 스택 세팅(Ollama, 임베딩, 벡터DB) — Ollama와 모델 2개 준비. 임베딩(bge-m3)·벡터DB(Qdrant) 남음
- [x] 모델 등록부 → [models/registry.json](../models/registry.json) ([register_models.py](../scripts/register_models.py), [models/README.md](../models/README.md)). qwen3:14b 미설치로 해시 null
- [x] 문서 받기 → [get_docs.py](../scripts/get_docs.py), [data/sources.json](../data/sources.json). NRC 5건 텍스트층 확인, law.go.kr 2건은 JS 셸이라 브라우저 필요. 상호 인용·Appendix B 인용은 [sources.md](../research/sources.md)에서 확인
- [ ] 모델 3개(Qwen3 14B·Gemma 3 12B·EXAONE 3.5 7.8B) 측정 → [research/models.md](../research/models.md), [runs/bench-v1/](../runs/bench-v1/) ([bench_models.py](../scripts/bench_models.py)). 2/3 완료(Gemma·EXAONE), qwen3:14b 미설치로 남음

## 3주차: 시험 업무 최소 구현 (12/7 ~ 12/13)

- [ ] 조항 단위 분할, 검색, 답마다 근거 인용, "판단할 수 없음"
- [ ] 평가 질문셋 (규칙을 만든 질문셋과 처음 보는 질문셋을 따로) → `eval/`

## 4주차: 모델 교체와 국가별 비교 (12/14 ~ 12/20)

- [ ] 모델 교체 계층(설정만으로 교체)
- [ ] 킬 스위치 드릴 1차: 주력 끊김 가정, 재가동 시간·성능 유지율 측정 → `drills/`
- [ ] 국가별 비교(Qwen·Gemma·EXAONE), 국산 모델 단독 성능

## 5주차: 내 모델 갖기 (12/21 ~ 12/27)

- [ ] LoRA 미세조정 1차(MLX)로 원자력 용어·문서 형식 학습
- [ ] 전후 비교(처음 보는 질문)

## 6주차: 외부 통신 0건과 안전장치 (12/28 ~ 1/3)

- [ ] 외부 통신 0건 증명: 네트워크를 끊고 전 과정 실행, 나가는 요청 기록 → `security/`
- [ ] RBAC·감사 로그 최소 구현

## 7주차: 복원과 최종 평가 (1/4 ~ 1/10)

- [ ] 오프라인 설치 패키지 + 설치 문서
- [ ] 인터넷 없는 새 장비에서 복원 시험(30분 기준)
- [ ] 최종 평가와 킬 스위치 드릴 2차

## 8주차: 화면과 정리 (1/11 ~ 1/17)

- [ ] 최소 화면(채팅 + 근거 원문 뷰어)
- [ ] 데모 영상: 인터넷을 끊고 모델을 바꿔 끼우는 장면
- [ ] 회고 → `docs/retrospective.md`
- [ ] 레포 공개 전환 ([D-003](decision-log.md))
