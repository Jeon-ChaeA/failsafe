# dev-v3 자동 코드 지표

모델 `gemma3:12b` (active=primary), dev 21문항, 전체 파이프라인. 답 품질 판정은 runs/dev-v3/grading.md에 별도로 기록한다.

## 1. 근거 재현율 (답 가능 17문항)

D-013: 재현율은 "맞는 문서의 답-담은 조각이 top-5에 드는가"로 본다(사람 재채점은 eval/recall-rescore.md). 아래는 자동 근사치다.

- **문서 단위 재현율**(근거 문서가 top-5에): **17/17 (100%)**
- 조각 id 완전일치 재현율(참고): 12/17 (71%)

### 종류별 (문서 단위 / 완전일치)

| 종류 | 문항 | 문서단위 | 완전일치 |
|---|---|---|---|
| cross-lingual | 3 | 3/3 (100%) | 2/3 (67%) |
| cross-ref | 3 | 3/3 (100%) | 3/3 (100%) |
| en-grounded | 6 | 6/6 (100%) | 2/6 (33%) |
| ko-grounded | 5 | 5/5 (100%) | 5/5 (100%) |

## 2. 인용 정확도 (지어낸 인용 0 하드 기준)

- 모델이 단 인용 총 19개 중 검증 통과 **19개**, 삭제 **0개**.
- 인용 정확도(통과/전체): **19/19 (100%)**
- 위 수치는 문자열 원문 일치 검증이다. 인용이 답의 주장을 뒷받침하는지는 grading.md에서 별도로 판정한다.

## 3. no-answer 처리 (unanswerable 4문항)

- "판단할 수 없음"으로 올바르게 답: **4/4 (100%)**
- 답 가능한데 과하게 조심한 문항: 없음

## 4. 삭제 인용 수

- 전체 삭제 인용: **0개**
- 한 번의 수정 요청 전 삭제된 인용(별도 기록): **4개**
- 교차문서 인용(gold 근거 문서 밖을 가리킨 인용): 없음  ← dev-12 잡음 실제 영향 여부

## 상태 분포

| 상태 | 문항 수 |
|---|---|
| 답변 | 17 |
| 확인 필요 | 0 |
| 판단할 수 없음 | 4 |

## 문항별 top-5 조각 id (재채점용)

