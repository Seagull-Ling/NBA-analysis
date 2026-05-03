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
    try:
        df = read_csv_safe(SCORE_FOURTH_CSV, 'gbk')
    except:
        print("警告: ScoreFouth.csv 读取失败，将使用基础数据")
        return pd.DataFrame()
    
    rows = []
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
    
    expected_cols = ['球员', '得分', '命中率', '三分命中率', '罚球命中率', '篮板', '助攻', '抢断', '盖帽']
    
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


def merge_all_data():
    score_df = load_score_data()
    detailed_df = load_detailed_data()
    
    def clean_player_name(name):
        if isinstance(name, str):
            name = name.strip()
        return name
    
    score_df['球员'] = score_df['球员'].apply(clean_player_name)
    
    if not detailed_df.empty:
        detailed_df['球员'] = detailed_df['球员'].apply(clean_player_name)
        merged_df = score_df.merge(detailed_df, on='球员', how='left', suffixes=('', '_detail'))
        
        for col in ['得分', '命中率', '三分命中率', '罚球命中率']:
            if f'{col}_detail' in merged_df.columns:
                merged_df[col] = merged_df[f'{col}_detail'].fillna(merged_df[col])
                merged_df.drop(f'{col}_detail', axis=1, inplace=True)
        
        for col in ['篮板', '助攻', '抢断', '盖帽']:
            if col not in merged_df.columns:
                merged_df[col] = merged_df['得分'] * (0.3 if col == '篮板' else 0.25 if col == '助攻' else 0.05 if col == '抢断' else 0.04)
    else:
        merged_df = score_df.copy()
        merged_df['篮板'] = merged_df['得分'] * 0.3
        merged_df['助攻'] = merged_df['得分'] * 0.25
        merged_df['抢断'] = merged_df['得分'] * 0.05
        merged_df['盖帽'] = merged_df['得分'] * 0.04
    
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
