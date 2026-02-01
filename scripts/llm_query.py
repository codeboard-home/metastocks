#!/usr/bin/env python3
"""
LLM 연동 스크립트 (확장용)
자연어 질의를 통해 종목을 검색하는 템플릿입니다.

이 스크립트는 기본 구조만 제공합니다.
실제 LLM API 연동은 사용하는 서비스에 따라 구현해야 합니다.

사용 예시:
    python scripts/llm_query.py "AI 반도체 관련 대형주를 알려줘"
"""

import sqlite3
import os
import sys
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

DB_PATH = os.path.join(PROJECT_ROOT, 'data', 'stocks.db')


def get_all_stocks():
    """전체 종목 정보를 조회합니다."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT s.*, GROUP_CONCAT(t.name, ', ') as themes
        FROM stocks s
        LEFT JOIN stock_themes st ON s.code = st.code
        LEFT JOIN themes t ON st.theme_id = t.id
        GROUP BY s.code
    ''')
    
    stocks = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return stocks


def get_themes():
    """전체 테마 목록을 조회합니다."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('SELECT name FROM themes ORDER BY name')
    themes = [r[0] for r in cursor.fetchall()]
    conn.close()
    
    return themes


def build_prompt(user_query, stocks, themes):
    """
    LLM에 전달할 프롬프트를 생성합니다.
    
    실제 구현 시 사용하는 LLM에 맞게 프롬프트를 조정하세요.
    """
    # 종목 정보 요약
    stocks_summary = []
    for s in stocks[:100]:  # 토큰 제한을 위해 상위 100개만
        summary = f"- {s['name']}({s['code']}): {s.get('market', '')}, {s.get('sector', '')}, {s.get('themes', '')}"
        stocks_summary.append(summary)
    
    prompt = f"""당신은 한국 주식 시장 전문가입니다.
아래 종목 정보를 바탕으로 사용자의 질문에 답변해주세요.

[등록된 테마 목록]
{', '.join(themes)}

[종목 정보 샘플]
{chr(10).join(stocks_summary)}

[사용자 질문]
{user_query}

[답변 형식]
관련 종목을 찾아서 종목명과 종목코드, 선정 이유를 알려주세요.
"""
    
    return prompt


def query_llm(prompt):
    """
    LLM API를 호출합니다.
    
    실제 구현 시 사용하는 LLM 서비스(OpenAI, Claude 등)의 API를 호출하세요.
    """
    # 예시: OpenAI API 호출
    # import openai
    # openai.api_key = os.environ.get('OPENAI_API_KEY')
    # response = openai.ChatCompletion.create(
    #     model="gpt-4",
    #     messages=[{"role": "user", "content": prompt}]
    # )
    # return response.choices[0].message.content
    
    print("=" * 50)
    print("[LLM 프롬프트]")
    print("=" * 50)
    print(prompt[:2000] + "..." if len(prompt) > 2000 else prompt)
    print("=" * 50)
    print("\n이 스크립트는 템플릿입니다.")
    print("실제 LLM API 연동은 query_llm() 함수를 구현하세요.")
    
    return None


def search_stocks(query):
    """자연어 질의로 종목을 검색합니다."""
    if not os.path.exists(DB_PATH):
        print(f"오류: 데이터베이스가 없습니다: {DB_PATH}")
        return None
    
    stocks = get_all_stocks()
    themes = get_themes()
    
    if not stocks:
        print("등록된 종목이 없습니다.")
        return None
    
    prompt = build_prompt(query, stocks, themes)
    result = query_llm(prompt)
    
    return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("사용법: python scripts/llm_query.py \"질문\"")
        print("예시: python scripts/llm_query.py \"AI 반도체 관련 대형주\"")
        sys.exit(1)
    
    query = sys.argv[1]
    result = search_stocks(query)
    
    if result:
        print("\n[LLM 응답]")
        print(result)
