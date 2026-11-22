# 원자력 공개 문서 수집처

사이클 1(D-007)에 쓸 원자력 공개 문서의 수집처와 배포 조건을 정리한다. 배포 조건은 모두 공식 페이지에서 직접 확인했고, 확인한 URL과 날짜를 함께 적는다. 확인하지 못한 항목은 "확인 필요"로 남긴다. ([데이터 원칙](../docs/data-policy.md), D-004)

- 확인 날짜: 2026-11-21 (아래 모든 항목 공통)
- 원본 PDF는 받지 않았다. 후보 목록은 [data/sources.json](../data/sources.json)에 있다.

## 1. 수집처

### 1.1 미국 NRC

| 수집처 | 문서 종류 | 접근 URL | 형식 | 한국어 |
|---|---|---|---|---|
| ADAMS (Public Search) | NRC 공식 기록 전체(인허가, 서신, 보고서, 지침 원문 PDF) | https://www.nrc.gov/documents-reports/adams-public-documents, 검색: https://adams-search.nrc.gov/home | PDF | 아니오 |
| Regulatory Guide | 규제 요건을 만족하는 방법을 제시하는 지침. 분야(Division)별 목록, 1번이 발전용 원자로 | https://www.nrc.gov/regulations-legislation/regulatory-guides-by-division | PDF (ADAMS 링크) | 아니오 |
| NUREG 시리즈 | NRC 직원·계약자 작성 기술 보고서 | https://www.nrc.gov/documents-reports/nureg-series-publications | PDF (ADAMS 링크) | 아니오 |

**배포·재사용 조건**

- 확인 URL: https://www.nrc.gov/site-help/disclaimer.html (페이지 최종 갱신 2026-09-15)
- "NRC's website constitutes a U.S. Government Work under federal copyright law and as such, it is not subject to copyright." 사용·복제 목적에 제한이 없고, 출처 표시를 요청한다("NRC would appreciate the courtesy of credit").
- 예외: 제3자 저작물(사진·그림 등 저작권이 있는 자료)은 원저작자의 허락이 필요하다. 지침 본문이 인용하는 ASME, NQA-1 같은 유료 표준은 수집하지 않는다.

