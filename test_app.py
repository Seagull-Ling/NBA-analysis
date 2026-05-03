import sys
import os

print('Step 1: Testing imports...')
from flask import Flask
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn import preprocessing
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
print('All imports OK')

print('Step 2: Testing Flask app creation...')
app = Flask(__name__)
print('Flask app created OK')

print('Step 3: Testing data loading...')
SCORE_FILE = 'score.csv'
players = pd.read_csv(SCORE_FILE, encoding='utf-8')
print(f'Players loaded: {len(players)}')

print('Step 4: Testing clustering...')
X = preprocessing.minmax_scale(players[['得分','罚球命中率','命中率','三分命中率']])
X = pd.DataFrame(X, columns=['得分','罚球命中率','命中率','三分命中率'])
kmeans = KMeans(n_clusters=4, random_state=42)
kmeans.fit(X)
players['cluster'] = kmeans.labels_
print(f'Clustering done, clusters: {players["cluster"].nunique()}')

print('Step 5: Testing virtual game data generation...')
teams = ['76人', '雄鹿', '老鹰', '独行侠', '公牛', '掘金', '凯尔特人', '太阳', '爵士', '勇士',
         '森林狼', '国王', '猛龙', '骑士', '热火', '黄蜂', '尼克斯', '湖人', '灰熊', '鹈鹕',
         '奇才', '马刺', '快船', '魔术', '活塞', '火箭', '开拓者', '雷霆', '步行者', '篮网']

print(f'Teams defined: {len(teams)}')

print('Step 6: Testing logistic regression...')
from datetime import datetime, timedelta
import random

start_date = datetime(2023, 10, 25)
game_records = []

for i in range(100):
    home_team = random.choice(teams)
    away_team = random.choice([t for t in teams if t != home_team])
    home_win_rate = round(random.uniform(0.4, 0.75), 3)
    away_win_rate = round(random.uniform(0.35, 0.7), 3)
    home_score = int(random.uniform(100, 125))
    away_score = int(random.uniform(98, 123))
    home_win = 1 if home_score > away_score else 0
    
    game_records.append({
        '主队近期胜率': home_win_rate,
        '客队近期胜率': away_win_rate,
        '主队平均得分': round(random.uniform(105, 120), 1),
        '客队平均得分': round(random.uniform(102, 118), 1),
        '主队平均失分': round(random.uniform(100, 115), 1),
        '客队平均失分': round(random.uniform(102, 117), 1),
        '主队核心球员得分': round(random.uniform(20, 35), 1),
        '客队核心球员得分': round(random.uniform(20, 35), 1),
        '主队球员状态': random.choice(['优秀', '良好', '一般', '低迷']),
        '客队球员状态': random.choice(['优秀', '良好', '一般', '低迷']),
        '主队获胜': home_win
    })

game_df = pd.DataFrame(game_records)
print(f'Virtual game data created: {len(game_df)} records')

status_mapping = {'低迷': 0, '一般': 1, '良好': 2, '优秀': 3}

features = pd.DataFrame()
features['胜率差'] = game_df['主队近期胜率'] - game_df['客队近期胜率']
features['得分差'] = game_df['主队平均得分'] - game_df['客队平均得分']
features['失分差'] = game_df['主队平均失分'] - game_df['客队平均失分']
features['核心得分差'] = game_df['主队核心球员得分'] - game_df['客队核心球员得分']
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

print(f'Prediction model trained, accuracy: {accuracy*100:.1f}%')

print('Step 7: Testing matplotlib...')
fig, ax = plt.subplots(figsize=(8, 6))
ax.bar([1, 2, 3], [10, 20, 15])
ax.set_title('Test Plot')

import io
import base64

img_buffer = io.BytesIO()
plt.savefig(img_buffer, format='png', dpi=100)
plt.close()
img_buffer.seek(0)

img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
print(f'Matplotlib test OK, image size: {len(img_base64)} chars')

print('=' * 50)
print('ALL TESTS PASSED!')
print('=' * 50)
