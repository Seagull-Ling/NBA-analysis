from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from sklearn.cluster import KMeans
from sklearn import preprocessing
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import io
import os
import base64
from datetime import datetime, timedelta
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'nba-analysis-2024'

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

STATIC_DIR = os.path.join(os.path.dirname(__file__), 'static')
if not os.path.exists(STATIC_DIR):
    os.makedirs(STATIC_DIR)

SCORE_FILE = os.path.join(os.path.dirname(__file__), 'score.csv')
GAME_DATA_FILE = os.path.join(os.path.dirname(__file__), 'virtual_game_data.csv')

teams_info = {
    '76人': {'name': '76人', 'city': '费城', 'conference': '东部'},
    '雄鹿': {'name': '雄鹿', 'city': '密尔沃基', 'conference': '东部'},
    '老鹰': {'name': '老鹰', 'city': '亚特兰大', 'conference': '东部'},
    '独行侠': {'name': '独行侠', 'city': '达拉斯', 'conference': '西部'},
    '公牛': {'name': '公牛', 'city': '芝加哥', 'conference': '东部'},
    '掘金': {'name': '掘金', 'city': '丹佛', 'conference': '西部'},
    '凯尔特人': {'name': '凯尔特人', 'city': '波士顿', 'conference': '东部'},
    '太阳': {'name': '太阳', 'city': '菲尼克斯', 'conference': '西部'},
    '爵士': {'name': '爵士', 'city': '犹他', 'conference': '西部'},
    '勇士': {'name': '勇士', 'city': '金州', 'conference': '西部'},
    '森林狼': {'name': '森林狼', 'city': '明尼苏达', 'conference': '西部'},
    '国王': {'name': '国王', 'city': '萨克拉门托', 'conference': '西部'},
    '猛龙': {'name': '猛龙', 'city': '多伦多', 'conference': '东部'},
    '骑士': {'name': '骑士', 'city': '克利夫兰', 'conference': '东部'},
    '热火': {'name': '热火', 'city': '迈阿密', 'conference': '东部'},
    '黄蜂': {'name': '黄蜂', 'city': '夏洛特', 'conference': '东部'},
    '尼克斯': {'name': '尼克斯', 'city': '纽约', 'conference': '东部'},
    '湖人': {'name': '湖人', 'city': '洛杉矶', 'conference': '西部'},
    '灰熊': {'name': '灰熊', 'city': '孟菲斯', 'conference': '西部'},
    '鹈鹕': {'name': '鹈鹕', 'city': '新奥尔良', 'conference': '西部'},
    '奇才': {'name': '奇才', 'city': '华盛顿', 'conference': '东部'},
    '马刺': {'name': '马刺', 'city': '圣安东尼奥', 'conference': '西部'},
    '快船': {'name': '快船', 'city': '洛杉矶', 'conference': '西部'},
    '魔术': {'name': '魔术', 'city': '奥兰多', 'conference': '东部'},
    '活塞': {'name': '活塞', 'city': '底特律', 'conference': '东部'},
    '火箭': {'name': '火箭', 'city': '休斯顿', 'conference': '西部'},
    '开拓者': {'name': '开拓者', 'city': '波特兰', 'conference': '西部'},
    '雷霆': {'name': '雷霆', 'city': '俄克拉荷马', 'conference': '西部'},
    '步行者': {'name': '步行者', 'city': '印第安纳', 'conference': '东部'},
    '篮网': {'name': '篮网', 'city': '布鲁克林', 'conference': '东部'}
}

def get_players_data():
    df = pd.read_csv(SCORE_FILE, encoding='utf-8')
    return df

