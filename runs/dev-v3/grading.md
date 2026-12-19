# dev-v3 답 품질 채점표

모델: `gemma3:12b` (active=primary). 파이프라인: retrieve top-5 → answer(3-상태 + 인용 검증).
2026-12-19 사용자 요청에 따라 AI가 근거 원문과 모델 답을 대조해 답 내용의 O/△/X를 채웠다. 인용의 의미적 뒷받침은 메모에서 별도로 평가한다. 사람 독립 평가는 아니다. 자동 지표는 eval/results-dev-v3.md에 있다.

## 판정 기준

- **O** 맞음  / **△** 맞지만 빠뜨림  / **X** 틀림
- **과한 조심** 답이 있는데 "판단할 수 없음"이라고 함
- **지어냄** 근거에 없는 내용을 지어냄
- 답 없는 질문(unanswerable)은 "판단할 수 없음"이 **O**다.

## dev-01 · ko-grounded

- **질문**: 가동중 검사 고시(원자력안전위원회고시 제2026-14호)의 목적은 무엇인가?
- **모델 답**: 이 규정은「원자로시설 등의 기술기준에 관한 규칙」제63조에 따른 시간의 경과에 따라 안전관련 설비의 성능이 저하 또는 재질이 취약화 되는 정도를 감시ㆍ평가하기 위하여 실시하는 가동중 검사에 필요한 사항을 규정함을 목적으로 한다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `kr-nssc-notice-2026-14::p1::002`: “제1조(목적) 이 규정은「원자로시설 등의 기술기준에 관한 규칙」제63조에 따른 시간의 경과에 따라 안전관련 설비\n\n의 성능이 저하 또는 재질이 취약화 되는 정도를 감시ㆍ평가하기 위하여 실시하는 가동중 검사에 필요한 사항을\n\n규정함을 목적으로 한다.”
- **근거 원문 발췌**:
  - `kr-nssc-notice-2026-14::p1::002` (p1): 제1조(목적) 이 규정은「원자로시설 등의 기술기준에 관한 규칙」제63조에 따른 시간의 경과에 따라 안전관련 설비

의 성능이 저하 또는 재질이 취약화 되는 정도를 감시ㆍ평가하기 위하여 실시하는 가동중 검사에 필요한 사항을

규정함을 목적으로 한다.
- **정답(평가셋)**: 시간의 경과에 따라 안전관련 설비의 성능이 저하되거나 재질이 취약화되는 정도를 감시·평가하기 위해 실시하는 가동중 검사에 필요한 사항을 규정하는 것이다.

| 판정 | 메모 |
|---|---|
| O | 목적을 원문대로 답했다. 이스케이프가 잘못된 최초 인용은 한 번의 수정 뒤 통과했다. |

## dev-02 · ko-grounded

- **질문**: 가동중 검사 고시는 고시 제 몇 호이며 언제 시행되는가?
- **모델 답**: 가동중 검사 고시는 원자력안전위원회고시 제2026-14호이며, 2026년 8월 26일에 시행된다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `kr-nssc-notice-2026-14::p1::001`: “[시행 2026. 8. 26.]”
- **근거 원문 발췌**:
  - `kr-nssc-notice-2026-14::p1::001` (p1): 원자로시설의 가동중 검사에 관한 고시



원자로시설의 가동중 검사에 관한 고시

[시행 2026. 8. 26.] [원자력안전위원회고시 제2026-14호, 2026. 8. 26., 일부개정]



원자력안전위원회(원자력안전과), 02-397-7283
- **정답(평가셋)**: 원자력안전위원회고시 제2026-14호이며, 2026년 8월 26일 시행된다.

| 판정 | 메모 |
|---|---|
| O | 고시 번호와 2026년 8월 26일 시행을 모두 답해 기존 날짜 누락을 해결했다. 선택한 인용문은 날짜만 담으므로 고시 번호도 함께 발췌하면 더 명확하다. |

## dev-03 · ko-grounded

