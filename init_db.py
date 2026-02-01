#!/usr/bin/env python3
"""
DB 초기화 스크립트
schema.sql을 실행하여 데이터베이스를 초기화합니다.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'stocks.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema.sql')

def init_db():
    """데이터베이스를 초기화합니다."""
    # data 디렉토리 생성
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    # 기존 DB 파일이 있으면 백업 안내
    if os.path.exists(DB_PATH):
        response = input(f"기존 데이터베이스가 존재합니다. 삭제하고 새로 생성하시겠습니까? (y/n): ")
        if response.lower() != 'y':
            print("초기화를 취소합니다.")
            return False
        os.remove(DB_PATH)
        print(f"기존 DB 삭제 완료: {DB_PATH}")
    
    # 스키마 파일 읽기
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        schema_sql = f.read()
    
    # DB 연결 및 스키마 실행
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(schema_sql)
        conn.commit()
        print(f"데이터베이스 초기화 완료: {DB_PATH}")
        
        # 테이블 확인
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = cursor.fetchall()
        print(f"생성된 테이블: {', '.join(t[0] for t in tables)}")
        
        return True
    except Exception as e:
        print(f"오류 발생: {e}")
        return False
    finally:
        conn.close()


def init_db_force():
    """확인 없이 강제로 데이터베이스를 초기화합니다."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        schema_sql = f.read()
    
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(schema_sql)
        conn.commit()
        print(f"데이터베이스 초기화 완료: {DB_PATH}")
        return True
    except Exception as e:
        print(f"오류 발생: {e}")
        return False
    finally:
        conn.close()


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == '--force':
        init_db_force()
    else:
        init_db()