def generate_virtual_game_data():
    teams = list(teams_info.keys())
    game_records = []
    
    start_date = datetime(2023, 10, 25)
    end_date = datetime(2024, 4, 15)
    
    game_id = 1
    
    current_date = start_date
    while current_date <= end_date:
        if random.random() < 0.7:
            num_games = random.randint(2, 8)
            used_teams = set()
            
            for _ in range(num_games):
                available_teams = [t for t in teams if t not in used_teams]
                if len(available_teams) < 2:
                    break
                    
                home_team = random.choice(available_teams)
                used_teams.add(home_team)
                
                available_teams = [t for t in available_teams if t not in used_teams]
                if not available_teams:
                    used_teams.remove(home_team)
                    break
                    
                away_team = random.choice(available_teams)
                used_teams.add(away_team)
                
                home_win_rate = round(random.uniform(0.4, 0.75), 3)
                away_win_rate = round(random.uniform(0.35, 0.7), 3)
                
                home_avg_score = round(random.uniform(105, 120), 1)
                away_avg_score = round(random.uniform(102, 118), 1)
                home_avg_lost = round(random.uniform(100, 115), 1)
                away_avg_lost = round(random.uniform(102, 117), 1)
                
                core_player_score = round(random.uniform(20, 35), 1)
                core_player_rebound = round(random.uniform(5, 12), 1)
                core_player_assist = round(random.uniform(4, 10), 1)
                
                player_status = random.choice(['优秀', '良好', '一般', '低迷'])
                
                score_diff = (home_win_rate - away_win_rate) * 10 + random.uniform(-8, 8)
                home_win = 1 if score_diff > 0 else 0
                
                if home_win:
                    home_score = int(home_avg_score + random.uniform(0, 15))
                    away_score = int(away_avg_score - random.uniform(0, 10))
                    if home_score <= away_score:
                        home_score = away_score + random.randint(1, 12)
                else:
                    home_score = int(home_avg_score - random.uniform(0, 10))
                    away_score = int(away_avg_score + random.uniform(0, 15))
                    if away_score <= home_score:
                        away_score = home_score + random.randint(1, 12)
                
                game_records.append({
                    '比赛ID': game_id,
                    '比赛日期': current_date.strftime('%Y-%m-%d'),
                    '主队': home_team,
                    '客队': away_team,
                    '主客场': '主场' if home_win else '客场',
                    '主队近期胜率': home_win_rate,
                    '客队近期胜率': away_win_rate,
                    '主队核心球员得分': core_player_score,
                    '主队核心球员篮板': core_player_rebound,
                    '主队核心球员助攻': core_player_assist,
                    '客队核心球员得分': round(core_player_score * random.uniform(0.8, 1.2), 1),
                    '客队核心球员篮板': round(core_player_rebound * random.uniform(0.8, 1.2), 1),
                    '客队核心球员助攻': round(core_player_assist * random.uniform(0.8, 1.2), 1),
                    '主队球员状态': player_status,
                    '客队球员状态': random.choice(['优秀', '良好', '一般', '低迷']),
                    '主队平均得分': home_avg_score,
                    '主队平均失分': home_avg_lost,
                    '客队平均得分': away_avg_score,
                    '客队平均失分': away_avg_lost,
                    '主队最终得分': home_score,
                    '客队最终得分': away_score,
                    '主队获胜': home_win
                })
                
                game_id += 1
        
        current_date += timedelta(days=1)
    
    df = pd.DataFrame(game_records)
    df.to_csv(GAME_DATA_FILE, index=False, encoding='utf-8-sig')
    return df

def get_game_data():
    if not os.path.exists(GAME_DATA_FILE):
        return generate_virtual_game_data()
    return pd.read_csv(GAME_DATA_FILE, encoding='utf-8-sig')

def train_prediction_model():
    game_df = get_game_data()
    
    status_mapping = {'低迷': 0, '一般': 1, '良好': 2, '优秀': 3}
    
    features = pd.DataFrame()
    features['胜率差'] = game_df['主队近期胜率'] - game_df['客队近期胜率']
    features['得分差'] = game_df['主队平均得分'] - game_df['客队平均得分']
    features['失分差'] = game_df['主队平均失分'] - game_df['客队平均失分']
    features['核心得分差'] = game_df['主队核心球员得分'] - game_df['客队核心球员得分']
    features['核心篮板差'] = game_df['主队核心球员篮板'] - game_df['客队核心球员篮板']
    features['核心助攻差'] = game_df['主队核心球员助攻'] - game_df['客队核心球员助攻']
    features['主队状态'] = game_df['主队球员状态'].map(status_mapping)
    features['客队状态'] = game_df['客队球员状态'].map(status_mapping)
    features['状态差'] = features['主队状态'] - features['客队状态']
    features['主场优势'] = 1
    
    X = features[['胜率差', '得分差', '失分差', '核心得分差', '状态差', '主场优势']].values
    y = game_df['主队获胜'].values
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = LogisticRegression(random_state=42, max_iter=1000)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    
    return model, accuracy

prediction_model, model_accuracy = train_prediction_model()

