import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
REPORT_DIR = os.path.join(BASE_DIR, 'reports')

SCORE_CSV = os.path.join(BASE_DIR, 'score.csv')
SCORE_FOURTH_CSV = os.path.join(BASE_DIR, 'ScoreFouth.csv')
KURANT_CSV = os.path.join(BASE_DIR, 'Kurant.csv')
KURANTTTT_CSV = os.path.join(BASE_DIR, 'Kurantttt.csv')

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

WEIGHTS = {
    '得分': 0.25,
    '命中率': 0.15,
    '三分命中率': 0.10,
    '罚球命中率': 0.08,
    '篮板': 0.12,
    '助攻': 0.12,
    '抢断': 0.09,
    '盖帽': 0.09
}

FACTORS = {
    '进攻': ['得分', '命中率', '三分命中率', '罚球命中率'],
    '组织': ['助攻'],
    '防守': ['篮板', '抢断', '盖帽']
}