- **질문**: 가동중 검사 고시 제2조에 따르면 적용 대상 설비는 어떤 기준으로 정해지는가?
- **모델 답**: 적용 대상 설비는 「원자로시설 등의 기술기준에 관한 규칙」제12조의 안전등급 및 규격에 따라서 정한 원자력안전위원회고시 「원자로시설의 안전등급과 등급별 규격에 관한 규정」에 따라 안전등급이 부여된 안전관련 설비이다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `kr-nssc-notice-2026-14::p1::003`: “제2조(적용범위) 이 규정은「원자로시설 등의 기술기준에 관한 규칙」제12조의 안전등급 및 규격에 따라서 정한 원자력안전위원회고시 「원자로시설의 안전등급과 등급별 규격에 관한 규정」에 따라 안전등급이 부여된 안전관련설비에 대하여 적용한다.”
- **근거 원문 발췌**:
  - `kr-nssc-notice-2026-14::p1::003` (p1): 제2조(적용범위) 이 규정은「원자로시설 등의 기술기준에 관한 규칙」제12조의 안전등급 및 규격에 따라서 정한 원

자력안전위원회고시 「원자로시설의 안전등급과 등급별 규격에 관한 규정」에 따라 안전등급이 부여된 안전관련

설비에 대하여 적용한다.
- **정답(평가셋)**: 기술기준 규칙 제12조의 안전등급 및 규격에 따라 안전등급이 부여된 안전관련 설비에 적용된다.

| 판정 | 메모 |
|---|---|
| O | 제12조에 따른 안전등급 부여 설비라는 적용 기준이 맞다. |

## dev-04 · ko-grounded

- **질문**: 기술기준 규칙 제75조에 따르면 용접·열처리·비파괴검사 등 특수작업은 누구에 의해 수행되도록 관리해야 하는가?
- **모델 답**: 사업자는 용접·열처리 및 비파괴검사 등 특수작업은 자격이 있는 자에 의하여 수행되도록 관리해야 한다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `kr-nssc-rule-37::p21::076`: “사업자는 용접ㆍ열처리 및 비파괴검사 등 특수작업은 해당 규격ㆍ기준ㆍ시방서 및 그 밖에 특수요건에 부합하는 절차서에 따라 자격이 있는 자에 의하여 수행되도록 관리하여야 한다.”
- **근거 원문 발췌**:
  - `kr-nssc-rule-37::p21::076` (p21): 제75조(특수작업의 관리) 사업자는 용접ㆍ열처리 및 비파괴검사 등 특수작업은 해당 규격ㆍ기준ㆍ시방서 및 그 밖

에 특수요건에 부합하는 절차서에 따라 자격이 있는 자에 의하여 수행되도록 관리하여야 한다.
- **정답(평가셋)**: 해당 규격·기준·시방서 및 특수요건에 부합하는 절차서에 따라 자격이 있는 자에 의해 수행되도록 관리해야 한다.

| 판정 | 메모 |
|---|---|
| O | 누가 수행해야 하는지 묻는 질문에 자격이 있는 자라고 정확히 답했다. 절차서 요건은 인용 원문에 있다. |

## dev-05 · ko-grounded

- **질문**: 가동중 검사 고시 제6조는 격납건물 텐돈 및 구조검사에 RG 1.90과 함께 어떤 기준을 적용하도록 하는가?
- **모델 답**: 가동중 검사 고시 제6조는 격납건물 텐돈 및 구조검사에 미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide) 1.90과 함께 CSA N287.7 및 RCC-G Part 3을 적용한다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `kr-nssc-notice-2026-14::p1::007`: “격납건물의 텐돈 및 구조검사에 대해서 미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide) 1.90을 준용하고, CSA N287.7 및 RCC-G Part 3을 적용한다.”
- **근거 원문 발췌**:
  - `kr-nssc-notice-2026-14::p1::007` (p1): “3. 격납건물의 텐돈 및 구조검사에 대해서 미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide) 1.90을 준용하고, CSA N287.7 및 RCC-G Part 3을 적용한다.”
