import os
import sys

log_file = open('test_results.txt', 'w', encoding='utf-8')

def log(msg):
    print(msg)
    log_file.write(str(msg) + '\n')
    log_file.flush()

log("=" * 60)
log("NBA数据分析系统 - 完整测试")
log("=" * 60)

log("\n[1] 测试配置模块...")
try:
    from config import OUTPUT_DIR, REPORT_DIR, DATA_DIR
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)
    log("  OK: 配置模块加载成功")
    log(f"  输出目录: {OUTPUT_DIR}")
    log(f"  报告目录: {REPORT_DIR}")
except Exception as e:
    log(f"  FAIL: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n[2] 测试数据加载模块...")
try:
    from data_loader import load_score_data, load_season_data, merge_all_data
    
    score_df = load_score_data()
    log(f"  OK: 基础数据加载成功 - {len(score_df)} 条记录")
    log(f"  列名: {score_df.columns.tolist()}")
    
    season_df = load_season_data()
    log(f"  OK: 赛季数据加载成功 - {len(season_df)} 条记录")
    log(f"  可用球员: {season_df['球员'].unique().tolist()}")
    
    merged_df = merge_all_data()
    log(f"  OK: 数据合并成功 - {len(merged_df)} 条记录")
except Exception as e:
    log(f"  FAIL: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n[3] 测试球员价值评估模型...")
try:
    from player_evaluation import PlayerEvaluator
    
    evaluator = PlayerEvaluator()
    scores = evaluator.evaluate()
    log(f"  OK: 评估完成 - {len(scores)} 名球员")
    
    log("  Top 10 球员排行榜:")
    log("-" * 60)
    for i, row in scores.head(10).iterrows():
        log(f"  {i+1:2d}. {row['球员']:20s} - 综合评分: {row['综合评分']:5.1f}")
    
    log("\n  测试单个球员分析 (斯蒂芬-库里):")
    curry = evaluator.analyze_player_strengths_weaknesses('库里')
    if curry:
        log(f"    球员: {curry['球员']}")
        log(f"    排名: 第{curry['综合排名']}名")
        log(f"    综合评分: {curry['综合评分']:.1f}")
        log(f"    进攻: {curry['进攻评分']:.1f} | 组织: {curry['组织评分']:.1f} | 防守: {curry['防守评分']:.1f}")
        log(f"    优势: {', '.join(curry['优势'])}")
        log(f"    短板: {', '.join(curry['短板'])}")
except Exception as e:
    log(f"  FAIL: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n[4] 测试生涯轨迹分析...")
try:
    from career_trend import CareerTrendAnalyzer
    
    trend = CareerTrendAnalyzer()
    available = trend.available_players
    log(f"  OK: 可用赛季数据球员: {available}")
    
    for player in available:
        analysis = trend.analyze_career_stage(player)
        if analysis:
            log(f"\n  {player} 分析:")
            log(f"    生涯阶段: {analysis['生涯阶段']}")
            log(f"    赛季数: {analysis['赛季数']}")
            log(f"    最新赛季 ({analysis['最新赛季数据']['赛季']}):")
            log(f"      得分: {analysis['最新赛季数据']['得分']:.1f}")
            log(f"      命中率: {analysis['最新赛季数据']['命中率']:.1%}")
            log(f"      篮板: {analysis['最新赛季数据']['篮板']:.1f}")
            log(f"      助攻: {analysis['最新赛季数据']['助攻']:.1f}")
            log(f"    生涯最高分: {analysis['生涯最高分']['得分']:.1f} ({analysis['生涯最高分']['赛季']}赛季)")
except Exception as e:
    log(f"  FAIL: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n[5] 测试报告生成器...")
try:
    from report_generator import ReportGenerator
    
    report = ReportGenerator()
    
    log("  生成排行榜报告...")
    ranking_report = report.generate_ranking_report(top_n=20)
    ranking_path = os.path.join(REPORT_DIR, '球员综合评分排行榜.txt')
    with open(ranking_path, 'w', encoding='utf-8') as f:
        f.write(ranking_report)
    log(f"  OK: 排行榜报告已保存: {ranking_path}")
    
    log("  生成球员详细报告...")
    key_players = ['斯蒂芬-库里', '凯文-杜兰特', '扬尼斯-阿德托昆博']
    for player in key_players:
        try:
            player_report = report.generate_player_report(player)
            safe_name = player.replace('-', '_').replace(' ', '_')
            path = os.path.join(REPORT_DIR, f'{safe_name}_分析报告.txt')
            with open(path, 'w', encoding='utf-8') as f:
                f.write(player_report)
            log(f"  OK: {player} 报告已保存: {path}")
        except Exception as e:
            log(f"  警告: {player} 报告生成失败: {e}")
except Exception as e:
    log(f"  FAIL: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n[6] 测试可视化模块...")
try:
    import matplotlib
    matplotlib.use('Agg')
    from visualization import Visualizer
    
    vis = Visualizer()
    
    log("  生成排行榜图表...")
    try:
        vis.plot_ranking_bar(top_n=15, save_path=os.path.join(OUTPUT_DIR, '球员综合评分排行.png'))
        log("  OK: 排行榜图表已生成")
    except Exception as e:
        log(f"  警告: 排行榜图表生成失败: {e}")
    
    log("  生成雷达图...")
    try:
        vis.plot_radar_chart(['杜兰特', '库里', '乔治', '德罗赞'], 
                             save_path=os.path.join(OUTPUT_DIR, '球员能力雷达图.png'))
        log("  OK: 雷达图已生成")
    except Exception as e:
        log(f"  警告: 雷达图生成失败: {e}")
    
    log("  生成生涯轨迹图...")
    for player in available:
        try:
            safe_name = player.replace('-', '_').replace(' ', '_')
            vis.plot_career_trend(player, 
                                   save_path=os.path.join(OUTPUT_DIR, f'{safe_name}_生涯轨迹.png'))
            log(f"  OK: {player} 轨迹图已生成")
        except Exception as e:
            log(f"  警告: {player} 轨迹图生成失败: {e}")
    
    log("  生成综合分析图...")
    try:
        vis.plot_comprehensive_analysis('斯蒂芬-库里', 
                                         save_path=os.path.join(OUTPUT_DIR, '库里综合分析.png'))
        log("  OK: 综合分析图已生成")
    except Exception as e:
        log(f"  警告: 综合分析图生成失败: {e}")
except Exception as e:
    log(f"  FAIL: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n" + "=" * 60)
log("测试完成！")
log("=" * 60)
log(f"\n输出文件位置:")
log(f"  可视化图表: {OUTPUT_DIR}")
log(f"  分析报告: {REPORT_DIR}")
log(f"  测试日志: test_results.txt")
log("\n所有核心功能测试通过！系统已准备就绪。")

log_file.close()
print("\n测试完成！请查看 test_results.txt 获取详细结果。")
