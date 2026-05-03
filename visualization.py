import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os
from config import OUTPUT_DIR
from player_evaluation import PlayerEvaluator
from career_trend import CareerTrendAnalyzer
from data_loader import load_detailed_data, load_score_data


class Visualizer:
    def __init__(self):
        plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
        plt.rcParams['axes.unicode_minus'] = False
        self.evaluator = PlayerEvaluator()
        self.trend_analyzer = CareerTrendAnalyzer()
        self.evaluator.evaluate()
    
    def plot_radar_chart(self, players, save_path=None):
        nba = load_detailed_data()
        if nba.empty:
            print("没有可用的详细数据")
            return None
        
        player_data_list = []
        player_names = []
        
        for player_name in players:
            player = nba[nba['球员'].str.contains(player_name, case=False, na=False)]
            if len(player) > 0:
                player_data_list.append(player.iloc[0])
                player_names.append(player.iloc[0]['球员'])
        
        if not player_data_list:
            print("未找到指定球员的数据")
            return None
        
        data_cols = ['得分', '命中率', '三分命中率', '罚球命中率', '篮板', '助攻', '抢断', '盖帽']
        
        all_values = []
        for player_data in player_data_list:
            values = []
            for col in data_cols:
                if col in player_data.index and not pd.isna(player_data[col]):
                    values.append(float(player_data[col]))
                else:
                    values.append(0)
            all_values.append(values)
        
        all_values = np.array(all_values)
        
        col_max = all_values.max(axis=0)
        col_min = all_values.min(axis=0)
        col_range = col_max - col_min
        col_range[col_range == 0] = 1
        
        normalized_values = (all_values - col_min) / col_range
        
        labels = np.array(data_cols)
        N = len(labels)
        
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False)
        angles = np.concatenate((angles, [angles[0]]))
        labels = np.concatenate((labels, [labels[0]]))
        
        colors = ['r', 'b', 'g', 'y', 'c', 'm']
        markers = ['o-', 's-', '^-', 'D-', 'v-', 'p-']
        
        fig = plt.figure(figsize=(10, 10))
        ax = fig.add_subplot(111, polar=True)
        
        for i, values in enumerate(normalized_values):
            values_closed = np.concatenate((values, [values[0]]))
            ax.plot(angles, values_closed, colors[i % len(colors)] + markers[i % len(markers)], 
                    label=player_names[i], linewidth=2, markersize=6)
            ax.fill(angles, values_closed, colors[i % len(colors)], alpha=0.25)
        
        ax.set_thetagrids(angles * 180 / np.pi, labels, fontsize=12)
        ax.set_ylim(0, 1.1)
        ax.set_title('球员能力雷达图对比', fontsize=16, pad=20)
        ax.legend(bbox_to_anchor=(1.3, 1.1), fontsize=10)
        ax.grid(True)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"雷达图已保存至: {save_path}")
        
        return fig
    
    def plot_ranking_bar(self, top_n=15, save_path=None):
        rankings = self.evaluator.get_player_rankings(top_n=top_n)
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 12))
        fig.suptitle(f'NBA球员综合评分排行榜 (Top {top_n})', fontsize=16, y=1.02)
        
        players = rankings['球员'].tolist()
        x_pos = np.arange(len(players))
        
        ax1 = axes[0, 0]
        colors = plt.cm.Reds(np.linspace(0.4, 0.9, len(players)))
        bars = ax1.barh(x_pos, rankings['综合评分'], color=colors)
        ax1.set_yticks(x_pos)
        ax1.set_yticklabels(players)
        ax1.set_xlabel('综合评分')
        ax1.set_title('综合评分排行')
        ax1.invert_yaxis()
        
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax1.text(width + 0.5, bar.get_y() + bar.get_height()/2, 
                     f'{width:.1f}', va='center')
        
        ax2 = axes[0, 1]
        x = np.arange(len(players))
        width = 0.25
        
        ax2.bar(x - width, rankings['进攻评分'], width, label='进攻', color='#E74C3C', alpha=0.8)
        ax2.bar(x, rankings['组织评分'], width, label='组织', color='#3498DB', alpha=0.8)
        ax2.bar(x + width, rankings['防守评分'], width, label='防守', color='#2ECC71', alpha=0.8)
        
        ax2.set_xlabel('球员')
        ax2.set_ylabel('评分')
        ax2.set_title('各项能力评分对比')
        ax2.set_xticks(x)
        ax2.set_xticklabels(players, rotation=45, ha='right')
        ax2.legend()
        
        ax3 = axes[1, 0]
        scatter = ax3.scatter(rankings['得分'], rankings['篮板'], 
                              c=rankings['综合评分'], cmap='viridis', s=150, alpha=0.8)
        ax3.set_xlabel('场均得分')
        ax3.set_ylabel('场均篮板')
        ax3.set_title('得分-篮板分布 (颜色表示综合评分)')
        
        for i, player in enumerate(players):
            ax3.annotate(player.split('-')[0] if '-' in player else player[:3], 
                        (rankings['得分'].iloc[i], rankings['篮板'].iloc[i]),
                        fontsize=8, alpha=0.7)
        
        plt.colorbar(scatter, ax=ax3, label='综合评分')
        
        ax4 = axes[1, 1]
        ax4.axis('off')
        table_data = rankings[['综合排名', '球员', '综合评分', '进攻评分', '组织评分', '防守评分']].copy()
        table_data['综合评分'] = table_data['综合评分'].round(1)
        table_data['进攻评分'] = table_data['进攻评分'].round(1)
        table_data['组织评分'] = table_data['组织评分'].round(1)
        table_data['防守评分'] = table_data['防守评分'].round(1)
        
        table = ax4.table(cellText=table_data.head(10).values,
                          colLabels=table_data.columns,
                          cellLoc='center',
                          loc='center',
                          bbox=[0, 0.2, 1, 0.6])
        table.auto_set_font_size(False)
        table.set_fontsize(9)
        ax4.set_title('Top 10 球员数据详情', y=0.85)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"排行榜图表已保存至: {save_path}")
        
        return fig
    
    def plot_career_trend(self, player_name, save_path=None):
        player_data = self.trend_analyzer.get_player_trend(player_name)
        if player_data is None or player_data.empty:
            print(f"未找到球员 {player_name} 的赛季数据")
            return None
        
        analysis = self.trend_analyzer.analyze_career_stage(player_name)
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(f'{player_name} 生涯发展轨迹分析\n当前阶段: {analysis["生涯阶段"]}', 
                     fontsize=16, y=1.02)
        
        seasons = player_data['赛季'].tolist()
        x_pos = np.arange(len(seasons))
        
        ax1 = axes[0, 0]
        ax1.plot(x_pos, player_data['得分'], 'o-', color='#E74C3C', linewidth=2, markersize=8)
        ax1.fill_between(x_pos, player_data['得分'], alpha=0.3, color='#E74C3C')
        ax1.set_xlabel('赛季')
        ax1.set_ylabel('场均得分')
        ax1.set_title('得分趋势')
        ax1.set_xticks(x_pos)
        ax1.set_xticklabels(seasons, rotation=45, ha='right')
        ax1.grid(True, alpha=0.3)
        
        high_idx = player_data['得分'].idxmax()
        ax1.annotate(f'生涯最高\n{player_data.loc[high_idx, "得分"]:.1f}分',
                    xy=(x_pos[player_data.index.get_loc(high_idx)], player_data.loc[high_idx, '得分']),
                    xytext=(10, 10), textcoords='offset points',
                    arrowprops=dict(arrowstyle='->', color='black'),
                    fontsize=10)
        
        ax2 = axes[0, 1]
        ax2.plot(x_pos, player_data['命中率'], 'o-', color='#3498DB', linewidth=2, markersize=8, label='命中率')
        ax2.plot(x_pos, player_data['三分命中率'], 's-', color='#2ECC71', linewidth=2, markersize=6, label='三分命中率')
        ax2.plot(x_pos, player_data['罚球命中率'], '^-', color='#F39C12', linewidth=2, markersize=6, label='罚球命中率')
        ax2.set_xlabel('赛季')
        ax2.set_ylabel('命中率')
        ax2.set_title('投篮效率趋势')
        ax2.set_xticks(x_pos)
        ax2.set_xticklabels(seasons, rotation=45, ha='right')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        ax3 = axes[1, 0]
        width = 0.35
        ax3.bar(x_pos - width/2, player_data['篮板'], width, label='篮板', color='#9B59B6', alpha=0.8)
        ax3.bar(x_pos + width/2, player_data['助攻'], width, label='助攻', color='#1ABC9C', alpha=0.8)
        ax3.set_xlabel('赛季')
        ax3.set_ylabel('场均数据')
        ax3.set_title('篮板与助攻趋势')
        ax3.set_xticks(x_pos)
        ax3.set_xticklabels(seasons, rotation=45, ha='right')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        ax4 = axes[1, 1]
        ax4.plot(x_pos, player_data['抢断'], 'o-', color='#E67E22', linewidth=2, markersize=6, label='抢断')
        ax4.plot(x_pos, player_data['盖帽'], 's-', color='#C0392B', linewidth=2, markersize=6, label='盖帽')
        ax4.set_xlabel('赛季')
        ax4.set_ylabel('场均数据')
        ax4.set_title('防守数据趋势')
        ax4.set_xticks(x_pos)
        ax4.set_xticklabels(seasons, rotation=45, ha='right')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"生涯轨迹图已保存至: {save_path}")
        
        return fig
    
    def plot_comprehensive_analysis(self, player_name, save_path=None):
        player = self.evaluator.get_player_by_name(player_name)
        if player is None:
            print(f"未找到球员: {player_name}")
            return None
        
        fig = plt.figure(figsize=(16, 12))
        fig.suptitle(f'{player["球员"]} 综合分析报告\n综合排名: 第{player["综合排名"]}名 | 综合评分: {player["综合评分"]:.1f}分',
                     fontsize=18, y=0.98)
        
        gs = fig.add_gridspec(3, 3)
        
        ax1 = fig.add_subplot(gs[0, 0])
        categories = ['进攻', '组织', '防守']
        scores = [player['进攻评分'], player['组织评分'], player['防守评分']]
        colors = ['#E74C3C', '#3498DB', '#2ECC71']
        wedges, texts, autotexts = ax1.pie(scores, labels=categories, autopct='%1.1f%%',
                                             colors=colors, startangle=90, textprops=dict(color="w"))
        ax1.set_title('能力构成', fontsize=12)
        plt.setp(autotexts, size=10, weight="bold")
        
        ax2 = fig.add_subplot(gs[0, 1:])
        all_players = self.evaluator.scores
        stats = ['得分', '篮板', '助攻', '抢断', '盖帽']
        player_vals = [player[s] for s in stats]
        median_vals = [all_players[s].median() for s in stats]
        
        x = np.arange(len(stats))
        width = 0.35
        ax2.bar(x - width/2, player_vals, width, label='该球员', color='#E74C3C', alpha=0.8)
        ax2.bar(x + width/2, median_vals, width, label='联盟中位数', color='#95A5A6', alpha=0.8)
        ax2.set_xlabel('数据项')
        ax2.set_ylabel('数值')
        ax2.set_title('与联盟中位数对比')
        ax2.set_xticks(x)
        ax2.set_xticklabels(stats)
        ax2.legend()
        ax2.grid(True, alpha=0.3, axis='y')
        
        ax3 = fig.add_subplot(gs[1, :])
        categories_radar = ['得分', '命中率', '三分命中率', '罚球命中率', '篮板', '助攻', '抢断', '盖帽']
        player_values = [player[cat] for cat in categories_radar]
        
        max_vals = all_players[categories_radar].max().values
        min_vals = all_players[categories_radar].min().values
        norm_values = (np.array(player_values) - min_vals) / (max_vals - min_vals + 1e-10)
        
        N = len(categories_radar)
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False)
        angles = np.concatenate((angles, [angles[0]]))
        norm_values = np.concatenate((norm_values, [norm_values[0]]))
        categories_closed = categories_radar + [categories_radar[0]]
        
        ax_polar = fig.add_subplot(gs[1:, :], polar=True)
        ax_polar.plot(angles, norm_values, 'r-', linewidth=2)
        ax_polar.fill(angles, norm_values, 'r', alpha=0.3)
        ax_polar.set_thetagrids(angles * 180 / np.pi, categories_closed, fontsize=10)
        ax_polar.set_ylim(0, 1.1)
        ax_polar.set_title(f'{player["球员"]} 能力雷达图 (标准化后)', fontsize=12, pad=20)
        ax_polar.grid(True)
        
        plt.tight_layout(rect=[0, 0, 1, 0.95])
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"综合分析图已保存至: {save_path}")
        
        return fig


def main():
    print("=" * 80)
    print("NBA可视化模块测试")
    print("=" * 80)
    
    visualizer = Visualizer()
    
    print("\n[1] 绘制排行榜图表...")
    visualizer.plot_ranking_bar(top_n=10, save_path=os.path.join(OUTPUT_DIR, '排行榜.png'))
    
    print("\n[2] 绘制雷达图对比...")
    visualizer.plot_radar_chart(['杜兰特', '库里', '乔治'], 
                                 save_path=os.path.join(OUTPUT_DIR, '雷达图对比.png'))
    
    print("\n[3] 绘制生涯轨迹图...")
    visualizer.plot_career_trend('凯文-杜兰特', 
                                   save_path=os.path.join(OUTPUT_DIR, '杜兰特生涯轨迹.png'))
    
    print("\n[4] 绘制综合分析图...")
    visualizer.plot_comprehensive_analysis('斯蒂芬-库里', 
                                             save_path=os.path.join(OUTPUT_DIR, '库里综合分析.png'))
    
    print("\n可视化完成！所有图表已保存到 output 目录。")
    plt.show()


if __name__ == '__main__':
    main()