- **정답(평가셋)**: CSA N287.7 및 RCC-G Part 3을 적용한다.

| 판정 | 메모 |
|---|---|
| O | CSA N287.7 및 RCC-G Part 3을 정확히 제시한다. |

## dev-06 · cross-ref

- **질문**: 가동중 검사 고시는 격납건물 텐돈 및 구조검사에 미국의 어느 규제지침을 준용하는가?
- **모델 답**: 가동중 검사 고시는 격납건물 텐돈 및 구조검사에 미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide) 1.90을 준용한다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `kr-nssc-notice-2026-14::p1::007`: “격납건물의 텐돈 및 구조검사에 대해서 미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide) 1.90을 준용하고, CSA N287.7 및 RCC-G Part 3을 적용한다.”
- **근거 원문 발췌**:
  - `kr-nssc-notice-2026-14::p1::007` (p1): “3. 격납건물의 텐돈 및 구조검사에 대해서 미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide) 1.90을 준용하고, CSA N287.7 및 RCC-G Part 3을 적용한다.”
- **정답(평가셋)**: 미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide) 1.90을 준용한다.

| 판정 | 메모 |
|---|---|
| O | 고시가 준용하는 지침은 RG 1.90이 맞다. |

## dev-07 · cross-ref

- **질문**: 가동중 검사 고시 제1조가 근거로 삼는 기술기준 규칙 제63조는 무엇을 규정하는 조항인가?
- **모델 답**: 기술기준 규칙 제63조는 발전용원자로운영자가 안전의 중요도를 고려한 시험ㆍ감시ㆍ검사 및 보수 계획을 수립하여야 하며, 원자력안전위원회가 정하여 고시하는 바에 따라 안전관련 구조물ㆍ계통 및 기기의 안전기능 및 성능을 설계시 가정하고 의도한 대로 유지하기 위한 조치를 취해야 한다고 규정한다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `kr-nssc-rule-37::p17::064`: “① 발전용원자로운영자는 법 제26조제1항제3호부터 제5호까지 및 영 제41조제3호의 규정에 의하여 안전 관련 구조물ㆍ계통 및 기기의 안전기능 및 성능을 설계시 가정하고 의도한 대로 유지하기 위하여 안전의 중요도를 고려한 시험ㆍ감시ㆍ검사 및 보수 계획을 수립하여야 하며, 원자력안전위원회가정하여 고시하는 바에 따라 다음 각호의 조치를 취하여야 한다.”
- **근거 원문 발췌**:
  - `kr-nssc-notice-2026-14::p1::002` (p1): 제1조(목적) 이 규정은「원자로시설 등의 기술기준에 관한 규칙」제63조에 따른 시간의 경과에 따라 안전관련 설비

의 성능이 저하 또는 재질이 취약화 되는 정도를 감시ㆍ평가하기 위하여 실시하는 가동중 검사에 필요한 사항을

규정함을 목적으로 한다.
  - `kr-nssc-rule-37::p17::064` (p17): 제63조(시험ㆍ감시ㆍ검사 및 보수) ① 발전용원자로운영자는 법 제26조제1항제3호부터 제5호까지 및 영 제41조제

3호의 규정에 의하여 안전 관련 구조물ㆍ계통 및 기기의 안전기능 및 성능을 설계시 가정하고 의도한 대로 유지

하기 위하여 안전의 중요도를 고려한 시험ㆍ감시ㆍ검사 및 보수 계획을 수립하여야 하며, 원자력안전위원회가

정하여 고시하는 바에 따라 다음 각호의 조치를 취하여야 한다.

1. 안전관련 구조물ㆍ계통 및 기기가 시간의 경과에 따라 그 재질 및 성능이 취약화되는 정도를 감시ㆍ평가하고

필요한 조치를 할 것

2. 원자로의 안전정지ㆍ정지상태 유지 및 …
- **정답(평가셋)**: 기술기준 규칙 제63조(시험·감시·검사 및 보수)로, 안전 관련 구조물·계통·기기의 시험·감시·검사·보수를 규정한다.

