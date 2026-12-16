# 재현율 재채점 (D-013 재정의 기준)

Part 3 하이브리드 검색의 dev 근거 재현율이 exact-id 기준 59%(10/17)에서 멈췄다. 원문 실측 결과 리트리버는 대개 맞는 문서의 답을 담은 본문 조각을 top-5에 올리는데, 사람이 고른 근거가 도입부·초록·표지라 exact id만 어긋났다. 그래서 재현율을 재정의한다(D-013).

- **옛 기준(참고로만 유지)**: exact evidence_id가 top-5에 드는가.
- **새 기준**: **맞는 문서의, 답을 담은 조각이 top-5에 드는가** (사람 판정).
- 실질 합격/불합격은 Part 5 사람 답 정확도로 판정한다. 재현율은 검색 품질 지표로 본다.

## 채우는 법

못 맞춘 7문항만 재채점한다(나머지 10문항은 exact id가 top-5에 들어 자동 통과). 각 행의 top-5를 읽고, **맞는 문서의 답을 담은 조각이 top-5에 하나라도 있으면 판정 칸에 O, 없으면 X**로 적는다. 애매하면 메모에 남긴다. 평가셋(questions-*.jsonl·review.md)은 건드리지 않는다 — 이 표만 채운다.

평가셋 불변. 아래 O/X는 사용자 요청에 따라 AI가 원문을 대조해 작성하고, 2026-12-16 사용자가 확인·승인한 확정 판정이다.

| id | 질문(요약) | 답 핵심 | top-5 중 답 담은 조각(원문 발췌, ★=사람근거) | 판정 O/X | 메모 |
|---|---|---|---|---|---|
| dev-06 | 고시가 격납건물 텐돈·구조검사에 준용하는 미국 규제지침은? | RG 1.90 준용 | ★kr-notice p1::007(top1): “격납건물의 텐돈 및 구조검사에 대해서 미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide) 1.90을 준용하고” | O | 고시 원문에 준용 지침이 명시돼 있다. |
| dev-09 | RG 1.174가 PRA 불확실성 처리로 참조하는 NUREG는? | NUREG-1855 | ★rg-1.174 p2::006(top2): “NUREG-1855, Revision 1” / rg-1.174 p30::152: “NUREG-1855 provides acceptable guidance on the treatment of uncertainties in risk-informed decisionmaking.” | O | 맞는 문서에 PRA 불확실성 처리의 참조 지침이 명시돼 있다. |
| dev-10 | RG 1.90은 어떤 격납구조물 ISI를 다루나? | 그라우트 텐돈 프리스트레스트 콘크리트 격납구조물 | rg-1.90 p3::014: “This guide is for the ISI of containment struct ures that have grouted tendons” / p2::012: “The ISI of prestressed concrete containment structur es is necessary” | O | 같은 문서의 두 조각을 함께 보면 그라우트 텐돈을 쓰는 프리스트레스트 콘크리트 격납구조물임을 확인할 수 있다. |
| dev-11 | RG 1.28이 다루는 주제는? | 설계·건설 품질보증 프로그램 기준 | rg-1.28 p4::015: “Part I describes the requirements for quality assurance programs for nuclear facilities.” / “These work activities include, but are not limited to, management, planning, site investigation, design, computer software use, commercia l - grade dedication, procurement, fabrication, installation, inspection, and testing.” | O | 품질보증 프로그램 요구사항과 설계·제작·설치 등의 적용 활동이 명시돼 있다. 기존 요약의 QA 주제가 약하다는 평가는 원문과 다르다. |
| dev-12 | RG 1.200이 다루는 주제는? | 리스크 정보 활용 PRA 결과 수용성 | rg-1.200 p8::039: “This RG is a supporting document to other NRC RGs that address risk-informed activities.” / “As such, other RGs refer to RG 1.200 in order to ensure the acceptability of the base PRA from which the application-speci fic PRA is derived.” | O | 맞는 문서의 한 조각이 리스크 정보 활용을 위한 PRA 수용성을 담고 있다. 교차문서 잡음 3건은 별도의 정밀도 문제로 남는다. |
| dev-13 | NUREG-1855가 다루는 주제는? | 리스크 정보 활용 의사결정의 PRA 불확실성 처리 지침 | nureg p163::671: “This document provides guidance on how to treat uncertainties associated with PRA in risk-informed decisionmaking.” | O | 맞는 문서의 조각에 주제가 직접 명시돼 있다. |
| dev-16 | RG 1.174가 다루는 변경의 종류는? | 발전소 인허가기준의 리스크 정보 활용 변경 | rg-1.174 p12::052: “Licensee proposals may include several individual ch anges to the licensing basis that have been evaluated and implemented in an integrated fashion.” / “With respect to the overall net change in risk, the NRC staff considers combined change requests” | O | 인허가기준 변경과 그에 따른 리스크를 함께 다루므로 답 핵심을 뒷받침한다. |

## 자동 통과 10문항 (exact id가 top-5 적중, 재채점 불필요)

dev-01, dev-02, dev-03, dev-04, dev-05, dev-07, dev-08, dev-14, dev-15, dev-19.

## 집계

- answerable 17문항 중, (자동 통과 10) + (위 표에서 O 개수) = 적중.
- 새 재현율 = 적중 / 17. D-012의 ≥90%는 17의 90% = 16문항 이상(= 7건 중 6건 이상 O 필요).
- **확정 집계**: 사용자 확인·승인을 받은 O 7건으로, (자동 통과 10) + 7 = 17/17(100%)이다. D-012의 검색 재현율 기준 ≥90%를 충족한다. 이 재채점 결과만으로 연속 2회 dev 충족이나 holdout 개봉 조건 전체의 충족을 의미하지 않는다.
- **주의**: dev-11은 원문에 품질보증 프로그램과 적용 활동이 명시돼 있다. dev-12는 답을 담은 조각이 있어 O지만 교차문서 잡음이 남으므로, Part 5에서 틀린 문서 근거를 답에 끌어오는지 확인해야 한다.

## unanswerable 4문항 (재현율 집계 제외)

dev-17, dev-18, dev-20, dev-21. 이들은 "판단할 수 없음"이 정답이라 Part 4·5에서 그 경로가 작동하는지로 따로 본다.
