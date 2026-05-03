import pandas as pd
import numpy as np
from data_loader import merge_all_data, load_score_data, load_detailed_data
from config import WEIGHTS, FACTORS


class PlayerEvaluator:
    def __init__(self):
        self.weights = WEIGHTS
        self.factors = FACTORS
        self.player_data = None
        self.scores = None
        
    def load_data(self):
        self.player_data = merge_all_data()
        return self.player_data
    
    def normalize_data(self, df):
        normalized_df = df.copy()
        for col in ['得分', '命中率', '三分命中率', '罚球命中率', '篮板', '助攻', '抢断', '盖帽']:
            if col in df.columns:
                min_val = df[col].min()
                max_val = df[col].max()
                if max_val > min_val:
                    normalized_df[f'{col}_norm'] = (df[col] - min_val) / (max_val - min_val)
                else:
                    normalized_df[f'{col}_norm'] = 0.5
        return normalized_df
    
    def calculate_comprehensive_score(self, df):
        df = self.normalize_data(df)
        scores = []
        
        for idx, row in df.iterrows():
            total_score = 0
            factor_scores = {}
            
            for factor, cols in self.factors.items():
                factor_score = 0
                factor_weight = 0
                
                for col in cols:
                    norm_col = f'{col}_norm'
                    if norm_col in row.index and not pd.isna(row[norm_col]):
                        w = self.weights.get(col, 0.1)
                        factor_score += row[norm_col] * w
                        factor_weight += w
                
                if factor_weight > 0:
                    factor_scores[factor] = factor_score / factor_weight
                else:
                    factor_scores[factor] = 0
            
            for col in ['得分', '命中率', '三分命中率', '罚球命中率', '篮板', '助攻', '抢断', '盖帽']:
                norm_col = f'{col}_norm'
                if norm_col in row.index and not pd.isna(row[norm_col]):
                    w = self.weights.get(col, 0.1)
                    total_score += row[norm_col] * w
            
            scores.append({
                '球员': row['球员'],
                '球队': row['球队'] if '球队' in row.index else '',
                '综合评分': total_score * 100,
                '进攻评分': factor_scores.get('进攻', 0) * 100,
                '组织评分': factor_scores.get('组织', 0) * 100,
                '防守评分': factor_scores.get('防守', 0) * 100,
                '得分': row['得分'],
                '命中率': row['命中率'],
                '三分命中率': row['三分命中率'],
                '罚球命中率': row['罚球命中率'],
                '篮板': row['篮板'],
                '助攻': row['助攻'],
                '抢断': row['抢断'],
                '盖帽': row['盖帽']
            })
        
        return pd.DataFrame(scores)
    
    def evaluate(self):
        if self.player_data is None:
            self.load_data()
        
        self.scores = self.calculate_comprehensive_score(self.player_data)
        self.scores = self.scores.sort_values('综合评分', ascending=False).reset_index(drop=True)
        self.scores['综合排名'] = self.scores.index + 1
        
        return self.scores
    
    def get_player_rankings(self, top_n=None):
        if self.scores is None:
            self.evaluate()
        
        rankings = self.scores[['综合排名', '球员', '球队', '综合评分', '进攻评分', '组织评分', '防守评分', '得分', '篮板', '助攻']].copy()
        
        if top_n:
            rankings = rankings.head(top_n)
        
        return rankings
    
    def get_player_by_name(self, player_name):
        if self.scores is None:
            self.evaluate()
        
        player = self.scores[self.scores['球员'].str.contains(player_name, case=False, na=False)]
        if len(player) > 0:
            return player.iloc[0]
        return None
    
    def calculate_per_like_score(self, player_row):
        score = player_row['得分']
        reb = player_row['篮板']
        ast = player_row['助攻']
        stl = player_row['抢断']
        blk = player_row['盖帽']
        fg_pct = player_row['命中率']
        ft_pct = player_row['罚球命中率']
        
        per_like = (
            score * 1.0 +
            reb * 0.7 +
            ast * 0.8 +
            stl * 1.2 +
            blk * 1.2 +
            fg_pct * 20 +
            ft_pct * 15
        )
        return per_like
    
    def analyze_player_strengths_weaknesses(self, player_name):
        player = self.get_player_by_name(player_name)
        if player is None:
            return None
        
        if self.scores is None:
            self.evaluate()
        
        all_players = self.scores
        
        stats = {
            '得分': player['得分'],
            '命中率': player['命中率'],
            '三分命中率': player['三分命中率'],
            '罚球命中率': player['罚球命中率'],
            '篮板': player['篮板'],
            '助攻': player['助攻'],
            '抢断': player['抢断'],
            '盖帽': player['盖帽']
        }
        
        strengths = []
        weaknesses = []
        
        for stat, value in stats.items():
            median = all_players[stat].median()
            percentile = (all_players[stat] < value).mean() * 100
            
            if percentile > 75:
                strengths.append(f"{stat}优秀（超过{percentile:.1f}%的球员）")
            elif percentile < 25:
                weaknesses.append(f"{stat}较弱（仅超过{percentile:.1f}%的球员）")
        
        analysis = {
            '球员': player['球员'],
            '综合排名': player['综合排名'],
            '综合评分': player['综合评分'],
            '进攻评分': player['进攻评分'],
            '组织评分': player['组织评分'],
            '防守评分': player['防守评分'],
            '优势': strengths if strengths else ['表现均衡，无明显短板'],
            '短板': weaknesses if weaknesses else ['表现均衡，无明显短板'],
            '各项数据': stats
        }
        
        return analysis


def main():
    evaluator = PlayerEvaluator()
    rankings = evaluator.evaluate()
    print("=" * 80)
    print("NBA球员综合评分排行榜（Top 10）")
    print("=" * 80)
    print(rankings.head(10)[['综合排名', '球员', '球队', '综合评分', '进攻评分', '组织评分', '防守评分']])
    
    print("\n" + "=" * 80)
    print("球员详细分析示例（斯蒂芬-库里）")
    print("=" * 80)
    analysis = evaluator.analyze_player_strengths_weaknesses('库里')
    if analysis:
        print(f"球员: {analysis['球员']}")
        print(f"综合排名: 第{analysis['综合排名']}名")
        print(f"综合评分: {analysis['综合评分']:.2f}")
        print(f"进攻评分: {analysis['进攻评分']:.2f}")
        print(f"组织评分: {analysis['组织评分']:.2f}")
        print(f"防守评分: {analysis['防守评分']:.2f}")
        print(f"\n优势: {', '.join(analysis['优势'])}")
        print(f"短板: {', '.join(analysis['短板'])}")


if __name__ == '__main__':
    main()