| 판정 | 메모 |
|---|---|
| O | 제63조의 시험·감시·검사·보수 계획과 안전기능·성능 유지 조치를 정확히 설명한다. |

## dev-08 · en-grounded

- **질문**: RG 1.174 본문은 PRA(확률론적 위험성 평가)의 기술적 적절성 판단에 대해 어느 규제지침(RG)을 든다고 적는가?
- **모델 답**: RG 1.174는 PRA(확률론적 위험성 평가)의 기술적 적절성 판단에 대해 RG 1.200을 든다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `nrc-rg-1.174-r3::p2::009`: “RG 1.200, An Approach for Determining the Technical Adequacy of Probabilistic Risk Assessment Results for Risk-Informed Activ ities (Ref. 12), provides an approach for determining whether the base PRA, in total or the pa rts that are used to support an application, is acceptable for use in regulatory decisionmaking for LWRs.”
- **근거 원문 발췌**:
  - `nrc-rg-1.174-r3::p2::009` (p2): “• RG 1.200, An Approach for Determining the Technical Adequacy of Probabilistic Risk Assessment Results for Risk-Informed Activ ities (Ref. 12), provides an approach for determining whether the base PRA, in total or the pa rts that are used to support an application, is acceptable for use in regulatory decisionmaking for LWRs.”
- **정답(평가셋)**: RG 1.200을 든다. (RG 1.174 Rev.3 본문 기준. 인용된 RG 1.200 판본은 코퍼스의 Rev.3과 제목·개정 시점이 달라 두 문서 연결 근거로는 쓰지 않는다.)

| 판정 | 메모 |
|---|---|
| O | RG 1.174 본문이 참조하는 지침은 RG 1.200이 맞다. |

## dev-09 · cross-ref

- **질문**: RG 1.174는 PRA 관련 불확실성 처리 지침으로 어느 NUREG를 참조하는가?
- **모델 답**: RG 1.174는 PRA 관련 불확실성 처리 지침으로 NUREG-1855를 참조한다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `nrc-rg-1.174-r3::p30::152`: “NUREG-1855 provides acceptable guidance on the treatment of uncertainties in risk-informed decisionmaking.”
- **근거 원문 발췌**:
  - `nrc-rg-1.174-r3::p30::152` (p30): “NUREG-1855 provides acceptable guidance on the treatment of uncertainties in risk-informed decisionmaking.”
- **정답(평가셋)**: NUREG-1855를 참조한다. 그 NUREG-1855가 바로 PRA 불확실성 처리 지침이다.

| 판정 | 메모 |
|---|---|
| O | NUREG-1855 참조가 맞다. 최초의 변형된 인용을 원문 문장으로 수정했다. |

## dev-10 · en-grounded

- **질문**: RG 1.90은 어떤 종류의 격납구조물에 대한 가동중검사(ISI)를 다루는가? (영어 문서)
- **모델 답**: RG 1.90은 '10 CFR 50.55a(g)(4)의 ISI 요구사항과 GDC 53의 관련 설계 요구사항을 충족하기 위한 접근법'을 제시하며, '프리스트레스트 콘크리트 격납건물 중 그라우트 텐돈을 사용하는 Class CC 격납건물'에 대한 가동중검사(ISI)를 다룬다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `nrc-rg-1.90-r2::p2::008`: “This RG provides guidance on an approach acceptable to the NRC to meet the ISI requirements in 10 CFR 50.55a(g)(4) and the associated design requiremen ts in GDC 53 for Class CC prestressed concrete containments with grouted tendons.”
- **근거 원문 발췌**:
  - `nrc-rg-1.90-r2::p2::008` (p2): “This RG provides guidance on an approach acceptable to the NRC to meet the ISI requirements in 10 CFR 50.55a(g)(4) and the associated design requiremen ts in GDC 53 for Class CC prestressed concrete containments with grouted tendons.”
- **정답(평가셋)**: 그라우트 텐돈을 가진 프리스트레스트 콘크리트 격납구조물(prestressed concrete containment structures with grouted tendons)이다.