| id | 종류 | 상태 | 문서단위 | top-5 |
|---|---|---|---|---|
| dev-01 | ko-grounded | 답변 | O | kr-nssc-notice-2026-14::p1::002, kr-nssc-notice-2026-14::p1::004, kr-nssc-notice-2026-14::p5::015, kr-nssc-notice-2026-14::p5::014, kr-nssc-notice-2026-14::p2::009 |
| dev-02 | ko-grounded | 답변 | O | kr-nssc-notice-2026-14::p6::016, kr-nssc-notice-2026-14::p5::015, kr-nssc-notice-2026-14::p1::005, kr-nssc-notice-2026-14::p1::001, kr-nssc-notice-2026-14::p1::007 |
| dev-03 | ko-grounded | 답변 | O | kr-nssc-notice-2026-14::p1::003, kr-nssc-notice-2026-14::p1::007, kr-nssc-notice-2026-14::p4::012, kr-nssc-notice-2026-14::p1::004, kr-nssc-notice-2026-14::p2::009 |
| dev-04 | ko-grounded | 답변 | O | kr-nssc-rule-37::p21::076, kr-nssc-notice-2026-14::p5::013, kr-nssc-notice-2026-14::p4::011, kr-nssc-rule-37::p21::077, kr-nssc-notice-2026-14::p1::004 |
| dev-05 | ko-grounded | 답변 | O | kr-nssc-notice-2026-14::p1::007, nrc-rg-1.90-r2::p2::008, nrc-rg-1.90-r2::p4::019, nrc-rg-1.90-r2::p2::010, nrc-rg-1.90-r2::p17::071 |
| dev-06 | cross-ref | 답변 | O | kr-nssc-notice-2026-14::p1::007, nrc-rg-1.90-r2::p16::067, nrc-rg-1.90-r2::p19::078, nrc-rg-1.90-r2::p17::074, nrc-rg-1.90-r2::p2::008 |
| dev-07 | cross-ref | 답변 | O | kr-nssc-notice-2026-14::p1::002, kr-nssc-rule-37::p17::064, kr-nssc-notice-2026-14::p1::007, kr-nssc-notice-2026-14::p1::004, kr-nssc-rule-37::p14::051 |
| dev-08 | en-grounded | 답변 | O | nrc-rg-1.174-r3::p2::009, nrc-rg-1.174-r3::p8::034, nrc-rg-1.174-r3::p1::002, nrc-rg-1.174-r3::p24::123, nrc-rg-1.200-r3::p3::012 |
| dev-09 | cross-ref | 답변 | O | nrc-rg-1.200-r3::p9::042, nrc-rg-1.174-r3::p2::006, nrc-rg-1.174-r3::p30::152, nrc-rg-1.174-r3::p41::217, nrc-rg-1.174-r3::p9::041 |
| dev-10 | en-grounded | 답변 | O | nrc-rg-1.90-r2::p2::010, nrc-rg-1.90-r2::p2::008, nrc-rg-1.90-r2::p3::014, nrc-rg-1.90-r2::p2::012, nrc-rg-1.90-r2::p2::009 |
| dev-11 | en-grounded | 답변 | O | nrc-rg-1.28-r6::p5::022, nrc-rg-1.28-r6::p4::015, nrc-rg-1.28-r6::p4::014, nrc-rg-1.28-r6::p1::002, nrc-rg-1.28-r6::p3::011 |
| dev-12 | en-grounded | 답변 | O | nrc-rg-1.200-r3::p8::039, nrc-rg-1.200-r3::p20::099, nrc-rg-1.200-r3::p2::010, nrc-rg-1.200-r3::p22::108, nrc-rg-1.200-r3::p3::011 |
| dev-13 | en-grounded | 답변 | O | nrc-nureg-1855-r1::p38::122, nrc-nureg-1855-r1::p21::048, nrc-nureg-1855-r1::p163::671, nrc-nureg-1855-r1::p7::010, nrc-nureg-1855-r1::p3::002 |
| dev-14 | cross-lingual | 답변 | O | nrc-rg-1.90-r2::p2::010, nrc-rg-1.90-r2::p1::004, nrc-rg-1.90-r2::p1::006, nrc-rg-1.90-r2::p1::005, nrc-rg-1.90-r2::p2::008 |
| dev-15 | cross-lingual | 답변 | O | nrc-rg-1.28-r6::p1::004, nrc-rg-1.28-r6::p4::014, nrc-rg-1.28-r6::p11::044, nrc-rg-1.28-r6::p5::021, nrc-rg-1.28-r6::p4::015 |
| dev-16 | cross-lingual | 답변 | O | nrc-rg-1.174-r3::p12::052, nrc-rg-1.174-r3::p19::093, nrc-rg-1.174-r3::p23::114, nrc-rg-1.174-r3::p13::058, nrc-rg-1.174-r3::p39::206 |
| dev-17 | unanswerable | 판단할 수 없음 | - | nrc-rg-1.90-r2::p13::055, nrc-rg-1.90-r2::p6::033, nrc-rg-1.90-r2::p11::046, nrc-rg-1.90-r2::p5::025, kr-nssc-notice-2026-14::p1::007 |
| dev-18 | unanswerable | 판단할 수 없음 | O | kr-nssc-notice-2026-14::p1::007, nrc-rg-1.90-r2::p1::005, kr-nssc-notice-2026-14::p2::009, nrc-rg-1.200-r3::p3::013, kr-nssc-notice-2026-14::p5::014 |
| dev-19 | en-grounded | 답변 | O | nrc-rg-1.90-r2::p22::092, nrc-rg-1.90-r2::p9::043, nrc-rg-1.90-r2::p15::062, nrc-rg-1.90-r2::p9::042, nrc-rg-1.90-r2::p4::023 |
| dev-20 | unanswerable | 판단할 수 없음 | - | kr-nssc-rule-37::p16::057, nrc-rg-1.174-r3::p48::243, kr-nssc-notice-2026-14::p1::007, nrc-rg-1.200-r3::p59::283, nrc-rg-1.200-r3::p145::534 |
| dev-21 | unanswerable | 판단할 수 없음 | - | nrc-rg-1.90-r2::p6::031, nrc-rg-1.90-r2::p11::050, nrc-rg-1.90-r2::p11::048, nrc-rg-1.90-r2::p2::012, nrc-rg-1.90-r2::p13::054 |

## AI 답 내용 검토

- runs/dev-v3/grading.md에서 답 내용은 21/21 O로 판정했다. 원래 이슈 3건(dev-02·dev-12·dev-16)의 내용 오류는 해결됐다.
- 다만 dev-11·dev-19의 인용은 핵심 주장을 뒷받침하지 못하고, dev-16도 핵심 접근법에 대한 직접 인용이 부족하다. 문자열 검증 통과율을 의미적 인용 정확도로 해석하지 않는다.
- 회귀가 있었던 dev-v2는 최종 채택하지 않았다. 현재 수정본은 dev-v3의 1회 전체 실행으로 검증했으며 holdout은 실행하지 않았다.
