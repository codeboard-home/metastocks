#!/usr/bin/env python3
"""
테마 정보 크롤링 스크립트 (확장용)
외부 소스에서 테마 정보를 수집하는 템플릿입니다.

이 스크립트는 기본 구조만 제공합니다.
실제 크롤링 로직은 데이터 소스에 따라 구현해야 합니다.
"""

import sqlite3
import os
import sys
from datetime import datetime

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

DB_PATH = os.path.join(PROJECT_ROOT, 'data', 'stocks.db')


def add_theme(cursor, name, description=''):
    """테마를 추가합니다 (이미 존재하면 무시)."""
    cursor.execute('''
        INSERT OR IGNORE INTO themes (name, description) VALUES (?, ?)
    ''', (name, description))
    cursor.execute('SELECT id FROM themes WHERE name = ?', (name,))
    return cursor.fetchone()[0]


def add_stock_theme(cursor, code, theme_id):
    """종목-테마 매핑을 추가합니다."""
    cursor.execute('''
        INSERT OR IGNORE INTO stock_themes (code, theme_id) VALUES (?, ?)
    ''', (code, theme_id))


def crawl_themes():
    """테마 정보를 수집합니다."""
    if not os.path.exists(DB_PATH):
        print(f"오류: 데이터베이스가 없습니다: {DB_PATH}")
        return False
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # 예시: 수동으로 테마 데이터 추가
        # 실제로는 외부 소스(네이버 금융, 에프앤가이드 등)에서 크롤링
        
        sample_themes = {
            'AI': {
                'description': '인공지능 관련 기업',
                'stocks': ['005930', '000660', '035420', '035720']
            },
            'HBM': {
                'description': '고대역폭 메모리 관련',
                'stocks': ['005930', '000660']
            },
            '2차전지': {
                'description': '전기차 배터리 관련',
                'stocks': ['373220', '006400', '247540', '086520', '066970']
            },
            # ... 추가 테마
        }
        
        for theme_name, data in sample_themes.items():
            theme_id = add_theme(cursor, theme_name, data.get('description', ''))
            
            for code in data.get('stocks', []):
                # 종목이 존재하는지 확인
                cursor.execute('SELECT code FROM stocks WHERE code = ?', (code,))
                if cursor.fetchone():
                    add_stock_theme(cursor, code, theme_id)
        
        conn.commit()
        print("테마 정보 수집 완료")
        return True
        
    except Exception as e:
        conn.rollback()
        print(f"오류 발생: {e}")
        return False
    finally:
        conn.close()


if __name__ == "__main__":
    crawl_themes()