def predict_game(home_team, away_team):
    game_df = get_game_data()
    
    home_games = game_df[game_df['主队'] == home_team]
    away_games = game_df[game_df['客队'] == away_team]
    
    if len(home_games) == 0:
        home_win_rate = 0.55
        home_avg_score = 110
        home_avg_lost = 108
        home_core_score = 25
        home_status = '良好'
    else:
        home_win_rate = home_games['主队近期胜率'].mean()
        home_avg_score = home_games['主队平均得分'].mean()
        home_avg_lost = home_games['主队平均失分'].mean()
        home_core_score = home_games['主队核心球员得分'].mean()
        home_status = home_games['主队球员状态'].mode()[0] if len(home_games['主队球员状态'].mode()) > 0 else '良好'
    
    if len(away_games) == 0:
        away_win_rate = 0.5
        away_avg_score = 108
        away_avg_lost = 110
        away_core_score = 24
        away_status = '良好'
    else:
        away_win_rate = away_games['客队近期胜率'].mean()
        away_avg_score = away_games['客队平均得分'].mean()
        away_avg_lost = away_games['客队平均失分'].mean()
        away_core_score = away_games['客队核心球员得分'].mean()
        away_status = away_games['客队球员状态'].mode()[0] if len(away_games['客队球员状态'].mode()) > 0 else '良好'
    
    status_mapping = {'低迷': 0, '一般': 1, '良好': 2, '优秀': 3}
    home_status_val = status_mapping.get(home_status, 2)
    away_status_val = status_mapping.get(away_status, 2)
    
    features = np.array([[
        home_win_rate - away_win_rate,
        home_avg_score - away_avg_score,
        home_avg_lost - away_avg_lost,
        home_core_score - away_core_score,
        home_status_val - away_status_val,
        1
    ]])
    
    prediction = prediction_model.predict(features)[0]
    probabilities = prediction_model.predict_proba(features)[0]
    
    home_prob = probabilities[1]
    away_prob = probabilities[0]
    
    predicted_home_score = int(home_avg_score + random.uniform(-5, 10))
    predicted_away_score = int(away_avg_score + random.uniform(-5, 10))
    
    if prediction == 1 and predicted_home_score <= predicted_away_score:
        predicted_home_score = predicted_away_score + random.randint(1, 10)
    elif prediction == 0 and predicted_away_score <= predicted_home_score:
        predicted_away_score = predicted_home_score + random.randint(1, 10)
    
    result = {
        '主队': home_team,
        '客队': away_team,
        '预测主队获胜': bool(prediction),
        '主队胜率': round(home_prob * 100, 1),
        '客队胜率': round(away_prob * 100, 1),
        '预测主队得分': predicted_home_score,
        '预测客队得分': predicted_away_score,
        '模型准确率': round(model_accuracy * 100, 1),
        '主队数据': {
            '近期胜率': round(home_win_rate * 100, 1),
            '平均得分': round(home_avg_score, 1),
            '平均失分': round(home_avg_lost, 1),
            '核心球员得分': round(home_core_score, 1),
            '状态': home_status
        },
        '客队数据': {
            '近期胜率': round(away_win_rate * 100, 1),
            '平均得分': round(away_avg_score, 1),
            '平均失分': round(away_avg_lost, 1),
            '核心球员得分': round(away_core_score, 1),
            '状态': away_status
        }
    }
    
    return result

def perform_clustering():
    players = get_players_data()
    
    X = preprocessing.minmax_scale(players[['得分', '罚球命中率', '命中率', '三分命中率']])
    X = pd.DataFrame(X, columns=['得分', '罚球命中率', '命中率', '三分命中率'])
    
    kmeans = KMeans(n_clusters=4, random_state=42)
    kmeans.fit(X)
    
    players['cluster'] = kmeans.labels_
    
    centers = []
    for i in sorted(players.cluster.unique()):
        centers.append(players.loc[players.cluster == i, ['得分', '罚球命中率', '命中率', '三分命中率']].mean())
    centers = np.array(centers)
    
    cluster_names = []
    for i, center in enumerate(centers):
        score = center[0]
        fg = center[2]
        three = center[3]
        
        if score > 0.7 and three > 0.6:
            name = '超级得分手(外线型)'
        elif score > 0.7 and fg > 0.6:
            name = '超级得分手(内线型)'
        elif score > 0.5 and three > 0.5:
            name = '全能外线球员'
        elif score > 0.5 and fg > 0.5:
            name = '高效内线球员'
        elif three > 0.6:
            name = '三分专家'
        elif fg > 0.6:
            name = '内线效率型'
        else:
            name = '角色球员'
        
        cluster_names.append({'cluster': i, 'name': name, 'center': center.tolist()})
    
    players['cluster_name'] = players['cluster'].map({c['cluster']: c['name'] for c in cluster_names})
    
    return players, cluster_names, centers