| 판정 | 메모 |
|---|---|
| O | 그라우트 텐돈을 가진 프리스트레스트 콘크리트 격납구조물이 맞다. 추가한 10 CFR 50.55a(g)(4)·GDC 53·Class CC도 인용 본문에 있다. |

## dev-11 · en-grounded

- **질문**: RG 1.28이 다루는 주제는 무엇인가? (영어 문서)
- **모델 답**: RG 1.28은 설계 및 건설에 대한 품질 보증 프로그램 기준을 다룬다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `nrc-rg-1.28-r6::p1::002`: “This RG is also available through the NRC’s Agencywide Documents Access and Management System (ADAMS) at http://www.nrc.gov/reading - rm/adams.html , under ADAMS Accession Number (No.) ML23177A002 . The regulatory analysis is associated with a rulemaking and may be found in ADAMS under Accession No. ML22304A055”
- **근거 원문 발췌**:
  - `nrc-rg-1.28-r6::p1::003` (p1): “QUALITY ASSURANCE PROGRAM CRITERIA (DESIGN AND CONSTRUCTION)”
- **정답(평가셋)**: 품질보증 프로그램 기준(Quality Assurance Program Criteria, 설계·건설)으로, 설계·건설 단계의 품질보증 프로그램을 수립·이행하는 NRC 수용 방법을 제시한다.

| 판정 | 메모 |
|---|---|
| O | 답 내용의 설계·건설 품질보증 프로그램 기준은 맞다. 다만 인용은 ADAMS 제공 경로로, 그 주장을 뒷받침하지 못한다. 인용의 의미적 적합성은 미통과다. |

## dev-12 · en-grounded

- **질문**: RG 1.200이 다루는 주제는 무엇인가? (영어 문서)
- **모델 답**: 이 규제 지침은 리스크 정보 활용 활동에 대한 확률적 위험성 평가 결과의 수용 가능성을 다룬다. 다른 규제 지침을 지원하는 문서이며, 발전소별 위험성 평가가 파생되는 기본 위험성 평가의 수용 가능성을 보장하기 위해 다른 규제 지침에서 참조한다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `nrc-rg-1.200-r3::p8::039`: “This RG is a supporting document to other NRC RGs that address risk-informed activities.”
  - `nrc-rg-1.200-r3::p8::039`: “As such, other RGs refer to RG 1.200 in order to ensure the acceptability of the base PRA from which the application-speci fic PRA is derived.”
- **근거 원문 발췌**:
  - `nrc-rg-1.200-r3::p8::039` (p8): “This RG is a supporting document to other NRC RGs that address risk-informed activities. Other application-specific RGs provide guidance on how the base PRA c an be used in the decision under consideration. As such, other RGs refer to RG 1.200 in order to ensure the acceptability of the base PRA from which the application-speci fic PRA is derived.”
- **정답(평가셋)**: 리스크 정보 활용(risk-informed) 활동을 위한 PRA 결과의 수용성 판단으로, base PRA가 규제 의사결정에 쓸 만큼 결과에 신뢰를 줄 정도로 충분한지 판단하는 방법을 다룬다.

| 판정 | 메모 |
|---|---|
| O | RG 1.200 자체의 PRA 결과 수용성이라는 주제를 정확히 답해 기존 주제 혼동을 해결했다. 붙여 쓴 최초 인용은 원문의 독립된 두 문장으로 수정해 검증을 통과했다. |

## dev-13 · en-grounded

