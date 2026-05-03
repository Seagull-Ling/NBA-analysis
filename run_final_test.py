import os
import sys
import matplotlib
matplotlib.use('Agg')

print("=" * 70)
print("NBA数据分析系统 - 最终测试")
print("=" * 70)

print("\n[步骤1] 测试数据加载模块...")
from data_loader import merge_all_data, load_score_data, load_detailed_data, find_player_by_name

merged = merge_all_data()
print(f"  成功: 合并后共 {len(merged)} 名球员")

print("\n[步骤2] 测试球员价值评估模型...")
from player_evaluation import PlayerEvaluator

evaluator = PlayerEvaluator()
scores = evaluator.evaluate()

print(f"  成功: 评估完成，共 {len(scores)} 名球员")
print(f"\n  Top 10 排行榜:")
print("  " + "-" * 55)
for i, row in scores.head(10).iterrows():
    print(f"  {i+1:2d}. {row['球员']:18s} - 综合评分: {row['综合评分']:5.1f}")

print("\n[步骤3] 测试球员查找功能...")
test_cases = [
    ('凯文-杜兰特', '完整姓名'),
    ('杜兰特', '简称'),
    ('斯蒂芬-库里', '完整姓名'),
    ('库里', '简称'),
    ('拉塞尔-威斯布鲁克', '完整姓名'),
    ('乔尔-恩比德', '完整姓名'),
]

all_found = True
for player_name, desc in test_cases:
    result = evaluator.get_player_by_name(player_name)
    if result is not None:
        print(f"  OK: [{desc}] '{player_name}' -> 找到 '{result['球员']}'")
    else:
        print(f"  FAIL: [{desc}] 未找到 '{player_name}'")
        all_found = False

print("\n[步骤4] 测试生涯轨迹分析...")
from career_trend import CareerTrendAnalyzer

trend = CareerTrendAnalyzer()
print(f"  可用赛季数据球员: {trend.available_players}")

for player in trend.available_players:
    analysis = trend.analyze_career_stage(player)
    if analysis:
        print(f"  {player}: {analysis['生涯阶段']} ({analysis['赛季数']}个赛季)")

print("\n[步骤5] 测试报告生成器...")
from report_generator import ReportGenerator

generator = ReportGenerator()

key_players = ['凯文-杜兰特', '斯蒂芬-库里', '拉塞尔-威斯布鲁克']
for player in key_players:
    print(f"\n  生成 {player} 的报告...")
    report = generator.generate_player_report(player)
    
    if "未找到球员" in report:
        print(f"    FAIL: {report}")
        all_found = False
    else:
        safe_name = player.replace('-', '_').replace(' ', '_')
        path = generator.save_report(report, f'final_{safe_name}_report.txt')
        print(f"    OK: 报告已保存 -> {path}")

print("\n[步骤6] 生成排行榜报告...")
ranking_report = generator.generate_ranking_report(top_n=20)
ranking_path = generator.save_report(ranking_report, 'final_ranking_report.txt')
print(f"  OK: 排行榜报告已保存 -> {ranking_path}")

print("\n[步骤7] 测试可视化模块...")
from visualization import Visualizer
from config import OUTPUT_DIR

vis = Visualizer()

print("  生成排行榜图表...")
vis.plot_ranking_bar(top_n=15, save_path=os.path.join(OUTPUT_DIR, 'final_ranking_chart.png'))
print("    OK")

print("  生成雷达图...")
vis.plot_radar_chart(['杜兰特', '库里', '乔治', '德罗赞'], 
                     save_path=os.path.join(OUTPUT_DIR, 'final_radar_chart.png'))
print("    OK")

for player in trend.available_players:
    print(f"  生成 {player} 生涯轨迹图...")
    safe_name = player.replace('-', '_').replace(' ', '_')
    vis.plot_career_trend(player, 
                           save_path=os.path.join(OUTPUT_DIR, f'final_{safe_name}_trend.png'))
    print("    OK")

print("\n" + "=" * 70)
if all_found:
    print("所有测试通过！系统运行正常！")
else:
    print("部分测试失败，请检查日志。")
print("=" * 70)

print(f"\n输出文件位置:")
print(f"  - 报告: {os.path.dirname(ranking_path)}")
print(f"  - 图表: {OUTPUT_DIR}")
