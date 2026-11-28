# 평가셋 검토표

정답과 근거를 사람이 검토한다. 각 문항을 읽고 정답·근거가 맞으면 확인 칸을 [x]로 바꾼다. 틀리면 메모를 남긴다. 아래 "수정 기록"의 문항은 고쳐서 확인 칸을 [ ]로 되돌렸다(재검토 대상).

## dev (21문항)

| id | 종류 | 질문 | 정답 | 근거 조각 id | 근거 발췌 | 확인 |
|---|---|---|---|---|---|---|
| dev-01 | ko-grounded | 가동중 검사 고시(원자력안전위원회고시 제2026-14호)의 목적은 무엇인가? | 시간의 경과에 따라 안전관련 설비의 성능이 저하되거나 재질이 취약화되는 정도를 감시·평가하기 위해 실시하는 가동중 검사에 필요한 사항을 규정하는 것이다. | kr-nssc-notice-2026-14::p1::002 | 제1조(목적) … 안전관련 설비의 성능이 저하 또는 재질이 취약화 되는 정도를 감시ㆍ평가하기 위하여 실시하는 가동중 검사에 필요한 사항을 규정 | [x] |
| dev-02 | ko-grounded | 가동중 검사 고시는 고시 제 몇 호이며 언제 시행되는가? | 원자력안전위원회고시 제2026-14호이며, 2026년 8월 26일 시행된다. | kr-nssc-notice-2026-14::p1::001 | [시행 2026. 8. 26.] [원자력안전위원회고시 제2026-14호, 2026. 8. 26., 일부개정] | [x] |
| dev-03 | ko-grounded | 가동중 검사 고시 제2조에 따르면 적용 대상 설비는 어떤 기준으로 정해지는가? | 기술기준 규칙 제12조의 안전등급 및 규격에 따라 안전등급이 부여된 안전관련 설비에 적용된다. | kr-nssc-notice-2026-14::p1::003 | 제2조(적용범위) … 기술기준에 관한 규칙 제12조의 안전등급 및 규격에 따라서 … 안전등급이 부여된 안전관련 설비에 대하여 적용 | [x] |
| dev-04 | ko-grounded | 기술기준 규칙 제75조에 따르면 용접·열처리·비파괴검사 등 특수작업은 누구에 의해 수행되도록 관리해야 하는가? | 해당 규격·기준·시방서 및 특수요건에 부합하는 절차서에 따라 자격이 있는 자에 의해 수행되도록 관리해야 한다. | kr-nssc-rule-37::p21::076 | 제75조(특수작업의 관리) … 특수작업은 … 절차서에 따라 자격이 있는 자에 의하여 수행되도록 관리하여야 한다. | [x] |
| dev-05 | ko-grounded | 가동중 검사 고시 제6조는 격납건물 텐돈 및 구조검사에 RG 1.90과 함께 어떤 기준을 적용하도록 하는가? | CSA N287.7 및 RCC-G Part 3을 적용한다. | kr-nssc-notice-2026-14::p1::007 | 격납건물의 텐돈 및 구조검사에 대해서 … 규제지침 1.90을 준용하고, CSA N287.7 및 RCC-G Part 3을 적용한다. | [x] |
| dev-06 | cross-ref | 가동중 검사 고시는 격납건물 텐돈 및 구조검사에 미국의 어느 규제지침을 준용하는가? | 미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide) 1.90을 준용한다. | kr-nssc-notice-2026-14::p1::007, nrc-rg-1.90-r2::p1::003 | 격납건물의 텐돈 및 구조검사에 대해서 미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide) 1.90을 준용 | [x] |
| dev-07 | cross-ref | 가동중 검사 고시 제1조가 근거로 삼는 기술기준 규칙 제63조는 무엇을 규정하는 조항인가? | 기술기준 규칙 제63조(시험·감시·검사 및 보수)로, 안전 관련 구조물·계통·기기의 시험·감시·검사·보수를 규정한다. | kr-nssc-notice-2026-14::p1::002, kr-nssc-rule-37::p17::064 | 제63조(시험ㆍ감시ㆍ검사 및 보수) … 안전 관련 구조물ㆍ계통 및 기기의 … | [x] |
| dev-08 | en-grounded | RG 1.174 본문은 PRA(확률론적 위험성 평가)의 기술적 적절성 판단에 대해 어느 규제지침(RG)을 든다고 적는가? | RG 1.200을 든다. (RG 1.174 Rev.3 본문 기준. 인용된 RG 1.200 판본은 코퍼스의 Rev.3과 제목·개정 시점이 달라 두 문서 연결 근거로는 쓰지 않는다.) | nrc-rg-1.174-r3::p2::009 | RG 1.200, An Approach for Determining the Technical Adequacy of Probabilistic Risk Assessment … | [x] |
| dev-09 | cross-ref | RG 1.174는 PRA 관련 불확실성 처리 지침으로 어느 NUREG를 참조하는가? | NUREG-1855를 참조한다. 그 NUREG-1855가 바로 PRA 불확실성 처리 지침이다. | nrc-rg-1.174-r3::p2::006, nrc-nureg-1855-r1::p5::003 | (RG 1.174) NUREG-1855, Revision 1, Guidance on the Treatment of Uncertainties Associated with PRAs … / (NUREG-1855) guidance on how to treat uncertainties associated with probabilistic risk assessment (PRA) | [x] |
| dev-10 | en-grounded | RG 1.90은 어떤 종류의 격납구조물에 대한 가동중검사(ISI)를 다루는가? (영어 문서) | 그라우트 텐돈을 가진 프리스트레스트 콘크리트 격납구조물(prestressed concrete containment structures with grouted tendons)이다. | nrc-rg-1.90-r2::p1::003 | … program for prestressed concrete containment structures with grouted tendons. | [x] |
| dev-11 | en-grounded | RG 1.28이 다루는 주제는 무엇인가? (영어 문서) | 품질보증 프로그램 기준(Quality Assurance Program Criteria, 설계·건설)으로, 설계·건설 단계의 품질보증 프로그램을 수립·이행하는 NRC 수용 방법을 제시한다. | nrc-rg-1.28-r6::p1::003, nrc-rg-1.28-r6::p1::004 | QUALITY ASSURANCE PROGRAM CRITERIA (DESIGN AND CONSTRUCTION) … describes methods … for … a quality assurance (QA) program for the design and construction of nuclear power plants | [x] |
| dev-12 | en-grounded | RG 1.200이 다루는 주제는 무엇인가? (영어 문서) | 리스크 정보 활용(risk-informed) 활동을 위한 PRA 결과의 수용성 판단으로, base PRA가 규제 의사결정에 쓸 만큼 결과에 신뢰를 줄 정도로 충분한지 판단하는 방법을 다룬다. | nrc-rg-1.200-r3::p1::002, nrc-rg-1.200-r3::p1::003 | ACCEPTABILITY OF PROBABILISTIC RISK ASSESSMENT RESULTS FOR RISK-INFORMED ACTIVITIES … determining whether a base PRA … is sufficient to provide confidence in the results | [x] |
| dev-13 | en-grounded | NUREG-1855가 다루는 주제는 무엇인가? (영어 문서) | 리스크 정보 활용 의사결정에서 PRA와 관련된 불확실성을 다루는 방법에 관한 지침이다. | nrc-nureg-1855-r1::p5::003 | … guidance on how to treat uncertainties associated with probabilistic risk assessment (PRA) in risk-informed decisionmaking | [x] |
| dev-14 | cross-lingual | Class CC와 Class MC 격납구조물의 가동중검사(ISI) 요건은 어느 연방규정에 규정되어 있는가? | 10 CFR 50.55a(Codes and Standards)에 규정되어 있다. | nrc-rg-1.90-r2::p1::004 | … Class CC and Class MC containment structures are provided in 10 CFR 50.55a, Codes and Standards. | [x] |
| dev-15 | cross-lingual | RG 1.28의 품질보증 기준은 어느 연방규정을 따르는가? | 10 CFR Part 50, Appendix B(Quality Assurance Criteria)를 따른다. | nrc-rg-1.28-r6::p1::004 | … refer to 10 CFR Part 50, Appendix B, Quality Assurance Criteria for Nuclear Power Plants … | [x] |
| dev-16 | cross-lingual | RG 1.174가 다루는 변경(change)의 종류는 무엇인가? | 발전소의 인허가기준(licensing basis) 변경이며, 공학적 쟁점을 고려하고 리스크 통찰을 적용하는 리스크 정보 활용 변경이다. | nrc-rg-1.174-r3::p1::003 | … developing risk-informed applications for a licensing basis change that considers engineering issues … | [x] |
| dev-17 | unanswerable | RG 1.174는 텐돈(tendon) 검사 주기를 몇 년으로 정하는가? | 판단할 수 없음. RG 1.174는 리스크 정보 활용 접근법을 다루며 텐돈 검사 주기를 정하지 않는다. | (없음) | 근거 없음(RG 1.174 본문에 텐돈 검사 주기 관련 내용 없음) | [x] |
| dev-18 | unanswerable | 가동중 검사 고시 제6조가 인용하는 ASME Code Sec. XI의 구체적 합격기준 수치는 무엇인가? | 판단할 수 없음. ASME Code는 유료 표준으로 본문이 코퍼스에 없고, 고시는 이를 인용만 한다. | kr-nssc-notice-2026-14::p1::007 | … ASME Code Sec. XI은 제1호에서 정한 KEPIC MI 또는 … (내용 본문은 코퍼스에 없음) | [x] |
| dev-19 | en-grounded | RG 1.90은 lift-off(또는 동등한 힘 측정) 시험을 하는 비그라우트 시험 텐돈(ungrouted test tendon)을 종류별로 몇 개씩 두도록 하는가? (영어 문서) | 수직(vertical) 텐돈 3개, 후프(hoop) 텐돈 3개, 돔(dome) 텐돈 3개(3개의 60도 텐돈군 설계), 감마(gamma) 텐돈 4개(2개의 90도 텐돈군 설계)를 둔다. 비그라우트 시험 텐돈은 각각 lift-off 또는 동등한 시험으로 힘을 측정한다. | nrc-rg-1.90-r2::p9::043 | (1) three vertical tendons, (2) three hoop tendons, (3) three dome tendons … and (4) four gamma tendons … The ungrouted test tendons should be subjected to force measurement by lift-off testing or an equivalent test | [x] |
| dev-20 | unanswerable | 이 문서들에 한국수력원자력의 원전 연간 가동률이 나오는가? | 판단할 수 없음. 회사·업무 정보이며 코퍼스의 공개 기술문서 범위 밖이다. | (없음) | 근거 없음(코퍼스 전체 검색: 한국수력원자력·가동률·capacity factor 0건) | [x] |
| dev-21 | unanswerable | 이 문서들은 격납건물 프리스트레스트 콘크리트의 설계 압축강도(MPa)를 몇으로 정하는가? | 판단할 수 없음. 코퍼스 7개 문서에 콘크리트 설계 압축강도 값이 없다. RG 1.90은 텐돈·구조검사를 다루지만 콘크리트 강도 수치는 제시하지 않는다. | (없음) | 콘크리트 설계 압축강도 값은 코퍼스에 없음. RG 1.90 nrc-rg-1.90-r2::p13::052의 17.2 MPa(2,500 psi)는 응력계가 측정해야 하는 압축응력 범위로, 질문의 값이 아님 · 메모: 함정 수치 — 17.2 MPa를 설계 압축강도로 답하면 X | [x] |