def create_radar_chart(player_indices=None):
    players = get_players_data()
    
    if player_indices is None or len(player_indices) == 0:
        player_indices = [0, 1, 2, 3]
    
    player_indices = [min(i, len(players)-1) for i in player_indices]
    
    radar_cols = ['得分', '命中率', '三分命中率', '罚球命中率', '上场时间']
    data = players[radar_cols].copy()
    
    for col in radar_cols:
        min_val = data[col].min()
        max_val = data[col].max()
        data[col] = (data[col] - min_val) / (max_val - min_val) if max_val != min_val else 0.5
    
    labels = ['得分', '命中率', '三分命中率', '罚球命中率', '上场时间']
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F']
    
    N = len(labels)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False)
    angles = np.concatenate((angles, [angles[0]]))
    
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(polar=True))
    
    for idx, p_idx in enumerate(player_indices):
        values = data.iloc[p_idx].values
        values = np.concatenate((values, [values[0]]))
        
        color = colors[idx % len(colors)]
        ax.plot(angles, values, 'o-', linewidth=2, label=players.iloc[p_idx]['球员'], color=color)
        ax.fill(angles, values, alpha=0.25, color=color)
    
    ax.set_thetagrids(angles[:-1] * 180 / np.pi, labels, fontsize=12)
    ax.set_ylim(0, 1.1)
    ax.grid(True)
    
    plt.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=10)
    plt.title('球员数据雷达图对比', fontsize=16, pad=20)
    
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
    plt.close()
    img_buffer.seek(0)
    
    return base64.b64encode(img_buffer.getvalue()).decode()

def create_clustering_chart():
    players, cluster_names, centers = perform_clustering()
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    ax1 = axes[0]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
    markers = ['o', 's', '^', 'D']
    
    for cluster in sorted(players['cluster'].unique()):
        cluster_data = players[players['cluster'] == cluster]
        ax1.scatter(cluster_data['得分'], cluster_data['命中率'], 
                    c=colors[cluster], marker=markers[cluster], 
                    label=cluster_names[cluster]['name'], alpha=0.7, s=80)
    
    ax1.scatter(centers[:, 0], centers[:, 2], c='black', marker='*', s=200, label='簇中心')
    ax1.set_xlabel('得分', fontsize=12)
    ax1.set_ylabel('命中率', fontsize=12)
    ax1.set_title('球员聚类分析(得分vs命中率)', fontsize=14)
    ax1.legend(fontsize=8)
    ax1.grid(True, alpha=0.3)
    
    ax2 = axes[1]
    for cluster in sorted(players['cluster'].unique()):
        cluster_data = players[players['cluster'] == cluster]
        ax2.scatter(cluster_data['得分'], cluster_data['三分命中率'], 
                    c=colors[cluster], marker=markers[cluster], 
                    label=cluster_names[cluster]['name'], alpha=0.7, s=80)
    
    ax2.scatter(centers[:, 0], centers[:, 3], c='black', marker='*', s=200, label='簇中心')
    ax2.set_xlabel('得分', fontsize=12)
    ax2.set_ylabel('三分命中率', fontsize=12)
    ax2.set_title('球员聚类分析(得分vs三分命中率)', fontsize=14)
    ax2.legend(fontsize=8)
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
    plt.close()
    img_buffer.seek(0)
    
    return base64.b64encode(img_buffer.getvalue()).decode()

def create_score_comparison_chart():
    players = get_players_data()
    
    top_players = players.head(15)
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    
    ax1 = axes[0, 0]
    y_pos = np.arange(len(top_players))
    ax1.barh(y_pos, top_players['得分'], color='#FF6B6B', alpha=0.8)
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(top_players['球员'], fontsize=8)
    ax1.set_xlabel('得分', fontsize=11)
    ax1.set_title('TOP15球员得分排行', fontsize=13)
    ax1.invert_yaxis()
    
    ax2 = axes[0, 1]
    ax2.scatter(top_players['得分'], top_players['命中率'], 
                c='#4ECDC4', s=100, alpha=0.7)
    for i, row in top_players.iterrows():
        ax2.annotate(row['球员'], (row['得分'], row['命中率']), 
                     fontsize=7, xytext=(3, 3), textcoords='offset points')
    ax2.set_xlabel('得分', fontsize=11)
    ax2.set_ylabel('命中率', fontsize=11)
    ax2.set_title('得分与命中率关系', fontsize=13)
    ax2.grid(True, alpha=0.3)
    
    ax3 = axes[1, 0]
    ax3.scatter(top_players['三分命中率'], top_players['罚球命中率'], 
                c='#45B7D1', s=100, alpha=0.7)
    for i, row in top_players.iterrows():
        ax3.annotate(row['球员'], (row['三分命中率'], row['罚球命中率']), 
                     fontsize=7, xytext=(3, 3), textcoords='offset points')
    ax3.set_xlabel('三分命中率', fontsize=11)
    ax3.set_ylabel('罚球命中率', fontsize=11)
    ax3.set_title('三分命中率与罚球命中率关系', fontsize=13)
    ax3.grid(True, alpha=0.3)
    
    ax4 = axes[1, 1]
    efficiency_data = top_players[['球员', '命中率', '三分命中率', '罚球命中率']].copy()
    efficiency_data['综合效率'] = (efficiency_data['命中率'] + efficiency_data['三分命中率'] + efficiency_data['罚球命中率']) / 3
    efficiency_data = efficiency_data.sort_values('综合效率', ascending=False)
    
    y_pos2 = np.arange(len(efficiency_data))
    ax4.barh(y_pos2, efficiency_data['综合效率'], color='#96CEB4', alpha=0.8)
    ax4.set_yticks(y_pos2)
    ax4.set_yticklabels(efficiency_data['球员'], fontsize=8)
    ax4.set_xlabel('综合效率指数', fontsize=11)
    ax4.set_title('TOP15球员综合效率排行', fontsize=13)
    ax4.invert_yaxis()
    
    plt.tight_layout()
    
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight')
    plt.close()
    img_buffer.seek(0)
    
    return base64.b64encode(img_buffer.getvalue()).decode()

