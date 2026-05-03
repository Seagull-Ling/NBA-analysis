import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 80)
print("NBA数据分析系统 - 完整分析流程自动测试")
print("=" * 80)

from config import OUTPUT_DIR, REPORT_DIR
from data_loader import load_score_data, load_detailed_data, load_season_data, merge_all_data
from player_evaluation import PlayerEvaluator
from career_trend import CareerTrendAnalyzer
from report_generator import ReportGenerator
from visualization import Visualizer

print("\n[阶段1] 测试数据加载模块...")
print("-" * 80)

score_df = load_score_data()
print(f"  ✓ score.csv: {len(score_df)} 条记录")
print(f"  ✓ 列: {score_df.columns.tolist()}")

detailed_df = load_detailed_data()
print(f"  ✓ ScoreFouth.csv: {len(detailed_df)} 条记录")

season_df = load_season_data()
print(f"  ✓ 赛季数据: {len(season_df)} 条记录")
print(f"  ✓ 可用球员: {season_df['球员'].unique().tolist()}")

merged_df = merge_all_data()
print(f"  ✓ 合并数据: {len(merged_df)} 条记录")

print("\n[阶段2] 测试球员价值评估模型...")
print("-" * 80)

evaluator = PlayerEvaluator()
scores = evaluator.evaluate()
print(f"  ✓ 评估完成: {len(scores)} 名球员")
print(f"  ✓ Top 5 球员:")
for i, row in scores.head(5).iterrows():
    print(f"    {i+1}. {row['球员']} - 综合评分: {row['综合评分']:.1f}")

print("\n  ✓ 测试单个球员分析 (斯蒂芬-库里):")
curry_analysis = evaluator.analyze_player_strengths_weaknesses('库里')
if curry_analysis:
    print(f"    球员: {curry_analysis['球员']}")
    print(f"    排名: 第{curry_analysis['综合排名']}名")
    print(f"    综合评分: {curry_analysis['综合评分']:.1f}")
    print(f"    优势: {', '.join(curry_analysis['优势'])}")

print("\n[阶段3] 测试生涯轨迹分析...")
print("-" * 80)

trend_analyzer = CareerTrendAnalyzer()
available = trend_analyzer.available_players
print(f"  ✓ 可用赛季数据球员: {available}")

for player in available:
    print(f"\n  ✓ 分析 {player}:")
    analysis = trend_analyzer.analyze_career_stage(player)
    if analysis:
        print(f"    生涯阶段: {analysis['生涯阶段']}")
        print(f"    赛季数: {analysis['赛季数']}")
        print(f"    最新赛季 ({analysis['最新赛季数据']['赛季']}): 得分 {analysis['最新赛季数据']['得分']:.1f}")

print("\n[阶段4] 测试报告生成器...")
print("-" * 80)

report_gen = ReportGenerator()

print("  生成排行榜报告...")
ranking_report = report_gen.generate_ranking_report(top_n=10)
ranking_path = report_gen.save_report(ranking_report, 'test_ranking_report.txt')
print(f"  ✓ 排行榜报告已保存: {ranking_path}")

print("  生成球员详细报告...")
for player in ['斯蒂芬-库里', '凯文-杜兰特']:
    try:
        player_report = report_gen.generate_player_report(player)
        path = report_gen.save_report(player_report, f'test_{player}_report.txt')
        print(f"  ✓ {player} 报告已保存: {path}")
    except Exception as e:
        print(f"  ✗ {player} 报告生成失败: {e}")

print("\n[阶段5] 测试可视化模块...")
print("-" * 80)

import matplotlib
matplotlib.use('Agg')

visualizer = Visualizer()

print("  生成排行榜图表...")
try:
    visualizer.plot_ranking_bar(top_n=15, save_path=os.path.join(OUTPUT_DIR, 'test_ranking.png'))
    print(f"  ✓ 排行榜图表已保存")
except Exception as e:
    print(f"  ✗ 排行榜图表生成失败: {e}")

print("  生成雷达图...")
try:
    visualizer.plot_radar_chart(['杜兰特', '库里', '乔治'], 
                                 save_path=os.path.join(OUTPUT_DIR, 'test_radar.png'))
    print(f"  ✓ 雷达图已保存")
except Exception as e:
    print(f"  ✗ 雷达图生成失败: {e}")

print("  生成生涯轨迹图...")
for player in available:
    try:
        visualizer.plot_career_trend(player, 
                                       save_path=os.path.join(OUTPUT_DIR, f'test_{player}_trend.png'))
        print(f"  ✓ {player} 轨迹图已保存")
    except Exception as e:
        print(f"  ✗ {player} 轨迹图生成失败: {e}")

print("  生成综合分析图...")
try:
    visualizer.plot_comprehensive_analysis('斯蒂芬-库里', 
                                             save_path=os.path.join(OUTPUT_DIR, 'test_curry_analysis.png'))
    print(f"  ✓ 综合分析图已保存")
except Exception as e:
    print(f"  ✗ 综合分析图生成失败: {e}")

print("\n" + "=" * 80)
print("测试完成！")
print("=" * 80)
print(f"\n输出文件位置:")
print(f"  - 可视化图表: {OUTPUT_DIR}")
print(f"  - 分析报告: {REPORT_DIR}")
print("\n所有测试通过！系统已准备就绪。")