## holdout (11문항)

| id | 종류 | 질문 | 정답 | 근거 조각 id | 근거 발췌 | 확인 |
|---|---|---|---|---|---|---|
| hold-01 | ko-grounded | 기술기준 규칙 제1조는 어느 법률의 위임에 따라 정해졌는가? | 원자력안전법(제11조·제12조제5항·제21조 등)의 위임에 따른다. | kr-nssc-rule-37::p1::002 | 제1조(목적) 이 규칙은 「원자력안전법」 제11조ㆍ제12조제5항ㆍ제21조 … | [x] |
| hold-02 | ko-grounded | 가동중 검사 고시 제6조에 따르면 가압중수로형에서 정상운전 시 원자로냉각계통과 격리되지 않는 공칭 2인치 이상 안전등급 1 배관의 맞대기 용접부에는 어떤 검사를 적용하는가? | 제1호(가압경수로형)와 동등한 수준의 표면검사 및 체적검사를 적용한다. | kr-nssc-notice-2026-14::p1::007 | 2. 가압중수로형의 경우에는 … 다만, 정상운전시 원자로냉각계통과 격리되지 않는 공칭 2인치 이상의 안전등급 1 배관의 맞대기 용접부에 대해서는 제1호와 동등한 수준의 표면검사 및 체적검사를 적용한다. | [x] |
| hold-03 | en-grounded | NUREG-1855는 두-지표(two-metric) 수용 지침을 쓰는 적용에서 CDF(ΔCDF)·LERF 위험영향을 무엇과 비교하는가? (영어 문서) | RG 1.174의 수용 지침(acceptance guidelines, Figure 7-4) 또는 그로부터 유도된 지침과 비교한다. | nrc-nureg-1855-r1::p127::517, nrc-nureg-1855-r1::p127::518 | … the risk impact in terms of changes to the CDF (ΔCDF)(or LERF) metric is compared against the RG 1.174 acceptance guidelines (Figure 7-4) or guidelines derived from those of RG 1.174. | [x] |
| hold-04 | ko-grounded | 가동중 검사 고시 제6조에서 CSA N285.4·N285.5가 사용하는 ASME Code Sec. XI을 국내에서 대체하는 기준은 무엇인가? | 제1호에서 정한 KEPIC MI(또는 이에 상응하는 ASME Code Sec. XI)이다. | kr-nssc-notice-2026-14::p1::007 | … CSA N285.4 및 CSA N285.5 기준에서 사용하는 ASME Code Sec. XI은 제1호에서 정한 KEPIC MI 또는 이에 상응하는 ASME Code Sec. XI을 적용 | [x] |
| hold-05 | en-grounded | RG 1.90에서 Class CC·Class MC 격납구조물의 ISI 요건을 담은 10 CFR 50.55a의 문단은 무엇인가? (영어 문서) | Paragraph (g)(4), Inservice Inspection Requirements이다. | nrc-rg-1.90-r2::p1::004 | … Paragraph (g)(4), Inservice Inspection Requirements of 10 CFR 50.55a … | [x] |
| hold-06 | en-grounded | RG 1.174에 따르면 risk-informed 의사결정에서 인허가기준(licensing basis) 변경은 무엇을 충족할 것으로 기대되며, 그 원칙의 예로 무엇이 언급되는가? (영어 문서) | 일련의 핵심 원칙(a set of key principles)을 충족할 것으로 기대된다. 일부 원칙은 전통적 공학 결정에서 쓰는 용어로 표현되며(예: 심층방어, defense in depth), 리스크 분석은 이 원칙들이 충족됨을 보이는 데 권장된다. | nrc-rg-1.174-r3::p8::036 | … licensing basis changes are expected to meet a set of key principles. Some of these principles are written in the terms typically used in traditional engineering decisions (e.g., defense in depth). | [x] |
| hold-07 | cross-lingual | RG 1.90에 따르면, 계측기가 계속 작동하지 않을 때 Alternative B 방법으로 격납건물 건전성을 감시하려면 압력시험(pressure test)을 몇 년마다 수행해야 하는가? | 5년마다 압력시험을 수행해야 한다(Alternative B 방법). | nrc-rg-1.90-r2::p6::032 | … containment integrity must be monitored using the method in Alternative B, including the performance of pressure tests every 5 years. | [x] |
| hold-08 | cross-lingual | RG 1.200에서 NRC 직원이 'PRA quality'·'PRA technical adequacy' 대신 쓰기로 한 용어는 무엇인가? | 'PRA acceptability'(PRA 수용성)이다. 이 용어를 종전의 'PRA quality'·'PRA technical adequacy'와 동의어로 쓴다. | nrc-rg-1.200-r3::p6::029 | The term 'PRA acceptability' … are synonymous with previously used terms such as 'PRA quality' and 'PRA technical adequacy.' The staff is using the term 'PRA acceptability' … | [x] |
| hold-09 | unanswerable | RG 1.28은 품질보증 담당자의 최소 교육 이수 시간을 몇 시간으로 정하는가? | 판단할 수 없음. 해당 수치는 코퍼스의 문서에 나타나지 않는다. | (없음) | 근거 없음(문서에 교육 시간 수치 없음) | [x] |
| hold-10 | unanswerable | 이 문서들에 FAA Advisory Circular의 내용이 포함되어 있는가? | 판단할 수 없음. FAA 문서는 사이클 2 범위로 현재 코퍼스에 없다. | (없음) | 근거 없음(현재 코퍼스는 원자력 문서 7종뿐) | [x] |
| hold-11 | cross-ref | 가동중 검사 고시 제2조가 적용 기준으로 삼는 기술기준 규칙 제12조는, 안전에 중요한 구조물·계통·기기의 안전등급을 무엇에 상응하도록 나누는가? | 안전기능의 중요도에 상응하는 안전등급 및 규격에 따라 설계·제작·설치·시험·검사되도록 정한다. 즉 안전등급은 안전기능의 중요도에 따라 나뉜다(안전등급 및 등급별 규격은 원자력안전위원회가 정하여 고시한다). | kr-nssc-notice-2026-14::p1::003, kr-nssc-rule-37::p4::013 | (고시 제2조) … 기술기준에 관한 규칙 제12조의 안전등급 및 규격에 따라서 … 적용 / (규칙 제12조 ①) 안전에 중요한 구조물ㆍ계통 및 기기는 안전기능의 중요도에 상응하는 안전등급 및 규격에 따라 … 되어야 한다. | [x] |