**형식 관련 확인 사항** (https://www.nrc.gov/documents-reports/adams-public-documents)

- ADAMS 문서는 PDF로 제공된다.
- PARS 라이브러리는 1999-11-01 이후 공개된 full-text 문서 300만 건 이상이다. 2019-07\~2020-12에 레거시 문서 100만 건 이상을 디지털화해 추가했다.
- 1999년 이전 레거시 문서(디지털화분 포함)가 텍스트형인지 스캔형인지는 **확인 필요**하다. 그래서 후보는 2011년 이후 발행본으로 골랐다.

**접근 메모**: nrc.gov는 자동 요청(스크립트형 HTTP 클라이언트)에 403을 돌려준 경우가 있다. 브라우저로는 열렸다. 2주차 받기 스크립트를 쓸 때 다시 확인한다.

### 1.2 국내

| 수집처 | 문서 종류 | 접근 URL | 형식 | 한국어 |
|---|---|---|---|---|
| 국가법령정보센터 (법제처) | 원자력안전위원회 규칙·고시·훈령 (행정규칙 탭) | https://www.law.go.kr | 웹 본문 텍스트, 내려받기 제공 | 예 |
| 원자력안전위원회 누리집 | 위원회 자료, 행정규칙 목록 | https://www.nssc.go.kr | 확인 필요 | 예 |
| 한국원자력안전기술원(KINS) NuSSAM | KINS 규제지침, KINS 심사지침 | https://www.kins.re.kr/nussam/intro/SafeBassSyst.do | 확인 필요 | 예 |

**배포·재사용 조건**

- 국가법령정보센터
  - 확인 URL: https://www.law.go.kr/LSW/legalCopyright.do?menuId=803&subMenuId=79
  - "「저작권법」제7조(보호받지 못하는 저작물)에 해당하는 정보 및 법제처가 저작재산권의 전부를 보유한 저작물의 경우에는 별도의 이용허락 없이 자유이용이 가능합니다."
  - "제공된 법령정보는 영리 목적의 이용을 포함하여 자유로운 활용이 보장됩니다." (단, 제3자 권리가 포함된 정보는 제외)
  - 같은 페이지: 법령정보센터의 법령정보는 법적 효력이 없고, 효력은 관보에 있다. 답에 인용할 때 이 점을 적는다.
- 저작권법 제7조
  - 확인 URL: https://www.law.go.kr/법령/저작권법/제7조
  - 보호받지 못하는 저작물: "1. 헌법ㆍ법률ㆍ조약ㆍ명령ㆍ조례 및 규칙", "2. 국가 또는 지방자치단체의 고시ㆍ공고ㆍ훈령 그 밖에 이와 유사한 것"
  - 따라서 원자력안전위원회규칙과 원자력안전위원회고시는 본문 자체에 저작권 제한이 없다.
- 원자력안전위원회 누리집
  - 확인 URL: https://www.nssc.go.kr/ko/cms/FR_CON/index.do?MENU_ID=2580 (저작권정책)
  - 위원회가 저작재산권 전부를 가진 자료는 "공공누리 제1유형"을 붙여 개방한다. 공공누리가 없는 자료는 담당자와 사전 협의가 필요하다.
  - 문서별 공공누리 표시는 문서마다 **확인 필요**하다. 사이클 1은 같은 규칙·고시를 법령정보센터에서 받으므로 누리집 자료는 쓰지 않는다.
- KINS
  - 확인 URL: https://www.kins.re.kr/copyright (저작권 보호정책)
  - "본 홈페이지에서 제공하는 모든 자료는 저작권법에 의하여 보호받는 저작물로서 이에 대한 무단 복제 및 배포를 원칙적으로 금합니다." 공공누리가 붙은 자료만 자유이용할 수 있다.
  - KINS 규제지침·심사지침의 문서별 다운로드 링크, 로그인 필요 여부, 형식, 공공누리 표시는 모두 **확인 필요**하다. NuSSAM 메뉴 링크가 비어 있었고, 브라우저 접속은 시간 초과됐다.
  - 확인 전까지 KINS 문서는 후보에서 뺀다.

## 2. 사이클 1 후보 문서

고른 기준은 다음과 같다.

- 배포 제한이 없을 것
- 텍스트형일 것
- 서로 참조하는 문서가 섞여 있을 것
- 한국어 문서가 1개 이상 들어갈 것

| id | 문서 | 기관 | 판·날짜 | 언어 | 배포 조건 | 형식 |
|---|---|---|---|---|---|---|
| nrc-rg-1.174-r3 | RG 1.174, An Approach for Using PRA in Risk-Informed Decisions on Plant-Specific Changes to the Licensing Basis | NRC | Rev 3, 2018-01 | 영어 | 미국 정부 저작물, 저작권 없음 | PDF, 텍스트층 확인 필요 |
| nrc-rg-1.200-r3 | RG 1.200, Acceptability of PRA Results for Risk-Informed Activities | NRC | Rev 3, 2020-12 | 영어 | 미국 정부 저작물, 저작권 없음 | PDF, 텍스트층 확인 필요 |
| nrc-nureg-1855-r1 | NUREG-1855, Guidance on the Treatment of Uncertainties Associated with PRAs in Risk-Informed Decisionmaking | NRC | Rev 1, 2017-03 | 영어 | 미국 정부 저작물, 저작권 없음 | PDF, 텍스트층 확인 필요 |
| nrc-rg-1.28-r6 | RG 1.28, Quality Assurance Program Criteria (Design and Construction) | NRC | Rev 6, 2023-09 | 영어 | 미국 정부 저작물, 저작권 없음 | PDF, 텍스트층 확인 필요 |
| nrc-rg-1.90-r2 | RG 1.90, Inservice Inspection of Prestressed Concrete Containment Structures with Grouted Tendons | NRC | Rev 2, 2012-11 | 영어 | 미국 정부 저작물, 저작권 없음 | PDF, 텍스트층 확인 필요 |
| kr-nssc-rule-37 | 원자로시설 등의 기술기준에 관한 규칙 | 원자력안전위원회 | 원자력안전위원회규칙 제37호, 2026-03-30 시행 | 한국어 | 저작권법 제7조 제1호(규칙) | 웹 본문 텍스트 |
| kr-nssc-notice-2026-14 | 원자로시설의 가동중 검사에 관한 고시 | 원자력안전위원회 | 원자력안전위원회고시 제2026-14호, 2026-08-26 시행 | 한국어 | 저작권법 제7조 제2호(고시) | 웹 본문 텍스트, 별표/서식 형식 확인 필요 |

URL과 ADAMS 번호는 [data/sources.json](../data/sources.json)에 있다.

### 참조 관계

확인한 것:

- 가동중 검사 고시 → 기술기준 규칙 (받은 PDF 본문에서 확인, 2026-11-22): 제1조(목적)가 "「원자로시설 등의 기술기준에 관한 규칙」제63조에 따른"이라고, 제2조(적용범위)가 "「원자로시설 등의 기술기준에 관한 규칙」제12조의 안전등급 및 규격에 따라서"라고 적는다. 규칙 제63조·제12조를 인용한다.
- 가동중 검사 고시 → RG 1.90 (받은 PDF 본문에서 확인, 2026-11-22): 본문이 "미국 원자력규제위원회(US-NRC)의 규제지침(Regulatory Guide)1.90을 준용하고, CSA N287.7 및 RCC-G Part 3을 적용한다"라고 적는다. 한영 교차 검색의 첫 시험 쌍으로 쓴다.
- RG 1.200 ↔ RG 1.174 ↔ NUREG-1855 사이의 인용 (2주차 받은 PDF 본문에서 확인, 2026-11-21). 세 문서가 서로 인용하는 묶음임을 확인했다.
  - RG 1.174 본문 → RG 1.200 25회, NUREG-1855 13회 인용.
  - NUREG-1855 본문 → RG 1.174 33회, RG 1.200 8회 인용.
  - RG 1.200이 양쪽에서 인용되는 것은 확인했다. RG 1.200 **본문에서 나가는** 인용은 그 PDF가 CID 폰트라 stdlib 추출기로 본문을 못 읽어 기계 확인은 못 했다. 세 문서가 인용 클러스터라는 선정 근거는 성립한다. 조항 단위 파싱(3주차)에서 다시 본다.
- RG 1.28 → 10 CFR 50 Appendix B 인용 (RG 1.28 PDF 본문에서 확인, 2026-11-21). 본문이 "10 CFR Part 50, Appendix B, "Quality Assurance Criteria for Nuclear Power Plants and Fuel Reprocessing Plants""를 인용한다(인접 등장 4회). 다만 Appendix B **원문**은 eCFR 자동 요청 차단으로 아직 못 받았다(아래 목록 유지).

### 후보에서 뺀 것

- KINS 규제지침·심사지침: 배포 조건이 원칙적 금지이고, 문서별 공공누리 표시를 확인하지 못했다.
- ASME Code Sec. XI, KEPIC MI, NQA-1: 고시와 지침이 인용하지만 유료 표준이라 수집하지 않는다. 답이 이 표준을 근거로 들어야 하는 질문은 "판단할 수 없음"으로 처리한다.
- NUREG-0800(SRP): 분량이 크다. 사이클 1이 안정되면 검토한다.

## 3. 확인 필요 목록

| 항목 | 이유 | 언제 | 상태 |
|---|---|---|---|
| NRC 후보 PDF 5개의 텍스트층 여부 | 원본을 받지 않기로 해 열어 보지 않았다 | 2주차 받기 스크립트 | ✓ 5개 모두 텍스트층 있음 (`scripts/get_docs.py`, 2026-11-21) |
| RG 1.200 ↔ RG 1.174 ↔ NUREG-1855 상호 인용 | 위와 같다 | 2주차 파싱 | ✓ 위 참조 관계 참고. 1.174·1855는 본문 확인, 1.200 본문은 CID 폰트라 미확인 |
| RG 1.28 → 10 CFR 50 Appendix B 인용, Appendix B 원문 | eCFR 자동 요청 차단 | 2주차 | △ 인용은 확인(위). Appendix B **원문**은 아직 미수신 |
| 1999년 이전 ADAMS 레거시 문서의 텍스트/스캔 여부 | 공식 페이지에 명시가 없다 | 필요할 때 | 미확인 |
| 가동중 검사 고시 별표/서식의 형식 | 첨부 형식을 열어 보지 않았다 | 2주차 | 미확인 (고시 본문이 JS 셸이라 정적 HTML로 못 받음) |
| 국가법령정보센터 내려받기 형식 목록 | 버튼만 확인했다 | 2주차 | 미확인 (admRulInfoP.do가 JS 렌더라 본문·첨부 못 받음) |
| 원자력안전위원회 누리집 자료의 문서별 공공누리 유형 | 정책만 확인했다 | 쓸 때 | 미확인 |
| KINS 지침 다운로드 경로, 로그인, 형식, 공공누리 | 링크가 비어 있었고 접속 시간 초과 | 사이클 1 이후 | 미확인 |
| nrc.gov 자동 요청 403 | 스크립트로 받을 수 있는지 모른다 | 2주차 | △ 간헐적. urllib(정직한 UA)로 5/5 받음, curl HEAD는 403. 우회 아님 |
| law.go.kr 한국어 2건 본문 수신 | admRulInfoP.do가 JS로 본문을 그림 | 2주차 | ✓ 브라우저로 받아 `data/raw/`에 PDF로 넣음. 텍스트층 확인, 고시 인용도 본문에서 확인(2026-11-22) |

## 사이클 2 후보 (D-007)

다음 사이클을 준비하는 메모다. 사이클 1 범위는 그대로 원자력뿐이다. 여기서는 개별 문서를 고르지 않고, [data/sources.json](../data/sources.json)에도 넣지 않는다. 확인 날짜는 2026-11-21이다.

### 항공

| 기관 | 수집처 | 접근 URL | 배포·재사용 조건 | 메모 |
|---|---|---|---|---|
| FAA | Advisory Circulars | https://www.faa.gov/regulations_policies/advisory_circulars/ | **확인 필요**. 웹 정책 페이지(https://www.faa.gov/web_policies/)와 면책 고지(https://www.faa.gov/web_policies/disclaimer)에서 저작권이나 재사용에 관한 문구를 찾지 못했다. | FAR Part별로 탐색하고 Active/Cancelled 상태로 거를 수 있다. 상태 필터로 현행판만 고른다. |
| FAA | Dynamic Regulatory System (DRS) | https://drs.faa.gov/browse | **확인 필요**. 이용 조건 페이지를 확인하지 않았다. | FAA 사이트 하단에서 STC, TCDS 링크가 이리로 연결된다. AC 외 문서 종류를 넓힐 때 본다. |

### 국방

| 기관 | 수집처 | 접근 URL | 배포·재사용 조건 | 메모 |
|---|---|---|---|---|
| DLA (Defense Standardization Program) | ASSIST-QuickSearch | https://quicksearch.dla.mil/ | 공개 사이트이며 "In most cases, users may download documents that have been cleared for public release."라고 적는다. 자물쇠 표시는 "distribution of that file is controlled"를 뜻한다. (확인 URL: https://quicksearch.dla.mil/qsOverview.aspx) 문서별 Distribution Statement A 표시는 **확인 필요**하다. | MIL-STD, MIL-HDBK 등을 검색한다. 데이터 원칙에 따라 배포 등급 A인 문서만 쓰고, 자물쇠 표시 문서는 제외한다. PDF에 첨부 파일이 들어 있을 수 있다(클립 표시). |