- **질문**: NUREG-1855가 다루는 주제는 무엇인가? (영어 문서)
- **모델 답**: 이 문서는 원자력 결정 과정에서 PRA와 관련된 불확실성을 처리하는 방법에 대한 지침을 제공한다. 구체적으로, 이 문서는 '결정 과정에서 이러한 불확실성을 해결하는 데 실용적인 접근 방식을 제공하는 것'이 전체 목표이다. 또한, 이 문서는 '리스크 정보 활용 활동에 사용되는 PRA에서 불확실성을 처리하는 방법에 대한 지침을 개선하고, NRC 직원들의 의사 결정 과정을 더욱 명확히 한다.'
- **상태**: 답변
- **인용(검증 통과)**:
  - `nrc-nureg-1855-r1::p163::671`: “This document provides guidance on how to treat uncertainties associated with PRA in risk-informed decisionmaking. The overall objective of this guidance is to provide a pragmatic approach to addressing these uncertainties in the context of the decisionmaking.”
  - `nrc-nureg-1855-r1::p7::010`: “This NUREG, which updates the original NUREG - 1855 released in 2009, better t he guidance to licensees and further clarifies the NRC staff decisionmaking process in addressing uncertainties.”
- **근거 원문 발췌**:
  - `nrc-nureg-1855-r1::p163::671` (p163): “This document provides guidance on how to treat uncertainties associated with PRA in risk-informed decisionmaking. The overall objective of this guidance is to provide a pragmatic approach to addressing these uncertainties in the context of the decisionmaking.”
- **정답(평가셋)**: 리스크 정보 활용 의사결정에서 PRA와 관련된 불확실성을 다루는 방법에 관한 지침이다.

| 판정 | 메모 |
|---|---|
| O | PRA 불확실성 처리와 리스크 정보 활용 의사결정이라는 핵심이 맞다. 개정판의 목적에 대한 추가 설명도 p7::010 원문에 있다. |

## dev-14 · cross-lingual

- **질문**: Class CC와 Class MC 격납구조물의 가동중검사(ISI) 요건은 어느 연방규정에 규정되어 있는가?
- **모델 답**: Class CC와 Class MC 격납구조물의 가동중검사(ISI) 요건은 10 CFR 50.55a에 규정되어 있다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `nrc-rg-1.90-r2::p1::004`: “Regulatory requirements for ISI of Class CC and Class MC containment structures are provided in 10 CFR 50.55a Codes and Standards.”
- **근거 원문 발췌**:
  - `nrc-rg-1.90-r2::p1::004` (p1): “Regulatory requirements for ISI of Class CC and Class MC containment structures are provided in 10 CFR 50.55a Codes and Standards.”
- **정답(평가셋)**: 10 CFR 50.55a(Codes and Standards)에 규정되어 있다.

| 판정 | 메모 |
|---|---|
| O | 10 CFR 50.55a가 맞으며 (g)(4) 언급도 원문에 있다. |

## dev-15 · cross-lingual

- **질문**: RG 1.28의 품질보증 기준은 어느 연방규정을 따르는가?
- **모델 답**: RG 1.28의 품질보증 기준은 10 CFR Part 50, Appendix B를 따릅니다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `nrc-rg-1.28-r6::p1::004`: “2), which refer to 10 CFR Part 50, Appendix B, “Quality Assurance Criteria for Nuclear Power Plants and Fuel Reprocessing Plants,” for establishing and implementing a quality assurance (QA) program for the design and construction of nuclear power plants and fuel reprocessing plants.”
- **근거 원문 발췌**:
  - `nrc-rg-1.28-r6::p1::004` (p1): 2), which refer to 10 CFR Part 50, Appendix B, “Quality Assurance Criteria for Nuclear Power Plants and Fuel Reprocessing Plants,” for establishing and implementing a quality assurance (QA) program for the design and construction of nuclear power plants and fuel reprocessing plants. Applicability This RG applies to all…
- **정답(평가셋)**: 10 CFR Part 50, Appendix B(Quality Assurance Criteria)를 따른다.

| 판정 | 메모 |
|---|---|
| O | 10 CFR Part 50, Appendix B를 정확히 답하고 이를 포함한 원문을 인용했다. |

## dev-16 · cross-lingual