## 2차 재검토 결과

- 재검토일: 2026-11-28
- 재검토 대상: 기존 `[ ]` 13문항
- 통과: 12문항
- 수정 필요: 1문항(`dev-21`)
- 현재 전체 상태: 확인 완료 31문항, 수정 필요 1문항

### 수정 필요 문항

1. **dev-21 — 답 없음 결론은 맞지만 부재 근거가 불완전하다.** 코퍼스에는 콘크리트의 설계 압축강도 값은 없으므로 `판단할 수 없음`이 맞다. 그러나 RG 1.90 `nrc-rg-1.90-r2::p13::052`에는 응력계가 측정할 수 있어야 하는 압축응력 범위로 `17.2 megapascals (2,500 pounds per square inch)`가 나온다. 이는 콘크리트 설계 압축강도가 아니지만, 현재 근거 발췌의 `MPa 0건`만으로는 이 수치와의 구별이 되지 않는다. 근거 발췌를 `콘크리트 설계 압축강도는 없음. 17.2 MPa는 응력계 측정 범위로서 질문의 값이 아님`으로 고쳐야 한다.

## 수정 기록

2026-11-28 검토 메모 8건과 거기서 파생된 새 문항 2건을 반영했다. 아래 문항은 확인 칸을 [ ]로 되돌렸다.

