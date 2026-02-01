-- 종목 정보 관리 시스템 데이터베이스 스키마
-- SQLite 3 용

-- 기존 테이블 삭제 (재생성 시)
DROP TABLE IF EXISTS stock_themes;
DROP TABLE IF EXISTS themes;
DROP TABLE IF EXISTS stocks;

-- stocks (종목 정보)
CREATE TABLE stocks (
    code TEXT PRIMARY KEY,              -- 종목코드 6자리, 예: '005930'
    name TEXT NOT NULL,                 -- 종목명
    market TEXT,                        -- 시장 구분: '코스피' / '코스닥'
    market_cap INTEGER,                 -- 시가총액 (원)
    market_cap_group TEXT,              -- 시총 구분: '대형'/'중형'/'소형'
    conglomerate TEXT,                  -- 소속 그룹 (삼성, SK 등)
    sector TEXT,                        -- 섹터 (IT, 헬스케어 등)
    industry TEXT,                      -- 업종 (반도체, 제약 등)
    value_chain TEXT,                   -- 밸류체인 위치 (소재/장비/부품/완제품)
    business_summary TEXT,              -- 사업 내용 (서술형 2~3문장)
    bull_scenario TEXT,                 -- 수혜 시나리오 (서술형)
    bear_scenario TEXT,                 -- 리스크 시나리오 (서술형)
    customers TEXT,                     -- 주요 고객사 (쉼표 구분)
    related_stocks TEXT,                -- 관련 종목 (쉼표 구분)
    peers TEXT,                         -- 동종업계 (해외는 (괄호) 표시)
    sensitivity TEXT,                   -- 원자재/환율 민감도
    memo TEXT,                          -- 메모 (자유 형식)
    updated_at TEXT                     -- 최종 수정일 (ISO 형식)
);

-- themes (테마 마스터)
CREATE TABLE themes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,   -- 테마 ID (자동증가)
    name TEXT UNIQUE NOT NULL,              -- 테마명, 예: 'AI', 'HBM'
    description TEXT                        -- 테마 설명
);

-- stock_themes (종목-테마 매핑)
CREATE TABLE stock_themes (
    code TEXT NOT NULL,                     -- 종목코드 (FK → stocks.code)
    theme_id INTEGER NOT NULL,              -- 테마 ID (FK → themes.id)
    PRIMARY KEY (code, theme_id),
    FOREIGN KEY (code) REFERENCES stocks(code) ON DELETE CASCADE,
    FOREIGN KEY (theme_id) REFERENCES themes(id) ON DELETE CASCADE
);

-- 인덱스 생성
CREATE INDEX idx_stocks_market ON stocks(market);
CREATE INDEX idx_stocks_sector ON stocks(sector);
CREATE INDEX idx_stocks_industry ON stocks(industry);
CREATE INDEX idx_stocks_name ON stocks(name);
CREATE INDEX idx_stock_themes_theme ON stock_themes(theme_id);
CREATE INDEX idx_themes_name ON themes(name);