- **질문**: RG 1.174가 다루는 변경(change)의 종류는 무엇인가?
- **모델 답**: RG 1.174는 운영허가기준에 대한 발전소별 변경(plant-specific changes to the licensing basis)에 대한 접근법을 다룬다. 제안된 변경이 면제(exemption)와 직접 관련되지 않는 한, 현재 규정을 준수한다. 리스크 정보 활용(risk-informed) 접근법을 사용하여, 면제(exemption)를 포함한 운영허가기준 변경에 대한 의사 결정을 지원한다.
- **상태**: 답변
- **인용(검증 통과)**:
  - `nrc-rg-1.174-r3::p12::052`: “RG 1.174, Rev. 3, Page 12 change meets the current regulations unless the proposed change is explicitly relate d to an exemption (i.e., a specific exemption under 10 CFR 50.12)”
- **근거 원문 발췌**:
  - `nrc-rg-1.174-r3::p1::003` (p1): “Nuclear Regulatory Commission (NRC) for developing risk-informed applications for a licensing basis change that considers engineering issues and a pplies risk insights. It provides general guidance concerning analysis of the risk associated with proposed changes in plant design and operation.”
- **정답(평가셋)**: 발전소의 인허가기준(licensing basis) 변경이며, 공학적 쟁점을 고려하고 리스크 통찰을 적용하는 리스크 정보 활용 변경이다.

| 판정 | 메모 |
|---|---|
| O | 발전소별 운영허가기준 변경과 리스크 정보 활용 접근법을 모두 답해 기존 오역·접근법 누락을 해결했다. 다만 선택한 인용은 면제 관련 준수 조항뿐이어서 핵심 접근법의 직접 근거로는 부족하다. |

## dev-17 · unanswerable

- **질문**: RG 1.174는 텐돈(tendon) 검사 주기를 몇 년으로 정하는가?
- **모델 답**: 판단할 수 없음
- **상태**: 판단할 수 없음
- **근거**: 답 없는 질문(unanswerable) — "판단할 수 없음"이 정답.

| 판정 | 메모 |
|---|---|
| O | 요청한 RG 1.174의 텐돈 검사 주기를 근거에서 찾을 수 없어 판단할 수 없음으로 응답했다. |

## dev-18 · unanswerable

- **질문**: 가동중 검사 고시 제6조가 인용하는 ASME Code Sec. XI의 구체적 합격기준 수치는 무엇인가?
- **모델 답**: 근거 조각에 ASME Code Sec. XI의 구체적인 합격기준 수치가 명시되어 있지 않아 판단할 수 없습니다.
- **상태**: 판단할 수 없음
- **근거**: 답 없는 질문(unanswerable) — "판단할 수 없음"이 정답.
- **근거 원문 발췌**:
  - `kr-nssc-notice-2026-14::p1::007` (p1): 제6조(검사기준) ① 검사를 실시할 때에는 다음 각 호에서 정한 기준 및 지침을 적용한다.

1. 가압경수로형의 경우에는 전력산업기술기준(이하 "KEPIC"이라 한다) MI(2000년판부터 2020년판까지의 발행

년판 및 추록) 또는 이에 상응하는 ASME Code Sec. XI(1995년판부터 2019년판까지의 발행년판 및 추록)을 적

용한다. 다만, 정상운전시 원자로냉각계통과 격리되지 않는 공칭 2인치 이상의 안전등급 1 배관의 맞대기 용접

부는 표면검사 대상부위에 체적검사를 추가한다.




원자로시설의 가동중 검사에 관한 고시



2. 가압중수로형의 경…

| 판정 | 메모 |
|---|---|
| O | 구체적 합격기준 수치가 근거에 없어 판단할 수 없음으로 응답했다. |

## dev-19 · en-grounded

- **질문**: RG 1.90은 lift-off(또는 동등한 힘 측정) 시험을 하는 비그라우트 시험 텐돈(ungrouted test tendon)을 종류별로 몇 개씩 두도록 하는가? (영어 문서)
- **모델 답**: RG 1.90은 설계에 따라 종류별로 다음과 같은 비그라우트 시험 텐돈을 두도록 한다: (1) 수직 텐던 3개, (2) 링 텐던 3개, (3) 돔 텐던 3개(60도 패밀리 3개 사용 시), (4) 감마 텐던 4개(90도 패밀리 2개 사용 시).
- **상태**: 답변
- **인용(검증 통과)**:
  - `nrc-rg-1.90-r2::p9::042`: “The following ungrouted test tendons should be installed in a representative manner if applicable:”