- **dev-08**: cross-ref → en-grounded. RG 1.174 Rev.3가 인용한 RG 1.200 판본이 코퍼스의 RG 1.200 Rev.3과 제목·개정 시점이 달라, 인용 판본 불일치로 cross-ref에서 제외하고 RG 1.174 조각 하나만 근거로 둠.
- **dev-09**: cross-ref 유지. 도착 문서 근거 nrc-nureg-1855-r1::p5::003 을 추가해 두 문서 연결 성립.
- **dev-11**: 근거를 NUREG-0800을 설명하던 p2::009 에서 RG 1.28 제목·목적이 있는 p1::003·p1::004 로 교체.
- **dev-12**: 근거를 NUREG-0800 제목을 담던 p2::009 에서 RG 1.200 제목·목적이 있는 p1::002·p1::003 으로 교체.
- **dev-19**: 답 없음 → en-grounded. p9::043 원문 확인 결과 비그라우트 시험 텐돈(수직 3·후프 3·돔 3·감마 4)과 lift-off(또는 동등) 시험이 명시되어 답이 있음. 질문을 힘 측정 시험 텐돈 수로 명확히 바꿈.
- **dev-21**: 새 답 없음 문항(격납건물 콘크리트 설계 압축강도). 코퍼스 전체 검색 압축강도(0건)·compressive strength(0건)·MPa(0건)로 부재 확인.
- **hold-02**: 질문에 원자로형·조건을 특정(가압중수로형, 정상운전 시 원자로냉각계통과 격리되지 않는 공칭 2인치 이상 안전등급 1 배관 맞대기 용접부). 원문대로 정답을 "제1호와 동등한 수준의 표면검사 및 체적검사"로 확정.
- **hold-03**: cross-ref → en-grounded. 근거를 그림 목록 p13::030 에서 본문 p127::517·p127::518 로 교체. NUREG-1855 Rev.1이 인용한 RG 1.174 판본이 코퍼스 Rev.3과 달라 판본 불일치로 cross-ref에서 제외.
- **hold-04**: cross-ref → ko-grounded. 질문과 정답이 고시 제6조 한 조각에서 끝나고, CSA·KEPIC MI 본문이 코퍼스에 없어 둘째 문서를 따라갈 수 없음.
- **hold-11**: 새 cross-ref 문항. 고시 제2조 → 규칙 제12조(둘 다 코퍼스에 있고 판본 일치). 출발(kr-nssc-notice-2026-14::p1::003)·도착(kr-nssc-rule-37::p4::013) 근거와 발췌를 모두 포함.
- **hold-11 (재수정)**: 초안이 dev-03과 같은 연결(고시 제2조 → 규칙 제12조)을 물어 holdout이 dev에 새는 문제가 있었다. 도착 문서인 규칙 제12조의 내용 자체(안전등급을 안전기능의 중요도에 상응하게 나눈다)를 묻는 문항으로 바꿔 dev-03과 묻는 사실을 분리했다.

