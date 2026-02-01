#!/usr/bin/env python3
"""
테스트 데이터 입력 스크립트
개발/테스트용 샘플 데이터를 데이터베이스에 입력합니다.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'stocks.db')

# 샘플 테마 데이터
SAMPLE_THEMES = [
    ('AI', '인공지능 관련 기업 - AI 반도체, 소프트웨어, 서비스 등'),
    ('HBM', '고대역폭 메모리 - AI 가속기용 고성능 메모리'),
    ('반도체', '반도체 설계, 제조, 장비, 소재 기업'),
    ('2차전지', '배터리 셀, 소재, 장비 관련 기업'),
    ('바이오', '바이오/제약 관련 기업'),
    ('자동차', '완성차 및 자동차 부품 기업'),
    ('방산', '방위산업 관련 기업'),
    ('조선', '조선/해양 관련 기업'),
    ('원전', '원자력발전 관련 기업'),
    ('로봇', '로봇/자동화 관련 기업'),
    ('게임', '게임 개발 및 퍼블리싱'),
    ('엔터', '엔터테인먼트/콘텐츠'),
    ('금융', '은행, 증권, 보험 등 금융업'),
    ('건설', '건설/부동산 관련'),
    ('화장품', 'K-뷰티 화장품 관련'),
]

# 샘플 종목 데이터
SAMPLE_STOCKS = [
    {
        'code': '005930',
        'name': '삼성전자',
        'market': '코스피',
        'market_cap': 400000000000000,
        'market_cap_group': '대형',
        'conglomerate': '삼성',
        'sector': 'IT',
        'industry': '반도체/가전',
        'value_chain': '완제품',
        'business_summary': '메모리 반도체 세계 1위 기업. DRAM, NAND 플래시 생산. 파운드리, 스마트폰, 가전 등 사업 영위.',
        'bull_scenario': 'AI 서버 수요 증가로 HBM 및 고용량 SSD 수요 급증. 파운드리 GAA 기술 리더십 확보.',
        'bear_scenario': '메모리 공급과잉 우려, 파운드리 수율 이슈, 스마트폰 수요 둔화',
        'customers': '애플, 테슬라, 엔비디아, 구글, 아마존',
        'related_stocks': '삼성전기, 삼성SDI, 삼성SDS',
        'peers': 'SK하이닉스, (TSMC), (Micron), (Intel)',
        'sensitivity': '원/달러 환율 수혜, DRAM/NAND 가격에 민감',
        'themes': ['AI', 'HBM', '반도체']
    },
    {
        'code': '000660',
        'name': 'SK하이닉스',
        'market': '코스피',
        'market_cap': 150000000000000,
        'market_cap_group': '대형',
        'conglomerate': 'SK',
        'sector': 'IT',
        'industry': '반도체',
        'value_chain': '완제품',
        'business_summary': '세계 2위 메모리 반도체 기업. DRAM, NAND 생산. HBM 시장 선도.',
        'bull_scenario': 'HBM 시장 독점적 지위 확보. AI 수요로 고부가가치 제품 비중 확대.',
        'bear_scenario': '메모리 다운사이클 진입 시 실적 악화, 대규모 설비투자 부담',
        'customers': '엔비디아, AMD, 인텔',
        'related_stocks': 'SK스퀘어, 한미반도체',
        'peers': '삼성전자, (Micron)',
        'sensitivity': '원/달러 환율 수혜, DRAM/NAND 가격에 민감',
        'themes': ['AI', 'HBM', '반도체']
    },
    {
        'code': '373220',
        'name': 'LG에너지솔루션',
        'market': '코스피',
        'market_cap': 100000000000000,
        'market_cap_group': '대형',
        'conglomerate': 'LG',
        'sector': '2차전지',
        'industry': '배터리',
        'value_chain': '완제품',
        'business_summary': '글로벌 2위 EV 배터리 기업. 파우치형, 원통형 배터리 생산. 북미, 유럽 현지 생산.',
        'bull_scenario': 'IRA 보조금 수혜, 테슬라/GM 등 대형 고객 물량 확대',
        'bear_scenario': 'CATL과의 경쟁 심화, 원자재 가격 변동, EV 수요 둔화',
        'customers': '테슬라, GM, 현대차, 폭스바겐',
        'related_stocks': 'LG화학, 에코프로비엠',
        'peers': '삼성SDI, (CATL), (Panasonic)',
        'sensitivity': '리튬/니켈/코발트 가격, 원/달러 환율',
        'themes': ['2차전지']
    },
    {
        'code': '006400',
        'name': '삼성SDI',
        'market': '코스피',
        'market_cap': 50000000000000,
        'market_cap_group': '대형',
        'conglomerate': '삼성',
        'sector': '2차전지',
        'industry': '배터리',
        'value_chain': '완제품',
        'business_summary': '각형 배터리 중심의 EV 배터리 기업. BMW, 리비안 등에 공급. 전고체 배터리 개발 중.',
        'bull_scenario': '전고체 배터리 상용화 리더십, 프리미엄 OEM 물량 확대',
        'bear_scenario': 'EV 성장 둔화, 원자재 가격 상승, 경쟁 심화',
        'customers': 'BMW, 리비안, 볼보',
        'related_stocks': '삼성전자, 에코프로',
        'peers': 'LG에너지솔루션, (CATL)',
        'sensitivity': '리튬/니켈/코발트 가격',
        'themes': ['2차전지']
    },
    {
        'code': '068270',
        'name': '셀트리온',
        'market': '코스피',
        'market_cap': 30000000000000,
        'market_cap_group': '대형',
        'conglomerate': '',
        'sector': '헬스케어',
        'industry': '바이오',
        'value_chain': '완제품',
        'business_summary': '바이오시밀러 글로벌 1위. 램시마, 트룩시마, 유플라이마 등 항체의약품 생산.',
        'bull_scenario': '신규 바이오시밀러 출시, 미국 시장 점유율 확대',
        'bear_scenario': '특허 소송 리스크, 경쟁 바이오시밀러 출시',
        'customers': '화이자(파트너), 글로벌 병원/약국',
        'related_stocks': '셀트리온헬스케어',
        'peers': '삼성바이오로직스, (Teva), (Sandoz)',
        'sensitivity': '원/달러 환율 수혜',
        'themes': ['바이오']
    },
    {
        'code': '207940',
        'name': '삼성바이오로직스',
        'market': '코스피',
        'market_cap': 60000000000000,
        'market_cap_group': '대형',
        'conglomerate': '삼성',
        'sector': '헬스케어',
        'industry': '바이오',
        'value_chain': '완제품',
        'business_summary': '세계 최대 바이오 CMO(위탁생산). 글로벌 빅파마 대상 항체의약품 위탁생산.',
        'bull_scenario': '대규모 수주 지속, 5공장 가동 시 규모의 경제',
        'bear_scenario': '바이오 투자 감소, 가격 경쟁 심화',
        'customers': '로슈, 브리스톨, 릴리, 삼성바이오에피스',
        'related_stocks': '삼성바이오에피스',
        'peers': '롯데바이오로직스, (Lonza), (WuXi)',
        'sensitivity': '원/달러 환율 수혜',
        'themes': ['바이오']
    },
    {
        'code': '005380',
        'name': '현대차',
        'market': '코스피',
        'market_cap': 55000000000000,
        'market_cap_group': '대형',
        'conglomerate': '현대',
        'sector': '자동차',
        'industry': '완성차',
        'value_chain': '완제품',
        'business_summary': '국내 1위 완성차 기업. 현대, 제네시스 브랜드. EV, 수소차 생산.',
        'bull_scenario': 'EV 판매 확대, 미국 공장 가동, 인도 시장 성장',
        'bear_scenario': '전기차 경쟁 심화, 노사 리스크',
        'customers': '글로벌 소비자',
        'related_stocks': '기아, 현대모비스, 현대위아',
        'peers': '기아, (도요타), (폭스바겐), (테슬라)',
        'sensitivity': '원/달러 환율, 철강/알루미늄 가격',
        'themes': ['자동차']
    },
    {
        'code': '000270',
        'name': '기아',
        'market': '코스피',
        'market_cap': 45000000000000,
        'market_cap_group': '대형',
        'conglomerate': '현대',
        'sector': '자동차',
        'industry': '완성차',
        'value_chain': '완제품',
        'business_summary': '국내 2위 완성차 기업. EV6, EV9 등 전기차 라인업 확대. 북미/유럽 시장 호조.',
        'bull_scenario': 'EV 라인업 확대, 북미 시장 점유율 상승',
        'bear_scenario': '전기차 경쟁 심화, 환율 변동',
        'customers': '글로벌 소비자',
        'related_stocks': '현대차, 현대모비스',
        'peers': '현대차, (도요타), (혼다)',
        'sensitivity': '원/달러 환율',
        'themes': ['자동차']
    },
    {
        'code': '012330',
        'name': '현대모비스',
        'market': '코스피',
        'market_cap': 25000000000000,
        'market_cap_group': '대형',
        'conglomerate': '현대',
        'sector': '자동차',
        'industry': '자동차부품',
        'value_chain': '부품',
        'business_summary': '현대차그룹 핵심 부품 계열사. 모듈, 램프, 전장부품 생산. 자율주행/전동화 부품.',
        'bull_scenario': '전동화 부품 매출 확대, 자율주행 센서 수주',
        'bear_scenario': '완성차 판매 둔화, 마진 압박',
        'customers': '현대차, 기아',
        'related_stocks': '현대차, 기아, 현대오토에버',
        'peers': '만도, 현대위아, (Bosch), (Continental)',
        'sensitivity': '원/달러 환율',
        'themes': ['자동차']
    },
    {
        'code': '009540',
        'name': '한국조선해양',
        'market': '코스피',
        'market_cap': 15000000000000,
        'market_cap_group': '대형',
        'conglomerate': '현대',
        'sector': '조선',
        'industry': '조선',
        'value_chain': '완제품',
        'business_summary': '세계 1위 조선사 지주회사. 현대중공업, 현대미포, 현대삼호 보유. LNG선, 컨테이너선 건조.',
        'bull_scenario': 'LNG선 슈퍼사이클, 친환경 선박 수주 확대',
        'bear_scenario': '강재 가격 상승, 인건비 부담',
        'customers': '글로벌 선사 (MSC, 에버그린, CMA-CGM)',
        'related_stocks': '한화오션, 삼성중공업',
        'peers': '한화오션, 삼성중공업',
        'sensitivity': '후판 가격, 원/달러 환율',
        'themes': ['조선']
    },
    {
        'code': '042660',
        'name': '한화오션',
        'market': '코스피',
        'market_cap': 12000000000000,
        'market_cap_group': '대형',
        'conglomerate': '한화',
        'sector': '조선',
        'industry': '조선/방산',
        'value_chain': '완제품',
        'business_summary': '한화그룹 조선사. 상선, 해양플랜트, 특수선 건조. 방산 잠수함 건조.',
        'bull_scenario': 'LNG선 수주, 방산 잠수함 수출',
        'bear_scenario': '조선업 다운사이클, 원가 부담',
        'customers': '글로벌 선사, 대한민국 해군',
        'related_stocks': '한화에어로스페이스, 한국조선해양',
        'peers': '한국조선해양, 삼성중공업',
        'sensitivity': '후판 가격, 원/달러 환율',
        'themes': ['조선', '방산']
    },
    {
        'code': '012450',
        'name': '한화에어로스페이스',
        'market': '코스피',
        'market_cap': 35000000000000,
        'market_cap_group': '대형',
        'conglomerate': '한화',
        'sector': '방산',
        'industry': '항공우주/방산',
        'value_chain': '완제품',
        'business_summary': '한화그룹 방산/항공우주 계열사. 항공기 엔진, 우주발사체, K9 자주포 등 생산.',
        'bull_scenario': '폴란드 K9 수출 확대, 우주산업 성장',
        'bear_scenario': '방산 예산 감소, 납기 지연',
        'customers': '대한민국 국방부, 폴란드, 호주',
        'related_stocks': '한화시스템, 한화오션',
        'peers': 'LIG넥스원, (Lockheed Martin), (RTX)',
        'sensitivity': '원/달러 환율',
        'themes': ['방산']
    },
    {
        'code': '079550',
        'name': 'LIG넥스원',
        'market': '코스피',
        'market_cap': 8000000000000,
        'market_cap_group': '중형',
        'conglomerate': 'LIG',
        'sector': '방산',
        'industry': '방산',
        'value_chain': '완제품',
        'business_summary': '정밀유도무기 전문 방산업체. 미사일, 레이더, 전자전 장비 생산.',
        'bull_scenario': '국방 예산 확대, 중동/동남아 수출',
        'bear_scenario': '정권 교체에 따른 방산 정책 변화',
        'customers': '대한민국 국방부, 중동',
        'related_stocks': '한화에어로스페이스, 현대로템',
        'peers': '한화에어로스페이스, (Raytheon)',
        'sensitivity': '원/달러 환율',
        'themes': ['방산']
    },
    {
        'code': '259960',
        'name': '크래프톤',
        'market': '코스피',
        'market_cap': 15000000000000,
        'market_cap_group': '대형',
        'conglomerate': '',
        'sector': '게임',
        'industry': '게임',
        'value_chain': '완제품',
        'business_summary': '배틀그라운드(PUBG) 개발사. 글로벌 TOP 게임사. 인조이 등 신작 개발 중.',
        'bull_scenario': 'PUBG 모바일 매출 확대, 신작 흥행',
        'bear_scenario': 'PUBG 매출 정체, 신작 실패',
        'customers': '글로벌 게이머',
        'related_stocks': '펄어비스, 엔씨소프트',
        'peers': '엔씨소프트, 넷마블, (Tencent), (EA)',
        'sensitivity': '원/달러 환율 수혜',
        'themes': ['게임']
    },
    {
        'code': '352820',
        'name': '하이브',
        'market': '코스피',
        'market_cap': 10000000000000,
        'market_cap_group': '대형',
        'conglomerate': '',
        'sector': '엔터',
        'industry': '엔터테인먼트',
        'value_chain': '완제품',
        'business_summary': 'BTS, 세븐틴, 뉴진스 등 보유. 글로벌 K-POP 대표 기업. 팬 플랫폼 위버스 운영.',
        'bull_scenario': 'BTS 완전체 활동 재개, 신인 그룹 성공',
        'bear_scenario': '아티스트 리스크, 팬덤 이탈',
        'customers': '글로벌 팬덤',
        'related_stocks': 'JYP, YG, SM',
        'peers': 'JYP Ent., SM엔터테인먼트, (UMG)',
        'sensitivity': '원/달러 환율',
        'themes': ['엔터']
    },
    {
        'code': '035720',
        'name': '카카오',
        'market': '코스피',
        'market_cap': 20000000000000,
        'market_cap_group': '대형',
        'conglomerate': '카카오',
        'sector': 'IT',
        'industry': '인터넷/플랫폼',
        'value_chain': '완제품',
        'business_summary': '카카오톡 기반 플랫폼 기업. 광고, 커머스, 콘텐츠, 모빌리티 등 사업.',
        'bull_scenario': 'AI 기반 광고 효율 개선, 신사업 성장',
        'bear_scenario': '규제 리스크, 경쟁 심화, 자회사 부진',
        'customers': '국내 이용자, 광고주',
        'related_stocks': '카카오뱅크, 카카오게임즈, 카카오페이',
        'peers': '네이버, (메타), (구글)',
        'sensitivity': '국내 경기',
        'themes': ['AI']
    },
    {
        'code': '035420',
        'name': '네이버',
        'market': '코스피',
        'market_cap': 40000000000000,
        'market_cap_group': '대형',
        'conglomerate': '네이버',
        'sector': 'IT',
        'industry': '인터넷/플랫폼',
        'value_chain': '완제품',
        'business_summary': '국내 1위 검색 포털. 커머스, 핀테크, 콘텐츠, 클라우드 등. 하이퍼클로바X AI 개발.',
        'bull_scenario': 'AI 검색 전환 성공, 커머스/핀테크 성장',
        'bear_scenario': '검색 점유율 하락, AI 경쟁 열위',
        'customers': '국내 이용자, 광고주',
        'related_stocks': '네이버웹툰, 라인야후(일본)',
        'peers': '카카오, (구글), (메타)',
        'sensitivity': '국내 경기, 원/엔 환율',
        'themes': ['AI']
    },
    {
        'code': '247540',
        'name': '에코프로비엠',
        'market': '코스닥',
        'market_cap': 20000000000000,
        'market_cap_group': '대형',
        'conglomerate': '에코프로',
        'sector': '2차전지',
        'industry': '양극재',
        'value_chain': '소재',
        'business_summary': '2차전지 양극재 전문 기업. 하이니켈 NCM, NCA 양극재 생산. 삼성SDI, SK온 공급.',
        'bull_scenario': 'EV 수요 증가, 고부가 양극재 비중 확대',
        'bear_scenario': 'EV 성장 둔화, 양극재 가격 하락',
        'customers': '삼성SDI, SK온',
        'related_stocks': '에코프로, 포스코퓨처엠',
        'peers': '포스코퓨처엠, 엘앤에프, (Umicore)',
        'sensitivity': '리튬/니켈/코발트 가격',
        'themes': ['2차전지']
    },
    {
        'code': '086520',
        'name': '에코프로',
        'market': '코스닥',
        'market_cap': 15000000000000,
        'market_cap_group': '대형',
        'conglomerate': '에코프로',
        'sector': '2차전지',
        'industry': '지주/환경',
        'value_chain': '소재',
        'business_summary': '에코프로비엠 지주회사. 대기오염방지 장비, 2차전지 리사이클 사업.',
        'bull_scenario': '자회사 실적 성장, 배터리 리사이클 시장 확대',
        'bear_scenario': '에코프로비엠 실적 악화, 밸류에이션 부담',
        'customers': '산업 고객',
        'related_stocks': '에코프로비엠, 에코프로에이치엔',
        'peers': '포스코홀딩스',
        'sensitivity': '리튬/니켈/코발트 가격',
        'themes': ['2차전지']
    },
    {
        'code': '066970',
        'name': '엘앤에프',
        'market': '코스닥',
        'market_cap': 5000000000000,
        'market_cap_group': '중형',
        'conglomerate': '',
        'sector': '2차전지',
        'industry': '양극재',
        'value_chain': '소재',
        'business_summary': '2차전지 양극재 기업. LG에너지솔루션, 테슬라 공급. 고용량 NCMA 양극재.',
        'bull_scenario': '테슬라 물량 확대, 신공장 가동',
        'bear_scenario': 'EV 수요 둔화, 원가 부담',
        'customers': 'LG에너지솔루션, 테슬라',
        'related_stocks': '에코프로비엠, 포스코퓨처엠',
        'peers': '에코프로비엠, 포스코퓨처엠',
        'sensitivity': '리튬/니켈/코발트 가격',
        'themes': ['2차전지']
    }
]


def seed_data():
    """샘플 데이터를 입력합니다."""
    if not os.path.exists(DB_PATH):
        print(f"데이터베이스가 존재하지 않습니다: {DB_PATH}")
        print("먼저 init_db.py를 실행하세요.")
        return False
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    
    try:
        # 1. 테마 입력
        print("테마 데이터 입력 중...")
        for name, desc in SAMPLE_THEMES:
            cursor.execute('''
                INSERT OR IGNORE INTO themes (name, description) VALUES (?, ?)
            ''', (name, desc))
        conn.commit()
        print(f"  - {len(SAMPLE_THEMES)}개 테마 입력 완료")
        
        # 테마 ID 조회
        cursor.execute("SELECT id, name FROM themes")
        theme_map = {name: tid for tid, name in cursor.fetchall()}
        
        # 2. 종목 입력
        print("종목 데이터 입력 중...")
        for stock in SAMPLE_STOCKS:
            themes = stock.pop('themes', [])
            stock['updated_at'] = now
            
            columns = ', '.join(stock.keys())
            placeholders = ', '.join(['?' for _ in stock])
            values = list(stock.values())
            
            cursor.execute(f'''
                INSERT OR REPLACE INTO stocks ({columns}) VALUES ({placeholders})
            ''', values)
            
            # 테마 매핑
            cursor.execute("DELETE FROM stock_themes WHERE code = ?", (stock['code'],))
            for theme_name in themes:
                if theme_name in theme_map:
                    cursor.execute('''
                        INSERT INTO stock_themes (code, theme_id) VALUES (?, ?)
                    ''', (stock['code'], theme_map[theme_name]))
        
        conn.commit()
        print(f"  - {len(SAMPLE_STOCKS)}개 종목 입력 완료")
        
        # 결과 확인
        cursor.execute("SELECT COUNT(*) FROM stocks")
        stock_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM themes")
        theme_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM stock_themes")
        mapping_count = cursor.fetchone()[0]
        
        print(f"\n데이터 입력 완료:")
        print(f"  - 종목: {stock_count}개")
        print(f"  - 테마: {theme_count}개")
        print(f"  - 종목-테마 매핑: {mapping_count}개")
        
        return True
        
    except Exception as e:
        conn.rollback()
        print(f"오류 발생: {e}")
        return False
    finally:
        conn.close()


if __name__ == "__main__":
    seed_data()
