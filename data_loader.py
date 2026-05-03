import pandas as pd
import os
import chardet
from config import SCORE_CSV, SCORE_FOURTH_CSV, KURANT_CSV, KURANTTTT_CSV


def detect_encoding(file_path):
    with open(file_path, 'rb') as f:
        result = chardet.detect(f.read())
    return result['encoding'] if result['encoding'] else 'utf-8'


def read_csv_safe(file_path, default_encoding='utf-8'):
    try:
        return pd.read_csv(file_path, encoding=default_encoding)
    except UnicodeDecodeError:
        try:
            encoding = detect_encoding(file_path)
            return pd.read_csv(file_path, encoding=encoding)
        except:
            for enc in ['gbk', 'gb2312', 'gb18030', 'utf-8-sig', 'latin1']:
                try:
                    return pd.read_csv(file_path, encoding=enc)
                except:
                    continue
    raise ValueError(f"无法读取文件: {file_path}")


def load_score_data():
    df = read_csv_safe(SCORE_CSV, 'utf-8')
    if len(df.columns) >= 8:
        df.columns = ['排名', '球员', '球队', '得分', '命中率', '三分命中率', '罚球命中率', '上场时间']
    return df


def load_detailed_data():
    rows = []
    
    if not os.path.exists(SCORE_FOURTH_CSV):
        return pd.DataFrame()
    
    with open(SCORE_FOURTH_CSV, 'rb') as f:
        raw_data = f.read()
    
    detected = chardet.detect(raw_data)
    encoding = detected['encoding'] if detected['encoding'] else 'gbk'
    
    try:
        text = raw_data.decode(encoding)
    except:
        try:
            text = raw_data.decode('gbk', errors='ignore')
        except:
            text = raw_data.decode('utf-8', errors='ignore')
    
    lines = text.strip().split('\n')
    
    for line in lines[1:]:
        line = line.strip()
        if not line:
            continue
        
        parts = line.split(',')
        if len(parts) < 9:
            continue
        
        try:
            player_name = parts[0].strip().replace('"', '').replace('\n', '').replace('\r', '')
            if '（' in player_name:
                player_name = player_name.split('（')[0]
            if '(' in player_name:
                player_name = player_name.split('(')[0]
            
            row = {
                '球员': player_name,
                '得分': float(parts[1]) if parts[1].strip() else 0,
                '命中率': float(parts[2]) if parts[2].strip() else 0,
                '三分命中率': float(parts[3]) if parts[3].strip() else 0,
                '罚球命中率': float(parts[4]) if parts[4].strip() else 0,
                '篮板': float(parts[5]) if parts[5].strip() else 0,
                '助攻': float(parts[6]) if parts[6].strip() else 0,
                '抢断': float(parts[7]) if parts[7].strip() else 0,
                '盖帽': float(parts[8]) if parts[8].strip() else 0,
            }
            
            if row['球员'] and row['得分'] > 0:
                rows.append(row)
        except Exception as e:
            continue
    
    if not rows:
        return pd.DataFrame()
    
    df = pd.DataFrame(rows)
    df = df.drop_duplicates(subset=['球员'], keep='first')
    return df


def load_season_data():
    durant_df = read_csv_safe(KURANT_CSV, 'gbk')
    durant_df.columns = ['赛季', '得分', '命中率', '三分命中率', '罚球命中率', '篮板', '助攻', '抢断', '盖帽']
    durant_df['球员'] = '凯文-杜兰特'
    
    westbrook_df = read_csv_safe(KURANTTTT_CSV, 'utf-8')
    westbrook_df.columns = ['赛季', '得分', '命中率', '三分命中率', '罚球命中率', '篮板', '助攻', '抢断', '盖帽']
    westbrook_df['球员'] = '拉塞尔-威斯布鲁克'
    
    all_season_data = pd.concat([durant_df, westbrook_df], ignore_index=True)
    all_season_data = all_season_data.drop_duplicates()
    
    def clean_season(season):
        if isinstance(season, str):
            season = season.strip()
        return season
    
    all_season_data['赛季'] = all_season_data['赛季'].apply(clean_season)
    return all_season_data


def get_player_latest_from_season(season_data, player_name):
    player_seasons = season_data[season_data['球员'] == player_name]
    if player_seasons.empty:
        return None
    
    latest = player_seasons.iloc[-1]
    avg_data = player_seasons[['得分', '命中率', '三分命中率', '罚球命中率', '篮板', '助攻', '抢断', '盖帽']].mean()
    
    return {
        '球员': player_name,
        '球队': '未知',
        '排名': 999,
        '得分': latest['得分'],
        '命中率': latest['命中率'],
        '三分命中率': latest['三分命中率'],
        '罚球命中率': latest['罚球命中率'],
        '篮板': latest['篮板'],
        '助攻': latest['助攻'],
        '抢断': latest['抢断'],
        '盖帽': latest['盖帽'],
        '上场时间': 35.0,
        '来源': '赛季数据'
    }


