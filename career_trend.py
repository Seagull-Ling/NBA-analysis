import pandas as pd
import numpy as np
from data_loader import load_season_data, get_player_season_data, get_available_players


class CareerTrendAnalyzer:
    def __init__(self):
        self.season_data = load_season_data()
        self.available_players = get_available_players()
    
    def get_player_trend(self, player_name):
        player_data = get_player_season_data(player_name)
        if player_data.empty:
            return None
        
        player_data = player_data.sort_values('赛季')
        return player_data
    
    def calculate_trend_slope(self, player_data, column):
        if player_data.empty or len(player_data) < 2:
            return 0
        
        x = np.arange(len(player_data))
        y = player_data[column].values
        
        try:
            slope, _ = np.polyfit(x, y, 1)
            return slope
        except:
            return 0
    
    def analyze_career_stage(self, player_name):
        player_data = self.get_player_trend(player_name)
        if player_data is None or player_data.empty:
            return None
        
        stats_to_analyze = ['得分', '命中率', '篮板', '助攻']
        trends = {}
        
        for stat in stats_to_analyze:
            if stat in player_data.columns:
                slope = self.calculate_trend_slope(player_data, stat)
                latest_3 = player_data.tail(3)[stat].mean() if len(player_data) >= 3 else player_data[stat].mean()
                career_avg = player_data[stat].mean()
                
                trends[stat] = {
                    '斜率': slope,
                    '近3赛季均值': latest_3,
                    '生涯均值': career_avg,
                    '趋势': '上升' if slope > 0.1 else '下降' if slope < -0.1 else '稳定'
                }
        
        latest_season = player_data.iloc[-1]
        career_high = player_data['得分'].max()
        career_high_season = player_data.loc[player_data['得分'].idxmax(), '赛季']
        
        overall_slope = self.calculate_trend_slope(player_data, '得分')
        recent_3 = player_data.tail(3)
        recent_slope = self.calculate_trend_slope(recent_3, '得分') if len(recent_3) >= 2 else 0
        
        if recent_slope > 0.3:
            stage = '上升期'
        elif recent_slope < -0.3:
            stage = '下滑期'
        elif overall_slope > 0.1:
            stage = '缓慢上升期'
        elif overall_slope < -0.1:
            stage = '缓慢下滑期'
        else:
            stage = '稳定期'
        
        analysis = {
            '球员': player_name,
            '生涯阶段': stage,
            '赛季数': len(player_data),
            '最新赛季数据': {
                '赛季': latest_season['赛季'],
                '得分': latest_season['得分'],
                '命中率': latest_season['命中率'],
                '篮板': latest_season['篮板'],
                '助攻': latest_season['助攻'],
                '抢断': latest_season['抢断'],
                '盖帽': latest_season['盖帽']
            },
            '生涯最高分': {
                '赛季': career_high_season,
                '得分': career_high
            },
            '各项趋势': trends,
            '详细数据': player_data
        }
        
        return analysis
    
    def compare_players_trend(self, player_names):
        comparisons = []
        for name in player_names:
            analysis = self.analyze_career_stage(name)
            if analysis:
                comparisons.append(analysis)
        return comparisons


def generate_sample_player_data(player_name, base_stats, num_seasons=10):
    seasons = []
    for i in range(num_seasons):
        year = 2015 + i
        trend_factor = 1 + (i - num_seasons/2) * 0.02 + np.random.normal(0, 0.05)
        
        season_data = {
            '赛季': f'{year}',
            '得分': base_stats['得分'] * trend_factor + np.random.normal(0, 2),
            '命中率': base_stats['命中率'] * (1 + np.random.normal(0, 0.03)),
            '三分命中率': base_stats['三分命中率'] * (1 + np.random.normal(0, 0.05)),
            '罚球命中率': base_stats['罚球命中率'] * (1 + np.random.normal(0, 0.02)),
            '篮板': base_stats['篮板'] * trend_factor * 0.9 + np.random.normal(0, 0.5),
            '助攻': base_stats['助攻'] * trend_factor * 1.1 + np.random.normal(0, 0.5),
            '抢断': base_stats['抢断'] * (1 + np.random.normal(0, 0.1)),
            '盖帽': base_stats['盖帽'] * (1 + np.random.normal(0, 0.1)),
            '球员': player_name
        }
        seasons.append(season_data)
    
    return pd.DataFrame(seasons)


def main():
    print("=" * 80)
    print("球员发展轨迹分析")
    print("=" * 80)
    
    analyzer = CareerTrendAnalyzer()
    
    print(f"\n可用球员: {analyzer.available_players}")
    
    for player in analyzer.available_players:
        print(f"\n{'='*80}")
        print(f"分析: {player}")
        print("=" * 80)
        
        analysis = analyzer.analyze_career_stage(player)
        if analysis:
            print(f"球员: {analysis['球员']}")
            print(f"生涯阶段: {analysis['生涯阶段']}")
            print(f"赛季数: {analysis['赛季数']}")
            print(f"\n最新赛季 ({analysis['最新赛季数据']['赛季']}):")
            print(f"  得分: {analysis['最新赛季数据']['得分']:.1f}")
            print(f"  命中率: {analysis['最新赛季数据']['命中率']:.1%}")
            print(f"  篮板: {analysis['最新赛季数据']['篮板']:.1f}")
            print(f"  助攻: {analysis['最新赛季数据']['助攻']:.1f}")
            print(f"\n生涯最高分: {analysis['生涯最高分']['得分']:.1f} ({analysis['生涯最高分']['赛季']}赛季)")
            
            print(f"\n各项趋势:")
            for stat, trend in analysis['各项趋势'].items():
                print(f"  {stat}: {trend['趋势']} (斜率: {trend['斜率']:.3f})")
                print(f"    生涯均值: {trend['生涯均值']:.2f}, 近3赛季均值: {trend['近3赛季均值']:.2f}")


if __name__ == '__main__':
    main()
