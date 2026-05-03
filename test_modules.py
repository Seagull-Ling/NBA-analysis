# -*- coding: utf-8 -*-
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

print("=" * 60)
print("测试各模块导入...")
print("=" * 60)

try:
    from config import OUTPUT_DIR, REPORT_DIR
    print("[OK] config.py 导入成功")
    print(f"  输出目录: {OUTPUT_DIR}")
    print(f"  报告目录: {REPORT_DIR}")
except Exception as e:
    print(f"[FAIL] config.py 导入失败: {e}")

try:
    from data_loader import load_score_data, load_season_data
    print("\n[OK] data_loader.py 导入成功")
    
    score_df = load_score_data()
    print(f"  基础数据: {len(score_df)} 条记录")
    print(f"  列名: {score_df.columns.tolist()}")
    
    season_df = load_season_data()
    print(f"  赛季数据: {len(season_df)} 条记录")
    print(f"  可用球员: {season_df['球员'].unique().tolist()}")
except Exception as e:
    print(f"\n[FAIL] data_loader.py 测试失败: {e}")
    import traceback
    traceback.print_exc()

try:
    from player_evaluation import PlayerEvaluator
    print("\n[OK] player_evaluation.py 导入成功")
    
    evaluator = PlayerEvaluator()
    scores = evaluator.evaluate()
    print(f"  评估完成: {len(scores)} 名球员")
    print(f"  Top 5:")
    for i, row in scores.head(5).iterrows():
        print(f"    {i+1}. {row['球员']} - {row['综合评分']:.1f}分")
except Exception as e:
    print(f"\n[FAIL] player_evaluation.py 测试失败: {e}")
    import traceback
    traceback.print_exc()

try:
    from career_trend import CareerTrendAnalyzer
    print("\n[OK] career_trend.py 导入成功")
    
    trend = CareerTrendAnalyzer()
    print(f"  可用球员: {trend.available_players}")
    
    for player in trend.available_players:
        analysis = trend.analyze_career_stage(player)
        if analysis:
            print(f"  {player}: {analysis['生涯阶段']} ({analysis['赛季数']}个赛季)")
except Exception as e:
    print(f"\n[FAIL] career_trend.py 测试失败: {e}")
    import traceback
    traceback.print_exc()

try:
    from report_generator import ReportGenerator
    print("\n[OK] report_generator.py 导入成功")
    
    report = ReportGenerator()
    ranking = report.generate_ranking_report(top_n=5)
    print("  排行榜报告生成成功:")
    print(ranking)
except Exception as e:
    print(f"\n[FAIL] report_generator.py 测试失败: {e}")
    import traceback
    traceback.print_exc()

try:
    import matplotlib
    matplotlib.use('Agg')
    from visualization import Visualizer
    print("\n[OK] visualization.py 导入成功")
except Exception as e:
    print(f"\n[FAIL] visualization.py 导入失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("模块测试完成！")
print("=" * 60)