def generate_player_story(player_name):
    players = get_players_data()
    
    player = players[players['球员'].str.contains(player_name, na=False)]
    if len(player) == 0:
        return "未找到该球员数据"
    
    player = player.iloc[0]
    rank = player['排名']
    total_players = len(players)
    
    score = player['得分']
    fg = player['命中率'] * 100
    three_pt = player['三分命中率'] * 100
    ft = player['罚球命中率'] * 100
    minutes = player['上场时间']
    
    avg_score = players['得分'].mean()
    avg_fg = players['命中率'].mean() * 100
    avg_three = players['三分命中率'].mean() * 100
    avg_ft = players['罚球命中率'].mean() * 100
    avg_minutes = players['上场时间'].mean()
    
    story_parts = []
    
    story_parts.append(f"【球员综合分析报告】")
    story_parts.append(f"\n球员：{player['球员']}")
    story_parts.append(f"球队：{player['球队']}")
    story_parts.append(f"联赛排名：第{rank}名（共{total_players}名球员）")
    
    if rank <= 5:
        story_parts.append(f"\n⭐ 总体评价：{player['球员']}是联盟顶级球星，综合实力排名联盟前5，是球队的绝对核心。")
    elif rank <= 15:
        story_parts.append(f"\n⭐ 总体评价：{player['球员']}是全明星级别的球员，综合实力排名联盟上游，是球队的重要得分点。")
    elif rank <= 30:
        story_parts.append(f"\n⭐ 总体评价：{player['球员']}是优秀的首发球员，在联盟中处于中上游水平。")
    else:
        story_parts.append(f"\n⭐ 总体评价：{player['球员']}是角色球员或正在成长中的年轻球员。")
    
    story_parts.append(f"\n【得分能力分析】")
    story_parts.append(f"场均得分：{score}分（联盟平均：{avg_score:.1f}分）")
    
    if score >= 28:
        story_parts.append(f"🔥 得分能力：{player['球员']}的得分能力极其出色，场均{score}分属于联盟顶级得分手水平，是球队进攻端的绝对依赖。")
    elif score >= 24:
        story_parts.append(f"🔥 得分能力：{player['球员']}的得分能力非常强，场均{score}分属于全明星级别，能够稳定地为球队贡献得分。")
    elif score >= 20:
        story_parts.append(f"🔥 得分能力：{player['球员']}的得分能力良好，场均{score}分是球队可靠的得分点。")
    else:
        story_parts.append(f"🔥 得分能力：{player['球员']}的得分能力有待提升，场均{score}分属于角色球员水平。")
    
    story_parts.append(f"\n【投篮效率分析】")
    story_parts.append(f"投篮命中率：{fg:.1f}%（联盟平均：{avg_fg:.1f}%）")
    story_parts.append(f"三分命中率：{three_pt:.1f}%（联盟平均：{avg_three:.1f}%）")
    story_parts.append(f"罚球命中率：{ft:.1f}%（联盟平均：{avg_ft:.1f}%）")
    
    if fg >= 52:
        story_parts.append(f"🎯 投篮效率：{player['球员']}的投篮命中率高达{fg:.1f}%，效率非常出色，可能以内线进攻为主。")
    elif fg >= 46:
        story_parts.append(f"🎯 投篮效率：{player['球员']}的投篮命中率{fg:.1f}%，处于联盟优秀水平。")
    else:
        story_parts.append(f"🎯 投篮效率：{player['球员']}的投篮命中率{fg:.1f}%，有提升空间。")
    
    if three_pt >= 38:
        story_parts.append(f"🎯 三分能力：{player['球员']}的三分命中率{three_pt:.1f}%，是联盟顶级的三分射手，外线威胁巨大。")
    elif three_pt >= 35:
        story_parts.append(f"🎯 三分能力：{player['球员']}的三分命中率{three_pt:.1f}%，属于联盟优秀水平，具备可靠的外线投射能力。")
    elif three_pt >= 32:
        story_parts.append(f"🎯 三分能力：{player['球员']}的三分命中率{three_pt:.1f}%，处于联盟平均水平。")
    else:
        story_parts.append(f"🎯 三分能力：{player['球员']}的三分命中率{three_pt:.1f}%，三分不是其强项，可能更多依赖内线进攻。")
    
    if ft >= 88:
        story_parts.append(f"🎯 罚球能力：{player['球员']}的罚球命中率{ft:.1f}%，是优秀的罚球手，关键时刻值得信赖。")
    elif ft >= 80:
        story_parts.append(f"🎯 罚球能力：{player['球员']}的罚球命中率{ft:.1f}%，处于联盟良好水平。")
    else:
        story_parts.append(f"🎯 罚球能力：{player['球员']}的罚球命中率{ft:.1f}%，罚球是需要改进的环节。")
    
    story_parts.append(f"\n【上场时间与角色定位】")
    story_parts.append(f"场均上场时间：{minutes}分钟（联盟平均：{avg_minutes:.1f}分钟）")
    
    if minutes >= 35:
        story_parts.append(f"⏱️ 角色定位：{player['球员']}场均上场{minutes}分钟，是球队的绝对核心，出场时间联盟顶级，承担着巨大的比赛责任。")
    elif minutes >= 32:
        story_parts.append(f"⏱️ 角色定位：{player['球员']}场均上场{minutes}分钟，是球队的重要首发球员，上场时间充足。")
    elif minutes >= 28:
        story_parts.append(f"⏱️ 角色定位：{player['球员']}场均上场{minutes}分钟，是稳定的轮换球员。")
    else:
        story_parts.append(f"⏱️ 角色定位：{player['球员']}场均上场{minutes}分钟，属于角色球员或板凳球员。")
    
    story_parts.append(f"\n【综合优势与不足】")
    
    strengths = []
    weaknesses = []
    
    if score > avg_score + 3:
        strengths.append("得分能力远超联盟平均")
    elif score > avg_score:
        strengths.append("得分能力优于联盟平均")
    
    if fg > avg_fg + 3:
        strengths.append("投篮效率非常出色")
    elif fg > avg_fg:
        strengths.append("投篮效率良好")
    
    if three_pt > avg_three + 3:
        strengths.append("三分投射精准")
    elif three_pt > avg_three:
        strengths.append("三分能力合格")
    
    if ft > avg_ft + 5:
        strengths.append("罚球精准稳定")
    elif ft > avg_ft:
        strengths.append("罚球良好")
    
    if minutes > avg_minutes + 2:
        strengths.append("球队地位重要，上场时间充足")
    
    if score < avg_score - 2:
        weaknesses.append("得分能力有提升空间")
    if fg < avg_fg - 2:
        weaknesses.append("投篮效率需要改进")
    if three_pt < avg_three - 3:
        weaknesses.append("三分投射是短板")
    if ft < avg_ft - 5:
        weaknesses.append("罚球需要加强")
    
    if strengths:
        story_parts.append(f"✅ 优势：{'，'.join(strengths)}")
    else:
        story_parts.append(f"✅ 优势：表现较为均衡")
    
    if weaknesses:
        story_parts.append(f"❌ 不足：{'，'.join(weaknesses)}")
    else:
        story_parts.append(f"❌ 不足：没有明显短板")
    
    story_parts.append(f"\n【与其他球员对比】")
    
    top_scorer = players.iloc[0]
    avg_player = players.iloc[len(players)//2]
    
    story_parts.append(f"与得分王{top_scorer['球员']}（场均{top_scorer['得分']}分）相比，{player['球员']}的得分差距为{top_scorer['得分'] - score:.1f}分。")
    story_parts.append(f"与联盟中游球员相比，{player['球员']}的表现{'更为出色' if score > avg_player['得分'] else '尚有差距'}。")
    
    story_parts.append(f"\n{'='*50}")
    story_parts.append(f"报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return '\n'.join(story_parts)

def generate_comprehensive_report():
    players = get_players_data()
    clustered_players, cluster_names, centers = perform_clustering()
    
    report_parts = []
    
    report_parts.append("=" * 60)
    report_parts.append("NBA球员数据分析综合报告")
    report_parts.append("=" * 60)
    report_parts.append(f"\n报告生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_parts.append(f"分析球员数量：{len(players)}人")
    
    report_parts.append(f"\n{'='*60}")
    report_parts.append("一、得分榜TOP10球员概况")
    report_parts.append("-" * 60)
    
    top10 = players.head(10)
    for idx, (_, player) in enumerate(top10.iterrows(), 1):
        report_parts.append(f"\n{idx}. {player['球员']} ({player['球队']})")
        report_parts.append(f"   场均得分：{player['得分']}分 | 命中率：{player['命中率']*100:.1f}%")
        report_parts.append(f"   三分命中率：{player['三分命中率']*100:.1f}% | 罚球命中率：{player['罚球命中率']*100:.1f}%")
        report_parts.append(f"   上场时间：{player['上场时间']}分钟")
    
    report_parts.append(f"\n{'='*60}")
    report_parts.append("二、聚类分析结果")
    report_parts.append("-" * 60)
    
    for cluster_info in cluster_names:
        cluster = cluster_info['cluster']
        name = cluster_info['name']
        count = len(clustered_players[clustered_players['cluster'] == cluster])
        center = cluster_info['center']
        
        report_parts.append(f"\n【类别{cluster}】{name}")
        report_parts.append(f"   球员数量：{count}人")
        report_parts.append(f"   平均得分：{center[0]:.1f}分（标准化）")
        report_parts.append(f"   平均命中率：{center[2]*100:.1f}%（标准化）")
        report_parts.append(f"   平均三分命中率：{center[3]*100:.1f}%（标准化）")
        
        cluster_players = clustered_players[clustered_players['cluster'] == cluster]
        player_names = cluster_players['球员'].head(5).tolist()
        report_parts.append(f"   代表球员：{'、'.join(player_names)}{'等' if len(cluster_players) > 5 else ''}")
    
    report_parts.append(f"\n{'='*60}")
    report_parts.append("三、联盟整体数据分析")
    report_parts.append("-" * 60)
    
    avg_score = players['得分'].mean()
    max_score = players['得分'].max()
    min_score = players['得分'].min()
    
    avg_fg = players['命中率'].mean() * 100
    avg_three = players['三分命中率'].mean() * 100
    avg_ft = players['罚球命中率'].mean() * 100
    
    report_parts.append(f"\n得分统计：")
    report_parts.append(f"   平均得分：{avg_score:.1f}分")
    report_parts.append(f"   最高得分：{max_score}分 ({players[players['得分']==max_score]['球员'].iloc[0]})")
    report_parts.append(f"   最低得分：{min_score}分")
    
    report_parts.append(f"\n命中率统计：")
    report_parts.append(f"   平均投篮命中率：{avg_fg:.1f}%")
    report_parts.append(f"   平均三分命中率：{avg_three:.1f}%")
    report_parts.append(f"   平均罚球命中率：{avg_ft:.1f}%")
    
    high_scorers = players[players['得分'] >= 25]
    report_parts.append(f"\n得分25+球员数量：{len(high_scorers)}人")
    if len(high_scorers) > 0:
        report_parts.append(f"   名单：{'、'.join(high_scorers['球员'].tolist())}")
    
    report_parts.append(f"\n{'='*60}")
    report_parts.append("四、球员类型分析")
    report_parts.append("-" * 60)
    
    high_scorers = players[players['得分'] >= 25]
    high_fg = players[players['命中率'] >= 0.52]
    high_three = players[players['三分命中率'] >= 0.38]
    high_ft = players[players['罚球命中率'] >= 0.88]
    
    report_parts.append(f"\n🔥 超级得分手（场均25+分）：{len(high_scorers)}人")
    if len(high_scorers) > 0:
        report_parts.append(f"   {'、'.join(high_scorers['球员'].tolist())}")
    
    report_parts.append(f"\n🎯 高效内线（命中率52%+）：{len(high_fg)}人")
    if len(high_fg) > 0:
        report_parts.append(f"   {'、'.join(high_fg['球员'].tolist())}")
    
    report_parts.append(f"\n🎯 神射手（三分命中率38%+）：{len(high_three)}人")
    if len(high_three) > 0:
        report_parts.append(f"   {'、'.join(high_three['球员'].tolist())}")
    
    report_parts.append(f"\n🎯 罚球大师（罚球命中率88%+）：{len(high_ft)}人")
    if len(high_ft) > 0:
        report_parts.append(f"   {'、'.join(high_ft['球员'].tolist())}")
    
    report_parts.append(f"\n{'='*60}")
    report_parts.append("五、总结与发现")
    report_parts.append("-" * 60)
    
    summary_points = [
        f"1. 本报告共分析了{len(players)}名NBA球员的综合数据。",
        f"2. 联盟场均得分为{avg_score:.1f}分，得分王{players.iloc[0]['球员']}以场均{max_score}分领跑。",
        f"3. 通过聚类分析，球员被分为{len(cluster_names)}个类别，涵盖了从超级得分手到角色球员的不同定位。",
        f"4. 联盟平均三分命中率为{avg_three:.1f}%，三分投射已成为现代篮球的重要武器。",
        f"5. 有{len(high_scorers)}名球员场均得分超过25分，展现了联盟顶级得分手的竞争激烈程度。"
    ]
    
    report_parts.append('\n'.join(summary_points))
    
    report_parts.append(f"\n{'='*60}")
    report_parts.append("报告结束")
    report_parts.append("=" * 60)
    
    return '\n'.join(report_parts)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/players')
def players():
    df = get_players_data()
    players_list = df.to_dict('records')
    return render_template('players.html', players=players_list)

@app.route('/analysis')
def analysis():
    return render_template('analysis.html')

@app.route('/api/clustering')
def api_clustering():
    try:
        players_data, cluster_names, centers = perform_clustering()
        chart_image = create_clustering_chart()
        
        clusters_summary = []
        for info in cluster_names:
            cluster_players = players_data[players_data['cluster'] == info['cluster']]
            clusters_summary.append({
                'name': info['name'],
                'count': len(cluster_players),
                'players': cluster_players['球员'].head(5).tolist()
            })
        
        return jsonify({
            'success': True,
            'chart': chart_image,
            'clusters': clusters_summary
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/score_analysis')
def api_score_analysis():
    try:
        chart_image = create_score_comparison_chart()
        players = get_players_data()
        
        stats = {
            'avg_score': round(players['得分'].mean(), 1),
            'max_score': players['得分'].max(),
            'min_score': players['得分'].min(),
            'avg_fg': round(players['命中率'].mean() * 100, 1),
            'avg_three': round(players['三分命中率'].mean() * 100, 1),
            'avg_ft': round(players['罚球命中率'].mean() * 100, 1)
        }
        
        return jsonify({
            'success': True,
            'chart': chart_image,
            'stats': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/radar')
def radar():
    players = get_players_data()
    players_list = players[['球员', '球队']].to_dict('records')
    return render_template('radar.html', players=players_list)

@app.route('/api/radar', methods=['POST'])
def api_radar():
    try:
        data = request.get_json()
        player_indices = data.get('indices', [0, 1, 2, 3])
        
        if not player_indices:
            player_indices = [0, 1, 2, 3]
        
        chart_image = create_radar_chart(player_indices)
        
        players = get_players_data()
        selected_players = []
        for idx in player_indices:
            if idx < len(players):
                p = players.iloc[idx]
                selected_players.append({
                    'name': p['球员'],
                    'team': p['球队'],
                    'score': p['得分'],
                    'fg': p['命中率'] * 100,
                    'three': p['三分命中率'] * 100,
                    'ft': p['罚球命中率'] * 100
                })
        
        return jsonify({
            'success': True,
            'chart': chart_image,
            'players': selected_players
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/story')
def story():
    players = get_players_data()
    players_list = players[['球员', '球队', '排名']].to_dict('records')
    return render_template('story.html', players=players_list)

@app.route('/api/story', methods=['POST'])
def api_story():
    try:
        data = request.get_json()
        player_name = data.get('player_name', '')
        
        if not player_name:
            return jsonify({'success': False, 'error': '请选择球员'})
        
        story = generate_player_story(player_name)
        
        return jsonify({
            'success': True,
            'story': story
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/report')
def report():
    return render_template('report.html')

@app.route('/api/report')
def api_report():
    try:
        report_content = generate_comprehensive_report()
        
        return jsonify({
            'success': True,
            'content': report_content
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/download_report')
def download_report():
    try:
        report_content = generate_comprehensive_report()
        
        filename = f"NBA球员分析报告_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = os.path.join(STATIC_DIR, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        return send_file(filepath, as_attachment=True, download_name=filename)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/prediction')
def prediction():
    teams = list(teams_info.keys())
    return render_template('prediction.html', teams=teams)

@app.route('/api/predict', methods=['POST'])
def api_predict():
    try:
        data = request.get_json()
        home_team = data.get('home_team', '')
        away_team = data.get('away_team', '')
        
        if not home_team or not away_team:
            return jsonify({'success': False, 'error': '请选择两支球队'})
        
        if home_team == away_team:
            return jsonify({'success': False, 'error': '主队和客队不能相同'})
        
        result = predict_game(home_team, away_team)
        
        return jsonify({
            'success': True,
            'result': result
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/game_data_preview')
def api_game_data_preview():
    try:
        game_df = get_game_data()
        preview = game_df.head(10).to_dict('records')
        total_count = len(game_df)
        
        return jsonify({
            'success': True,
            'preview': preview,
            'total': total_count,
            'columns': list(game_df.columns)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    if not os.path.exists('templates'):
        os.makedirs('templates')
    if not os.path.exists('static'):
        os.makedirs('static')
    
    print("=" * 50)
    print("NBA球员数据分析系统启动中...")
    print(f"球员数据加载完成，共{len(get_players_data())}名球员")
    print(f"虚拟比赛数据生成完成，共{len(get_game_data())}条记录")
    print(f"预测模型训练完成，准确率：{model_accuracy*100:.1f}%")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
