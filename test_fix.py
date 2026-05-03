import os
import sys

log_file = open('test_fix_results.txt', 'w', encoding='utf-8')

def log(msg):
    print(msg)
    log_file.write(str(msg) + '\n')
    log_file.flush()

log("=" * 60)
log("测试球员查找和报告生成修复")
log("=" * 60)

log("\n[1] 测试数据加载和合并...")
try:
    from data_loader import merge_all_data, load_score_data, load_detailed_data, find_player_by_name
    
    merged = merge_all_data()
    log(f"  OK: 合并后共 {len(merged)} 名球员")
    log(f"  所有球员: {merged['球员'].tolist()}")
except Exception as e:
    log(f"  FAIL: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n[2] 测试球员查找功能...")
test_players = [
    '凯文-杜兰特',
    '杜兰特',
    '斯蒂芬-库里',
    '库里',
    '拉塞尔-威斯布鲁克',
    '威少',
    '乔尔-恩比德',
    '恩比德',
    '扬尼斯-阿德托昆博',
    '字母哥',
]

try:
    for player_name in test_players:
        result = find_player_by_name(merged, player_name)
        if result is not None:
            log(f"  OK: '{player_name}' -> 找到 '{result['球员']}' (得分: {result['得分']})")
        else:
            log(f"  FAIL: 未找到 '{player_name}'")
except Exception as e:
    log(f"  ERROR: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n[3] 测试球员价值评估模型...")
try:
    from player_evaluation import PlayerEvaluator
    
    evaluator = PlayerEvaluator()
    scores = evaluator.evaluate()
    
    log(f"  OK: 评估完成，共 {len(scores)} 名球员")
    log(f"\n  Top 10 排行榜:")
    log("  " + "-" * 50)
    for i, row in scores.head(10).iterrows():
        log(f"  {i+1:2d}. {row['球员']:20s} - 综合评分: {row['综合评分']:5.1f}")
    
    log("\n  测试单个球员查找:")
    test_cases = ['杜兰特', '库里', '威少', '恩比德']
    for name in test_cases:
        player = evaluator.get_player_by_name(name)
        if player is not None:
            log(f"    OK: '{name}' -> {player['球员']}")
        else:
            log(f"    FAIL: 未找到 '{name}'")
except Exception as e:
    log(f"  FAIL: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n[4] 测试报告生成器...")
try:
    from report_generator import ReportGenerator
    
    generator = ReportGenerator()
    
    log("  测试生成球员报告:")
    test_players_for_report = ['凯文-杜兰特', '斯蒂芬-库里', '拉塞尔-威斯布鲁克', '乔尔-恩比德']
    
    for player_name in test_players_for_report:
        log(f"\n    --- 测试 '{player_name}' ---")
        report = generator.generate_player_report(player_name)
        
        if "未找到球员" in report:
            log(f"    FAIL: {report}")
        else:
            log(f"    OK: 报告生成成功")
            
            safe_name = player_name.replace('-', '_').replace(' ', '_')
            path = generator.save_report(report, f'test_{safe_name}_report.txt')
            log(f"    保存到: {path}")
except Exception as e:
    log(f"  FAIL: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n[5] 测试完整流程...")
try:
    from player_evaluation import PlayerEvaluator
    from report_generator import ReportGenerator
    
    log("  重新初始化所有模块...")
    evaluator2 = PlayerEvaluator()
    generator2 = ReportGenerator()
    
    log("  生成排行榜报告...")
    ranking_report = generator2.generate_ranking_report(top_n=20)
    ranking_path = generator2.save_report(ranking_report, 'test_ranking_report.txt')
    log(f"  OK: 排行榜报告已保存: {ranking_path}")
    
    key_players = ['凯文-杜兰特', '斯蒂芬-库里', '拉塞尔-威斯布鲁克']
    for player in key_players:
        log(f"\n  生成 {player} 的完整分析包...")
        result = generator2.generate_full_analysis_package(player)
        
        if "未找到球员" in result['player_report']:
            log(f"    FAIL: {result['player_report']}")
        else:
            log(f"    OK: 完整分析包已保存: {result['saved_path']}")
except Exception as e:
    log(f"  FAIL: {e}")
    import traceback
    traceback.print_exc(file=log_file)

log("\n" + "=" * 60)
log("测试完成！")
log("=" * 60)
log(f"\n详细结果请查看: test_fix_results.txt")

log_file.close()
print("\n测试完成！请查看 test_fix_results.txt 获取详细结果。")