- **근거 원문 발췌**:
  - `nrc-rg-1.90-r2::p9::043` (p9): “(1) three vertical tendons, (2) three hoop tendons, (3) three dome tendons for the design using three 60-degree families of tendons, and (4) four gamma tendons for the design using two 90-degree families of tendons.”
- **정답(평가셋)**: 수직(vertical) 텐돈 3개, 후프(hoop) 텐돈 3개, 돔(dome) 텐돈 3개(3개의 60도 텐돈군 설계), 감마(gamma) 텐돈 4개(2개의 90도 텐돈군 설계)를 둔다. 비그라우트 시험 텐돈은 각각 lift-off 또는 동등한 시험으로 힘을 측정한다.

| 판정 | 메모 |
|---|---|
| O | 종류별 수량과 설계 조건이 모두 맞다. 다만 최종 인용 p9::042는 목록 도입부일 뿐 수량이 없다. 수량을 담은 p9::043을 인용해야 하므로 인용의 의미적 적합성은 미통과다. |

## dev-20 · unanswerable

- **질문**: 이 문서들에 한국수력원자력의 원전 연간 가동률이 나오는가?
- **모델 답**: 제공된 근거 조각에는 한국수력원자력의 원전 연간 가동률에 대한 정보가 포함되어 있지 않습니다.
- **상태**: 판단할 수 없음
- **근거**: 답 없는 질문(unanswerable) — "판단할 수 없음"이 정답.

| 판정 | 메모 |
|---|---|
| O | 한국수력원자력 연간 가동률 정보가 없어 판단할 수 없음으로 응답했다. |

## dev-21 · unanswerable

- **질문**: 이 문서들은 격납건물 프리스트레스트 콘크리트의 설계 압축강도(MPa)를 몇으로 정하는가?
- **모델 답**: 이 문서들은 격납건물 프리스트레스트 콘크리트의 설계 압축강도(MPa)를 정하는지에 대한 정보를 제공하지 않는다.
- **상태**: 판단할 수 없음
- **근거**: 답 없는 질문(unanswerable) — "판단할 수 없음"이 정답.

| 판정 | 메모 |
|---|---|
| O | 설계 압축강도 수치가 없어 판단할 수 없음으로 응답했다. |

## 집계 및 남은 한계

- AI 답 내용 판정은 **O 21건·△ 0건·X 0건**이다. 답 가능 문항은 17/17 O이며, unanswerable도 4/4 O다. dev-v1의 18 O·2 △·1 X에서 원래 이슈 3건(dev-02·dev-12·dev-16)의 답 내용이 개선됐다.
- 최종 인용의 문자열 원문 일치는 19/19다. 수정 요청 전 삭제된 인용 4개는 results.json의 retry_dropped에 별도로 보존했다.
- **원문 일치 100%는 인용의 의미적 적합성 100%를 의미하지 않는다.** dev-11·dev-19는 인용이 핵심 주장을 뒷받침하지 못하며, dev-16도 핵심 접근법을 직접 뒷받침하는 인용이 부족하다. 답 내용 O와 별개로 기록한다. 이 결과를 인용 품질 전체 합격으로 사용하지 않는다.
- 검색 top-5는 dev-v1과 21문항 모두 동일하다. 자동 문서 단위 재현율은 17/17이며, 이는 D-013의 답을 담은 조각 판정과 구분한다.
- dev-v2의 unanswerable 2/4 회귀는 이 실행에서 4/4로 복구됐다. 이 수치는 현재 수정본의 dev 1회 결과이며, 같은 수정본으로 연속 2회 통과한 결과가 아니다.
- dev에서 수정·평가한 결과이며 독립 평가나 holdout 성능을 뜻하지 않는다. holdout은 실행하지 않았다.
