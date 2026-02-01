#!/usr/bin/env python3
"""
FinanceDataReader 크롤링 스크립트
코스피/코스닥 전종목의 기본 정보를 수집합니다.

사용법:
    python scripts/crawl_fdr.py

수집 항목:
    - 종목코드 (Code/Symbol)
    - 종목명 (Name)
    - 시장구분 (KOSPI/KOSDAQ)
    - 시가총액 (Marcap)
"""

import sqlite3
import os
import sys
from datetime import datetime

# 프로젝트 루트로 경로 설정
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

DB_PATH = os.path.join(PROJECT_ROOT, 'data', 'stocks.db')


def get_market_cap_group(value):
    """시가총액 구분을 반환합니다."""
    if value is None:
        return ''
    if value >= 10_000_000_000_000:  # 10조 이상
        return '대형'
    elif value >= 1_000_000_000_000:  # 1조 이상
        return '중형'
    else:
        return '소형'


def crawl_fdr():
    """FinanceDataReader를 통해 전종목 정보를 수집합니다."""
    try:
        import FinanceDataReader as fdr
    except ImportError:
        print("오류: FinanceDataReader가 설치되어 있지 않습니다.")
        print("설치: pip install finance-datareader")
        return False
    
    if not os.path.exists(DB_PATH):
        print(f"오류: 데이터베이스가 없습니다: {DB_PATH}")
        print("먼저 init_db.py를 실행하세요.")
        return False
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # 기존 종목 코드 조회
        cursor.execute('SELECT code FROM stocks')
        existing_codes = set(r[0] for r in cursor.fetchall())
        
        new_count = 0
        updated_count = 0
        current_codes = set()
        
        print("코스피 종목 수집 중...")
        kospi = fdr.StockListing('KOSPI')
        for _, row in kospi.iterrows():
            code = str(row.get('Code', row.get('Symbol', ''))).zfill(6)
            name = row.get('Name', '')
            market_cap = int(row.get('Marcap', 0)) if row.get('Marcap') else None
            
            if not code or not name:
                continue
            
            current_codes.add(code)
            market_cap_group = get_market_cap_group(market_cap) if market_cap else None
            
            if code in existing_codes:
                cursor.execute('''
                    UPDATE stocks SET name = ?, market = '코스피', 
                           market_cap = ?, market_cap_group = ?,
                           updated_at = ?
                    WHERE code = ?
                ''', (name, market_cap, market_cap_group, datetime.now().isoformat(), code))
                updated_count += 1
            else:
                cursor.execute('''
                    INSERT INTO stocks (code, name, market, market_cap, market_cap_group, updated_at)
                    VALUES (?, ?, '코스피', ?, ?, ?)
                ''', (code, name, market_cap, market_cap_group, datetime.now().isoformat()))
                new_count += 1
        
        print(f"  - 코스피: {len(kospi)}개 처리")
        
        print("코스닥 종목 수집 중...")
        kosdaq = fdr.StockListing('KOSDAQ')
        for _, row in kosdaq.iterrows():
            code = str(row.get('Code', row.get('Symbol', ''))).zfill(6)
            name = row.get('Name', '')
            market_cap = int(row.get('Marcap', 0)) if row.get('Marcap') else None
            
            if not code or not name:
                continue
            
            current_codes.add(code)
            market_cap_group = get_market_cap_group(market_cap) if market_cap else None
            
            if code in existing_codes:
                cursor.execute('''
                    UPDATE stocks SET name = ?, market = '코스닥',
                           market_cap = ?, market_cap_group = ?,
                           updated_at = ?
                    WHERE code = ?
                ''', (name, market_cap, market_cap_group, datetime.now().isoformat(), code))
                updated_count += 1
            else:
                cursor.execute('''
                    INSERT INTO stocks (code, name, market, market_cap, market_cap_group, updated_at)
                    VALUES (?, ?, '코스닥', ?, ?, ?)
                ''', (code, name, market_cap, market_cap_group, datetime.now().isoformat()))
                new_count += 1
        
        print(f"  - 코스닥: {len(kosdaq)}개 처리")
        
        conn.commit()
        
        # 상폐 종목 (기존에 있었는데 현재 없는 종목)
        delisted = list(existing_codes - current_codes)
        
        print(f"\n수집 완료:")
        print(f"  - 신규: {new_count}개")
        print(f"  - 갱신: {updated_count}개")
        if delisted:
            print(f"  - 상폐 의심: {len(delisted)}개")
            if len(delisted) <= 10:
                print(f"    {', '.join(delisted)}")
        
        return True
        
    except Exception as e:
        conn.rollback()
        print(f"오류 발생: {e}")
        return False
    finally:
        conn.close()


if __name__ == "__main__":
    crawl_fdr()