def merge_all_data():
    score_df = load_score_data()
    detailed_df = load_detailed_data()
    season_df = load_season_data()
    
    def clean_player_name(name):
        if isinstance(name, str):
            name = name.strip()
        return name
    
    score_df['球员'] = score_df['球员'].apply(clean_player_name)
    if not detailed_df.empty:
        detailed_df['球员'] = detailed_df['球员'].apply(clean_player_name)
    
    all_players = {}
    
    for _, row in score_df.iterrows():
        name = row['球员']
        if name not in all_players:
            all_players[name] = {
                '球员': name,
                '球队': row['球队'] if '球队' in row.index else '未知',
                '排名': row['排名'] if '排名' in row.index else 999,
                '得分': row['得分'],
                '命中率': row['命中率'],
                '三分命中率': row['三分命中率'],
                '罚球命中率': row['罚球命中率'],
                '上场时间': row['上场时间'] if '上场时间' in row.index else 30,
                '篮板': None,
                '助攻': None,
                '抢断': None,
                '盖帽': None,
                '来源': 'score.csv'
            }
    
    if not detailed_df.empty:
        for _, row in detailed_df.iterrows():
            name = row['球员']
            if name in all_players:
                all_players[name]['得分'] = row['得分']
                all_players[name]['命中率'] = row['命中率']
                all_players[name]['三分命中率'] = row['三分命中率']
                all_players[name]['罚球命中率'] = row['罚球命中率']
                all_players[name]['篮板'] = row['篮板']
                all_players[name]['助攻'] = row['助攻']
                all_players[name]['抢断'] = row['抢断']
                all_players[name]['盖帽'] = row['盖帽']
                all_players[name]['来源'] = 'ScoreFouth.csv'
            else:
                all_players[name] = {
                    '球员': name,
                    '球队': '未知',
                    '排名': 999,
                    '得分': row['得分'],
                    '命中率': row['命中率'],
                    '三分命中率': row['三分命中率'],
                    '罚球命中率': row['罚球命中率'],
                    '篮板': row['篮板'],
                    '助攻': row['助攻'],
                    '抢断': row['抢断'],
                    '盖帽': row['盖帽'],
                    '上场时间': 35.0,
                    '来源': 'ScoreFouth.csv'
                }
    
    season_players = season_df['球员'].unique()
    for player_name in season_players:
        latest_data = get_player_latest_from_season(season_df, player_name)
        if latest_data:
            if player_name in all_players:
                if all_players[player_name]['篮板'] is None:
                    all_players[player_name]['篮板'] = latest_data['篮板']
                    all_players[player_name]['助攻'] = latest_data['助攻']
                    all_players[player_name]['抢断'] = latest_data['抢断']
                    all_players[player_name]['盖帽'] = latest_data['盖帽']
            else:
                all_players[player_name] = latest_data
    
    merged_records = []
    for name, data in all_players.items():
        if data['篮板'] is None:
            data['篮板'] = data['得分'] * 0.3
        if data['助攻'] is None:
            data['助攻'] = data['得分'] * 0.25
        if data['抢断'] is None:
            data['抢断'] = data['得分'] * 0.05
        if data['盖帽'] is None:
            data['盖帽'] = data['得分'] * 0.04
        merged_records.append(data)
    
    merged_df = pd.DataFrame(merged_records)
    
    print(f"数据合并完成:")
    print(f"  - 来自 score.csv: {len(score_df)} 名球员")
    print(f"  - 来自 ScoreFouth.csv: {len(detailed_df) if not detailed_df.empty else 0} 名球员")
    print(f"  - 来自赛季数据: {len(season_players)} 名球员")
    print(f"  - 合并后总计: {len(merged_df)} 名球员")
    print(f"  - 新增球员 (不在score.csv中): {[p for p in all_players.keys() if p not in score_df['球员'].values]}")
    
    return merged_df


def get_available_players():
    season_data = load_season_data()
    return season_data['球员'].unique().tolist()


def get_player_season_data(player_name):
    season_data = load_season_data()
    player_data = season_data[season_data['球员'] == player_name].copy()
    player_data = player_data.sort_values('赛季')
    player_data = player_data.drop_duplicates(subset=['赛季'], keep='first')
    return player_data


def find_player_by_name(df, player_name):
    if df is None or df.empty:
        return None
    
    player_name = player_name.strip()
    
    exact_match = df[df['球员'] == player_name]
    if len(exact_match) > 0:
        return exact_match.iloc[0]
    
    contains_match = df[df['球员'].str.contains(player_name, case=False, na=False)]
    if len(contains_match) > 0:
        return contains_match.iloc[0]
    
    for idx, row in df.iterrows():
        db_name = str(row['球员'])
        if player_name in db_name or db_name in player_name:
            return row
    
    name_parts = player_name.replace('-', ' ').replace('·', ' ').split()
    for idx, row in df.iterrows():
        db_name = str(row['球员'])
        db_parts = db_name.replace('-', ' ').replace('·', ' ').split()
        common = set(name_parts) & set(db_parts)
        if len(common) >= 1:
            return row
    
    return None