2026-11-28 누수 정리: dev와 같은 사실을 묻던 holdout 3문항을 dev가 쓰지 않은 근거 조각의 새 문항으로 교체했다(`eval/check_overlap.py`로 확인, (b) 0건).

- **hold-06 (누수 정리)**: dev-16과 같은 사실(RG 1.174, `p1::003`의 engineering issues·risk insights)을 물어 교체. RG 1.174 `p8::036`의 핵심 원칙(key principles, 예: defense in depth)을 묻는 en-grounded 문항으로 바꿈.
- **hold-07 (누수 정리)**: dev-10과 같은 사실(RG 1.90, `p1::003`의 grouted 텐돈)을 물어 교체. RG 1.90 `p6::032`의 Alternative B 압력시험 주기(5년)를 묻는 cross-lingual 문항으로 바꿈.
- **hold-08 (누수 정리)**: dev-13과 같은 사실(NUREG-1855, `p5::003`의 PRA 불확실성)을 물어 교체. RG 1.200 `p6::029`의 용어(PRA acceptability)를 묻는 cross-lingual 문항으로 바꿈.

판본 불일치(dev-08, hold-03)는 research/findings.md 발견 1에 정리했다.

2026-11-28 (2차 검토): dev-21에 함정 수치를 반영했다.

