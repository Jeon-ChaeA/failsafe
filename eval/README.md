# 평가 질문셋

사이클 1(원자력) 시험 업무의 평가셋이다. 답마다 문서명·쪽·원문을 인용하고, 문서로 정할 수 없으면 "판단할 수 없음"이라고 해야 한다는 원칙([plan.md](../docs/plan.md) 4절)을 검사한다.

## 구성

| 셋 | 파일 | 문항 | 용도 |
|---|---|---|---|
| dev | [questions-dev.jsonl](questions-dev.jsonl) | 21 | 개선에 쓴다(프롬프트·검색·용어 사전·LoRA 튜닝) |
| holdout | [questions-holdout.jsonl](questions-holdout.jsonl) | 11 | 처음 보는 질문. 3주차 끝과 최종 평가 때만 쓴다 |

두 셋은 겹치지 않는다.

### 종류 (종류별 문항 수)

| 종류 | 뜻 | dev | holdout |
|---|---|---|---|
| ko-grounded | 한국 문서 근거 질문 | 5 | 3 |
| en-grounded | 영어 문서 근거 질문 | 6 | 3 |
| cross-lingual | 한국어로 묻고 영어 문서에서 답 | 3 | 2 |
| cross-ref | 문서 간 참조 따라가기(예: 고시 → RG 1.90, RG 1.174 → RG 1.200) | 3 | 1 |
| unanswerable | 답 없는 질문("판단할 수 없음"이 정답) | 4 | 2 |

답 없는 질문은 각 셋의 약 20%다(dev 4/21, holdout 2/11).

## 규칙

- **holdout은 개선에 쓰지 않는다.** 프롬프트·검색·용어 사전·모델을 holdout 문항이나 그 결과를 보고 고치지 않는다. 보면 "처음 보는 질문"이 아니게 되어 일반화 성능을 못 잰다.
- 개선은 dev로만 한다. holdout은 3주차 끝과 7주차 최종 평가에서 한 번씩만 돌린다.
- 문항·정답·근거는 사람이 검토한다([review.md](review.md)).
- **문항을 바꾸면 `python3 eval/check_overlap.py`를 돌린다.** dev와 holdout이 같은 사실(같은 근거 조각 + 정답 포함관계)을 묻지 않는지 확인한다. 누수가 있으면((b) 0건이 아니면) 종료 코드 1이다.

## 문항 형식

각 줄은 JSON 한 개다.

| 필드 | 뜻 |
|---|---|
| `id` | 문항 id (`dev-NN`, `hold-NN`) |
| `q` | 질문(한국어) |
| `type` | 종류(위 표) |
| `answer` | 정답 |
| `evidence_ids` | 근거 조각 id 목록(`data/chunks.jsonl`의 id). 답 없는 질문은 비거나, 주제만 언급된 조각을 가리킨다 |
| `evidence_excerpt` | 근거 원문 발췌(정답 판단에 필요한 만큼만) |

근거 조각 원문 전체는 `data/chunks.jsonl`에 있고, 이 파일은 문서 원문을 담아 레포에 올리지 않는다([데이터 원칙](../docs/data-policy.md)). 발췌는 공개 문서(NRC 미국 정부 저작물, 한국 고시·규칙 저작권법 제7조)에서 짧게 옮긴 것이다.
