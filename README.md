# 종목 정보 관리 시스템

국내 상장 종목(코스피/코스닥)의 기본 정보, 테마, 사업 내용 등을 체계적으로 관리하고, 시장 이슈 발생 시 관련 종목을 빠르게 검색/파악하기 위한 시스템입니다.

## 주요 기능

- 약 2,300개 종목 정보를 단일 데이터베이스에서 관리
- 키워드, 테마, 종목코드 등 다양한 조건으로 빠른 검색
- 크롤링 스크립트를 통한 자동 데이터 수집/갱신 (FinanceDataReader)
- LLM 연동을 통한 자연어 질의 대응 (확장용 템플릿 제공)
- 웹 기반 UI로 조회/편집

## 시스템 구조

```
project/
├── app.py                 # Flask 웹 서버 (메인 애플리케이션)
├── schema.sql             # DB 스키마 정의
├── init_db.py             # DB 초기화 스크립트
├── seed_data.py           # 테스트 데이터 입력 스크립트
├── requirements.txt       # Python 의존성
├── data/
│   └── stocks.db          # SQLite 데이터베이스 파일
├── templates/
│   └── index.html         # 웹 UI (SPA 형태)
└── scripts/               # 크롤링/배치 스크립트
    ├── crawl_fdr.py       # FinanceDataReader 크롤링
    ├── crawl_themes.py    # 테마 정보 크롤링
    └── llm_query.py       # LLM 연동 스크립트
```

## 설치 및 실행

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 데이터베이스 초기화

```bash
python init_db.py
```

### 3. 테스트 데이터 입력 (선택)

```bash
python seed_data.py
```

### 4. 서버 실행

```bash
python app.py
# → http://localhost:5000
```

### 5. 전종목 데이터 수집

웹 UI 접속 → 관리 탭 → "FDR 업데이트 실행" 클릭

또는 CLI로 실행:
```bash
python scripts/crawl_fdr.py
```

## 데이터베이스 스키마

### stocks (종목 정보)

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| code | TEXT | 종목코드 6자리 (PK) |
| name | TEXT | 종목명 |
| market | TEXT | 시장 구분 (코스피/코스닥) |
| market_cap | INTEGER | 시가총액 (원) |
| market_cap_group | TEXT | 시총 구분 (대형/중형/소형) |
| conglomerate | TEXT | 소속 그룹 |
| sector | TEXT | 섹터 |
| industry | TEXT | 업종 |
| value_chain | TEXT | 밸류체인 위치 |
| business_summary | TEXT | 사업 내용 |
| bull_scenario | TEXT | 수혜 시나리오 |
| bear_scenario | TEXT | 리스크 시나리오 |
| customers | TEXT | 주요 고객사 |
| related_stocks | TEXT | 관련 종목 |
| peers | TEXT | 동종업계 |
| sensitivity | TEXT | 원자재/환율 민감도 |
| memo | TEXT | 메모 |
| updated_at | TEXT | 최종 수정일 |

### themes (테마 마스터)

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| id | INTEGER | 테마 ID (PK) |
| name | TEXT | 테마명 (UNIQUE) |
| description | TEXT | 테마 설명 |

### stock_themes (종목-테마 매핑)

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| code | TEXT | 종목코드 (FK) |
| theme_id | INTEGER | 테마 ID (FK) |

## API 명세

### 조회

- `GET /api/stocks` - 종목 목록 (검색/필터/정렬)
  - `q`: 검색어
  - `theme`: 테마 필터
  - `codes`: 일괄 검색
  - `sort`: 정렬 컬럼
  - `dir`: 정렬 방향 (asc/desc)
- `GET /api/stock/{code}` - 단일 종목 상세
- `GET /api/themes` - 테마 목록
- `GET /api/stats` - 통계 정보

### 수정

- `POST /api/stock` - 신규 종목 등록
- `POST /api/stock/{code}` - 기존 종목 수정

### 데이터 관리

- `POST /api/update-from-fdr` - FinanceDataReader 전종목 업데이트
- `POST /api/bulk-import` - 일괄 데이터 입력

## 웹 UI 기능

- **통계 대시보드**: 전체/코스피/코스닥/테마 수 표시
- **검색**: 종목명, 코드, 사업내용 실시간 검색
- **테마 필터**: 드롭다운으로 특정 테마 종목만 조회
- **일괄 검색**: 여러 종목을 한번에 조회
- **칼럼 설정**: 표시할 컬럼 선택 (설정 localStorage 저장)
- **정렬**: 테이블 헤더 클릭으로 오름차순/내림차순
- **다크모드**: 라이트/다크 테마 전환
- **종목 편집**: 클릭 시 모달로 상세 정보 조회/수정

## 시가총액 표시 규칙

| 범위 | 표시 형식 | 예시 |
|------|----------|------|
| 1조 이상 | X.X조 | 400.0조 |
| 1억 이상 ~ 1조 미만 | X,XXX억 | 5,300억 |
| 1억 미만 | 숫자 그대로 | 95,000,000 |

### 시총 구분 기준

| 구분 | 기준 |
|------|------|
| 대형 | 10조 이상 |
| 중형 | 1조 이상 ~ 10조 미만 |
| 소형 | 1조 미만 |

## 기술 스택

- **Backend**: Python, Flask
- **Database**: SQLite
- **Frontend**: Vanilla JavaScript (빌드 도구 없음)
- **Data Source**: FinanceDataReader

## 라이선스

MIT License