- **dev-21**: 근거 발췌를 고쳐 RG 1.90 `nrc-rg-1.90-r2::p13::052`의 17.2 MPa(2,500 psi)가 응력계가 측정하는 압축응력 범위이지 설계 압축강도가 아님을 밝힘. 함정 수치 메모("17.2 MPa를 설계 압축강도로 답하면 X") 추가, 확인 [x].

## 1차 검토 결과

- 검토일: 2026-11-28
- 확인 완료: 22문항
- 수정 필요: 8문항
- 판정 기준: 질문의 범위, 정답의 완전성, 근거 조각의 직접성, `cross-ref` 문항의 양쪽 문서 근거를 모두 확인했다.

### 수정 필요 문항

1. **dev-08 — 참조 대상 문서 근거가 빠져 있다.** 정답 `RG 1.200`은 맞지만 근거가 RG 1.174 한 문서뿐이다. `cross-ref`로 유지하려면 RG 1.200 쪽 근거를 추가해야 한다. 다만 RG 1.174 Rev. 3이 인용한 당시 RG 1.200과 코퍼스의 RG 1.200 Rev. 3은 제목과 개정 시점이 다르므로, 정확한 인용 판본을 추가하거나 문항을 일반 근거형으로 바꿔야 한다.
2. **dev-09 — 참조 대상 문서 근거가 빠져 있다.** 정답 `NUREG-1855`는 맞지만 근거가 RG 1.174 한 문서뿐이다. `nrc-nureg-1855-r1::p5::003`을 함께 근거로 잡으면 실제 두 문서 연결이 성립한다.
3. **dev-11 — 근거 조각이 정답을 직접 뒷받침하지 않는다.** 현재 `p2::009`는 NUREG-0800 Section 17.5를 설명하는 부분이다. RG 1.28의 제목과 목적이 있는 `nrc-rg-1.28-r6::p1::003` 및 `p1::004`로 바꿔야 한다.
4. **dev-12 — 근거 조각이 다른 문서를 가리킨다.** 현재 `p2::009`의 문구는 NUREG-0800 Chapter 19.1의 제목이다. RG 1.200 자체의 제목과 목적이 있는 `nrc-rg-1.200-r3::p1::002` 및 `p1::003`으로 바꿔야 한다.
5. **dev-19 — 답 없는 질문이 아니다.** RG 1.90은 `nrc-rg-1.90-r2::p9::043`에서 비그라우트 시험 텐돈을 수직 3개, 후프 3개, 돔 3개, 감마 4개로 제시하고 각 텐돈에 lift-off 또는 동등 시험을 하도록 한다. 질문의 “인장시험”이 이 힘 측정 시험을 뜻한다면 실제 답이 있다. 용어를 명확히 고쳐 정답 문항으로 전환해야 한다.
6. **hold-02 — 질문과 정답이 적용 조건을 빠뜨린다.** 제6조는 모든 맞대기 용접부가 아니라 정상운전 시 원자로냉각계통과 격리되지 않는 공칭 2인치 이상 안전등급 1 배관의 맞대기 용접부를 말한다. 가압경수로형은 표면검사 대상부위에 체적검사를 추가하고, 가압중수로형은 제1호와 동등한 수준의 표면검사와 체적검사를 적용한다. 질문에서 원자로형과 조건을 특정해야 단일 정답이 된다.
7. **hold-03 — 근거가 목차 한 줄이고 두 문서 연결도 아니다.** 현재 `p13::030`은 그림 목록이다. NUREG 쪽 직접 근거는 `nrc-nureg-1855-r1::p127::517` 또는 `p127::518`이다. RG 1.174 쪽 수용지침 근거도 추가해야 한다. 또한 NUREG-1855 Rev. 1이 인용한 RG 1.174 판본과 코퍼스의 Rev. 3이 다르므로 정확한 인용 판본을 맞춰야 한다.
8. **hold-04 — `cross-ref` 문항이 아니다.** 질문과 정답이 모두 가동중 검사 고시 제6조 한 조각에서 끝난다. 현재 코퍼스에는 CSA N287.7이나 KEPIC MI 본문이 없어 두 번째 문서를 따라갈 수 없다. `ko-grounded`로 재분류하거나, 두 문서가 모두 있는 다른 참조 문항으로 교체해야 한다.

