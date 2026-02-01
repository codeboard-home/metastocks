#!/usr/bin/env python3
"""
종목 정보 관리 시스템 - Flask 웹 서버
"""

from flask import Flask, request, jsonify, render_template
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

# 데이터베이스 경로
DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'stocks.db')


def get_db():
    """데이터베이스 연결을 반환합니다."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def format_market_cap(value):
    """시가총액을 읽기 좋은 형식으로 변환합니다."""
    if value is None:
        return ''
    if value >= 1_000_000_000_000:  # 1조 이상
        return f"{value / 1_000_000_000_000:.1f}조"
    elif value >= 100_000_000:  # 1억 이상
        return f"{value // 100_000_000:,}억"
    else:
        return f"{value:,}"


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


def dict_from_row(row):
    """sqlite3.Row를 딕셔너리로 변환합니다."""
    if row is None:
        return None
    return dict(row)


# ============================================================
# 웹 페이지 라우트
# ============================================================

@app.route('/')
def index():
    """메인 페이지를 렌더링합니다."""
    return render_template('index.html')


# ============================================================
# API 라우트 - 조회
# ============================================================

@app.route('/api/stocks')
def list_stocks():
    """
    종목 목록 조회 (검색/필터/정렬)
    
    Parameters:
        q: 검색어 (종목명, 코드, 사업내용)
        theme: 테마 필터
        codes: 일괄 검색 (쉼표/줄바꿈 구분)
        sort: 정렬 컬럼 (기본: name)
        dir: 정렬 방향 (asc/desc)
    """
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # 파라미터 파싱
        q = request.args.get('q', '').strip()
        theme = request.args.get('theme', '').strip()
        codes = request.args.get('codes', '').strip()
        sort_col = request.args.get('sort', 'name')
        sort_dir = request.args.get('dir', 'asc')
        
        # 허용된 정렬 컬럼
        allowed_sorts = ['code', 'name', 'market', 'market_cap', 'sector', 'industry']
        if sort_col not in allowed_sorts:
            sort_col = 'name'
        if sort_dir not in ['asc', 'desc']:
            sort_dir = 'asc'
        
        # 기본 쿼리
        base_query = '''
            SELECT s.*,
                   GROUP_CONCAT(t.name, ', ') as themes
            FROM stocks s
            LEFT JOIN stock_themes st ON s.code = st.code
            LEFT JOIN themes t ON st.theme_id = t.id
        '''
        
        conditions = []
        params = []
        
        # 일괄 검색 (codes가 있으면 우선 처리)
        if codes:
            # 쉼표, 줄바꿈, 공백으로 분리
            code_list = []
            for line in codes.replace('\n', ',').split(','):
                code = line.strip()
                if code:
                    # 숫자만 추출 (종목코드)
                    clean_code = ''.join(c for c in code if c.isdigit())
                    if clean_code:
                        code_list.append(clean_code)
                    else:
                        # 종목명으로 검색
                        code_list.append(code)
            
            if code_list:
                placeholders = ','.join(['?' for _ in code_list])
                conditions.append(f'(s.code IN ({placeholders}) OR s.name IN ({placeholders}))')
                params.extend(code_list * 2)
        
        # 검색어 필터
        if q:
            conditions.append('''
                (s.name LIKE ? OR s.code LIKE ? OR s.business_summary LIKE ? 
                 OR s.sector LIKE ? OR s.industry LIKE ? OR s.conglomerate LIKE ?)
            ''')
            like_q = f'%{q}%'
            params.extend([like_q] * 6)
        
        # 테마 필터
        if theme:
            conditions.append('''
                s.code IN (
                    SELECT st2.code FROM stock_themes st2
                    JOIN themes t2 ON st2.theme_id = t2.id
                    WHERE t2.name = ?
                )
            ''')
            params.append(theme)
        
        # WHERE 절 조합
        if conditions:
            base_query += ' WHERE ' + ' AND '.join(conditions)
        
        # GROUP BY (테마 집계를 위해)
        base_query += ' GROUP BY s.code'
        
        # 정렬
        base_query += f' ORDER BY s.{sort_col} {sort_dir}'
        
        cursor.execute(base_query, params)
        rows = cursor.fetchall()
        
        # 결과 변환
        result = []
        for row in rows:
            stock = dict_from_row(row)
            stock['market_cap_display'] = format_market_cap(stock.get('market_cap'))
            if not stock.get('market_cap_group') and stock.get('market_cap'):
                stock['market_cap_group'] = get_market_cap_group(stock['market_cap'])
            result.append(stock)
        
        return jsonify(result)
        
    finally:
        conn.close()


@app.route('/api/stock/<code>')
def get_stock(code):
    """단일 종목 상세 조회"""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # 종목 정보
        cursor.execute('SELECT * FROM stocks WHERE code = ?', (code,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({'error': '종목을 찾을 수 없습니다.'}), 404
        
        stock = dict_from_row(row)
        stock['market_cap_display'] = format_market_cap(stock.get('market_cap'))
        
        # 테마 조회
        cursor.execute('''
            SELECT t.name FROM themes t
            JOIN stock_themes st ON t.id = st.theme_id
            WHERE st.code = ?
        ''', (code,))
        themes = [r[0] for r in cursor.fetchall()]
        stock['themes'] = ', '.join(themes)
        
        return jsonify(stock)
        
    finally:
        conn.close()


@app.route('/api/themes')
def list_themes():
    """테마 목록 조회"""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            SELECT t.*, COUNT(st.code) as stock_count
            FROM themes t
            LEFT JOIN stock_themes st ON t.id = st.theme_id
            GROUP BY t.id
            ORDER BY t.name
        ''')
        rows = cursor.fetchall()
        return jsonify([dict_from_row(row) for row in rows])
        
    finally:
        conn.close()


@app.route('/api/stats')
def get_stats():
    """통계 정보 조회"""
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # 전체 종목 수
        cursor.execute('SELECT COUNT(*) FROM stocks')
        total = cursor.fetchone()[0]
        
        # 코스피/코스닥 수
        cursor.execute("SELECT COUNT(*) FROM stocks WHERE market = '코스피'")
        kospi = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM stocks WHERE market = '코스닥'")
        kosdaq = cursor.fetchone()[0]
        
        # 테마 수
        cursor.execute('SELECT COUNT(*) FROM themes')
        themes = cursor.fetchone()[0]
        
        return jsonify({
            'total': total,
            'kospi': kospi,
            'kosdaq': kosdaq,
            'themes': themes
        })
        
    finally:
        conn.close()


# ============================================================
# API 라우트 - 수정
# ============================================================

@app.route('/api/stock', methods=['POST'])
def create_stock():
    """신규 종목 등록"""
    data = request.json
    
    if not data.get('code') or not data.get('name'):
        return jsonify({'error': '종목코드와 종목명은 필수입니다.'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # 중복 체크
        cursor.execute('SELECT code FROM stocks WHERE code = ?', (data['code'],))
        if cursor.fetchone():
            return jsonify({'error': '이미 존재하는 종목코드입니다.'}), 400
        
        # 테마 분리
        themes_str = data.pop('themes', '')
        themes = [t.strip() for t in themes_str.split(',') if t.strip()]
        
        # 시가총액 그룹 자동 설정
        if data.get('market_cap'):
            data['market_cap_group'] = get_market_cap_group(data['market_cap'])
        
        # 종목 입력
        data['updated_at'] = datetime.now().isoformat()
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        
        cursor.execute(f'INSERT INTO stocks ({columns}) VALUES ({placeholders})', 
                      list(data.values()))
        
        # 테마 매핑
        for theme_name in themes:
            # 테마가 없으면 생성
            cursor.execute('INSERT OR IGNORE INTO themes (name) VALUES (?)', (theme_name,))
            cursor.execute('SELECT id FROM themes WHERE name = ?', (theme_name,))
            theme_id = cursor.fetchone()[0]
            cursor.execute('INSERT INTO stock_themes (code, theme_id) VALUES (?, ?)',
                          (data['code'], theme_id))
        
        conn.commit()
        return jsonify({'ok': True, 'code': data['code']})
        
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()


@app.route('/api/stock/<code>', methods=['POST'])
def update_stock(code):
    """기존 종목 수정"""
    data = request.json
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # 존재 여부 확인
        cursor.execute('SELECT code FROM stocks WHERE code = ?', (code,))
        if not cursor.fetchone():
            return jsonify({'error': '종목을 찾을 수 없습니다.'}), 404
        
        # 테마 분리
        themes_str = data.pop('themes', '')
        themes = [t.strip() for t in themes_str.split(',') if t.strip()]
        
        # 시가총액 그룹 자동 설정
        if data.get('market_cap'):
            data['market_cap_group'] = get_market_cap_group(data['market_cap'])
        
        # 종목 업데이트
        data['updated_at'] = datetime.now().isoformat()
        set_clause = ', '.join([f'{k} = ?' for k in data.keys()])
        
        cursor.execute(f'UPDATE stocks SET {set_clause} WHERE code = ?',
                      list(data.values()) + [code])
        
        # 테마 매핑 갱신
        cursor.execute('DELETE FROM stock_themes WHERE code = ?', (code,))
        for theme_name in themes:
            cursor.execute('INSERT OR IGNORE INTO themes (name) VALUES (?)', (theme_name,))
            cursor.execute('SELECT id FROM themes WHERE name = ?', (theme_name,))
            theme_id = cursor.fetchone()[0]
            cursor.execute('INSERT INTO stock_themes (code, theme_id) VALUES (?, ?)',
                          (code, theme_id))
        
        conn.commit()
        return jsonify({'ok': True, 'code': code})
        
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()


# ============================================================
# API 라우트 - 데이터 관리
# ============================================================

@app.route('/api/update-from-fdr', methods=['POST'])
def update_from_fdr():
    """FinanceDataReader를 통한 전종목 업데이트"""
    try:
        import FinanceDataReader as fdr
    except ImportError:
        return jsonify({'error': 'FinanceDataReader가 설치되어 있지 않습니다.'}), 500
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # 기존 종목 코드 조회
        cursor.execute('SELECT code FROM stocks')
        existing_codes = set(r[0] for r in cursor.fetchall())
        
        new_count = 0
        updated_count = 0
        current_codes = set()
        
        # 코스피 종목 조회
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
        
        # 코스닥 종목 조회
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
        
        conn.commit()
        
        # 상폐 종목 (기존에 있었는데 현재 없는 종목)
        delisted = list(existing_codes - current_codes)
        
        return jsonify({
            'ok': True,
            'new': new_count,
            'updated': updated_count,
            'delisted': delisted
        })
        
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()


@app.route('/api/bulk-import', methods=['POST'])
def bulk_import():
    """일괄 데이터 입력/수정"""
    data = request.json
    content = data.get('content', '')
    
    if not content:
        return jsonify({'error': '입력 데이터가 없습니다.'}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        lines = content.strip().split('\n')
        if len(lines) < 2:
            return jsonify({'error': '헤더와 데이터가 필요합니다.'}), 400
        
        # 헤더 파싱
        headers = [h.strip().lower() for h in lines[0].split('\t')]
        
        # 컬럼명 매핑
        column_map = {
            '종목코드': 'code', 'code': 'code',
            '종목명': 'name', 'name': 'name',
            '시장': 'market', 'market': 'market',
            '시가총액': 'market_cap', 'market_cap': 'market_cap',
            '그룹': 'conglomerate', 'conglomerate': 'conglomerate',
            '섹터': 'sector', 'sector': 'sector',
            '업종': 'industry', 'industry': 'industry',
            '밸류체인': 'value_chain', 'value_chain': 'value_chain',
            '사업내용': 'business_summary', 'business_summary': 'business_summary',
            '수혜시나리오': 'bull_scenario', 'bull_scenario': 'bull_scenario',
            '리스크': 'bear_scenario', 'bear_scenario': 'bear_scenario',
            '고객사': 'customers', 'customers': 'customers',
            '관련종목': 'related_stocks', 'related_stocks': 'related_stocks',
            '동종업계': 'peers', 'peers': 'peers',
            '민감도': 'sensitivity', 'sensitivity': 'sensitivity',
            '테마': 'themes', 'themes': 'themes',
            '메모': 'memo', 'memo': 'memo',
        }
        
        mapped_headers = []
        for h in headers:
            mapped = column_map.get(h, h)
            mapped_headers.append(mapped)
        
        if 'code' not in mapped_headers:
            return jsonify({'error': '종목코드 컬럼이 필요합니다.'}), 400
        
        code_idx = mapped_headers.index('code')
        new_count = 0
        updated_count = 0
        
        for line in lines[1:]:
            if not line.strip():
                continue
            
            values = line.split('\t')
            if len(values) <= code_idx:
                continue
            
            code = values[code_idx].strip()
            if not code:
                continue
            
            # 데이터 구성
            row_data = {}
            themes = []
            
            for i, header in enumerate(mapped_headers):
                if i < len(values):
                    val = values[i].strip()
                    if header == 'themes':
                        themes = [t.strip() for t in val.split(',') if t.strip()]
                    elif header == 'market_cap' and val:
                        # 숫자 변환 시도
                        try:
                            row_data[header] = int(val.replace(',', ''))
                        except:
                            pass
                    elif val:
                        row_data[header] = val
            
            # 시가총액 그룹 자동 설정
            if row_data.get('market_cap'):
                row_data['market_cap_group'] = get_market_cap_group(row_data['market_cap'])
            
            row_data['updated_at'] = datetime.now().isoformat()
            
            # 기존 종목 확인
            cursor.execute('SELECT code FROM stocks WHERE code = ?', (code,))
            exists = cursor.fetchone()
            
            if exists:
                # 업데이트 (입력된 값만)
                if len(row_data) > 1:  # updated_at 외에 다른 값이 있으면
                    set_clause = ', '.join([f'{k} = ?' for k in row_data.keys()])
                    cursor.execute(f'UPDATE stocks SET {set_clause} WHERE code = ?',
                                  list(row_data.values()) + [code])
                updated_count += 1
            else:
                # 신규 입력
                row_data['code'] = code
                columns = ', '.join(row_data.keys())
                placeholders = ', '.join(['?' for _ in row_data])
                cursor.execute(f'INSERT INTO stocks ({columns}) VALUES ({placeholders})',
                              list(row_data.values()))
                new_count += 1
            
            # 테마 매핑
            if themes:
                cursor.execute('DELETE FROM stock_themes WHERE code = ?', (code,))
                for theme_name in themes:
                    cursor.execute('INSERT OR IGNORE INTO themes (name) VALUES (?)', (theme_name,))
                    cursor.execute('SELECT id FROM themes WHERE name = ?', (theme_name,))
                    theme_id = cursor.fetchone()[0]
                    cursor.execute('INSERT INTO stock_themes (code, theme_id) VALUES (?, ?)',
                                  (code, theme_id))
        
        conn.commit()
        
        return jsonify({
            'ok': True,
            'new': new_count,
            'updated': updated_count
        })
        
    except Exception as e:
        conn.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()


# ============================================================
# 메인
# ============================================================

if __name__ == '__main__':
    # DB 존재 여부 확인
    if not os.path.exists(DB_PATH):
        print(f"경고: 데이터베이스가 없습니다. init_db.py를 먼저 실행하세요.")
        print(f"  python init_db.py")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