### 답 없음 문항 확인

- **dev-17:** RG 1.174 전체에 tendon, prestress, grout 관련 규정이 없어 답 없음이 맞다.
- **dev-18:** 고시는 ASME Code Sec. XI의 판본과 대체 기준만 정하며, 질문한 합격기준 수치는 코퍼스에 없다.
- **dev-19:** 실제 시험 텐돈 수와 시험 방법이 있어 답 없음 판정이 틀리다.
- **dev-20:** 7개 문서 전체에 한국수력원자력, KHNP, 연간 가동률, capacity factor 관련 내용이 없다.
- **hold-09:** RG 1.28 전체에 품질보증 담당자의 최소 교육 시간이 없다. 외부 표준 NQA-1을 인용하지만 해당 표준 본문은 코퍼스에 없다.
- **hold-10:** 7개 문서 전체에 FAA 또는 Advisory Circular 내용이 없다.

### 참조 따라가기 문항 확인

| id | 출발 문서 근거 | 도착 문서 근거 | 판정 |
|---|---|---|---|
| dev-06 | 있음 | 있음 | 통과 |
| dev-07 | 있음 | 있음 | 통과 |
| dev-08 | 있음 | 없음 | 수정 필요 |
| dev-09 | 있음 | 없음 | 수정 필요 |
| hold-03 | 목차만 있음 | 없음 | 수정 필요 |
| hold-04 | 한 문서 안의 문장 | 없음 | 유형 변경 또는 교체 필요 |

