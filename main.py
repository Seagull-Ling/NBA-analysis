import os
import sys
import matplotlib.pyplot as plt

from config import OUTPUT_DIR, REPORT_DIR
from data_loader import load_score_data, load_detailed_data
from player_evaluation import PlayerEvaluator
from career_trend import CareerTrendAnalyzer
from report_generator import ReportGenerator
from visualization import Visualizer


def print_header(title):
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_separator():
    print("-" * 80)


class NBAAnalysisSystem:
    def __init__(self):
        self.evaluator = None
        self.trend_analyzer = None
        self.report_generator = None
        self.visualizer = None
    
    def initialize(self):
        print_header("NBA数据分析系统初始化")
        
        print("\n正在加载数据...")
        score_data = load_score_data()
        detailed_data = load_detailed_data()
        
        print(f"  - 基础球员数据: {len(score_data)} 条记录")
        print(f"  - 详细数据: {len(detailed_data)} 条记录")
        
        print("\n正在初始化分析模块...")
        self.evaluator = PlayerEvaluator()
        self.evaluator.evaluate()
        print("  - 球员价值评估模型: 已就绪")
        
        self.trend_analyzer = CareerTrendAnalyzer()
        print(f"  - 生涯轨迹分析: 已就绪 (可用球员: {self.trend_analyzer.available_players})")
        
        self.report_generator = ReportGenerator()
        print("  - 报告生成器: 已就绪")
        
        self.visualizer = Visualizer()
        print("  - 可视化模块: 已就绪")
        
        print("\n初始化完成！系统已准备就绪。")
    
    def run_player_evaluation(self, player_name=None):
        print_header("球员价值评估")
        
        if player_name:
            print(f"\n分析球员: {player_name}")
            print_separator()
            
            analysis = self.evaluator.analyze_player_strengths_weaknesses(player_name)
            if analysis:
                print(f"综合排名: 第 {analysis['综合排名']} 名")
                print(f"综合评分: {analysis['综合评分']:.2f} 分")
                print(f"进攻评分: {analysis['进攻评分']:.2f}")
                print(f"组织评分: {analysis['组织评分']:.2f}")
                print(f"防守评分: {analysis['防守评分']:.2f}")
                
                print(f"\n优势: {', '.join(analysis['优势'])}")
                print(f"短板: {', '.join(analysis['短板'])}")
            else:
                print(f"未找到球员: {player_name}")
        else:
            print("\nTop 10 球员排行榜:")
            print_separator()
            rankings = self.evaluator.get_player_rankings(top_n=10)
            print(rankings[['综合排名', '球员', '球队', '综合评分', '进攻评分', '组织评分', '防守评分']].to_string(index=False))
        
        return self.evaluator.scores
    
    def run_career_trend_analysis(self, player_name=None):
        print_header("球员生涯轨迹分析")
        
        available = self.trend_analyzer.available_players
        print(f"\n可用赛季数据的球员: {available}")
        
        if player_name:
            matched = None
            for p in available:
                if player_name in p or p in player_name:
                    matched = p
                    break
            
            if matched:
                print(f"\n分析球员: {matched}")
                print_separator()
                
                analysis = self.trend_analyzer.analyze_career_stage(matched)
                if analysis:
                    print(f"生涯阶段: {analysis['生涯阶段']}")
                    print(f"赛季数: {analysis['赛季数']}")
                    
                    latest = analysis['最新赛季数据']
                    print(f"\n最新赛季 ({latest['赛季']}):")
                    print(f"  得分: {latest['得分']:.1f} | 命中率: {latest['命中率']:.1%}")
                    print(f"  篮板: {latest['篮板']:.1f} | 助攻: {latest['助攻']:.1f}")
                    
                    high = analysis['生涯最高分']
                    print(f"\n生涯最高分: {high['得分']:.1f} 分 ({high['赛季']}赛季)")
                    
                    print(f"\n各项趋势:")
                    for stat, trend in analysis['各项趋势'].items():
                        print(f"  {stat}: {trend['趋势']} (斜率: {trend['斜率']:.3f})")
            else:
                print(f"\n未找到球员 '{player_name}' 的赛季数据。")
                print(f"请从以下球员中选择: {available}")
        
        return available
    
    def run_visualization(self, show=True):
        print_header("生成可视化图表")
        
        print("\n正在生成图表...")
        
        print("  - 排行榜图表...")
        self.visualizer.plot_ranking_bar(
            top_n=15, 
            save_path=os.path.join(OUTPUT_DIR, '球员综合评分排行.png')
        )
        
        print("  - 雷达图对比 (杜兰特、库里、乔治、德罗赞)...")
        self.visualizer.plot_radar_chart(
            ['杜兰特', '库里', '乔治', '德罗赞'],
            save_path=os.path.join(OUTPUT_DIR, '球员能力雷达图.png')
        )
        
        available = self.trend_analyzer.available_players
        for player in available:
            print(f"  - {player} 生涯轨迹图...")
            self.visualizer.plot_career_trend(
                player,
                save_path=os.path.join(OUTPUT_DIR, f'{player}_生涯轨迹.png')
            )
        
        print("  - 库里综合分析图...")
        self.visualizer.plot_comprehensive_analysis(
            '斯蒂芬-库里',
            save_path=os.path.join(OUTPUT_DIR, '库里综合分析.png')
        )
        
        print(f"\n所有图表已保存至: {OUTPUT_DIR}")
        
        if show:
            print("\n正在显示图表...")
            plt.show()
        
        return OUTPUT_DIR
    
    def generate_reports(self):
        print_header("生成分析报告")
        
        print("\n正在生成报告...")
        
        print("  - Top 20 排行榜报告...")
        ranking_report = self.report_generator.generate_ranking_report(top_n=20)
        ranking_path = self.report_generator.save_report(
            ranking_report, 
            '球员综合评分排行榜.txt'
        )
        print(f"    已保存: {ranking_path}")
        
        key_players = ['斯蒂芬-库里', '凯文-杜兰特', '扬尼斯-阿德托昆博', '尼古拉-约基奇']
        for player in key_players:
            print(f"  - {player} 详细分析报告...")
            result = self.report_generator.generate_full_analysis_package(player)
            print(f"    已保存: {result['saved_path']}")
        
        print(f"\n所有报告已保存至: {REPORT_DIR}")
        return REPORT_DIR
    
    def run_full_analysis(self):
        print_header("运行完整分析流程")
        
        self.run_player_evaluation()
        
        available = self.trend_analyzer.available_players
        for player in available:
            self.run_career_trend_analysis(player)
        
        self.run_visualization(show=False)
        
        self.generate_reports()
        
        print_header("分析完成")
        print(f"\n输出文件位置:")
        print(f"  - 可视化图表: {OUTPUT_DIR}")
        print(f"  - 分析报告: {REPORT_DIR}")
        print("\n您可以查看这些目录获取所有分析结果。")
    
    def interactive_menu(self):
        print_header("NBA数据分析系统 - 交互菜单")
        
        while True:
            print("\n" + "=" * 80)
            print("请选择操作:")
            print("  1. 查看球员排行榜")
            print("  2. 分析特定球员")
            print("  3. 查看生涯轨迹分析")
            print("  4. 生成可视化图表")
            print("  5. 生成分析报告")
            print("  6. 运行完整分析流程")
            print("  0. 退出系统")
            print("=" * 80)
            
            choice = input("\n请输入选项编号: ").strip()
            
            if choice == '1':
                n = input("请输入要显示的排名数量 (默认10): ").strip()
                try:
                    n = int(n) if n else 10
                except:
                    n = 10
                rankings = self.evaluator.get_player_rankings(top_n=n)
                print(f"\nTop {n} 球员排行榜:")
                print_separator()
                print(rankings[['综合排名', '球员', '球队', '综合评分']].to_string(index=False))
            
            elif choice == '2':
                player_name = input("请输入球员姓名: ").strip()
                if player_name:
                    self.run_player_evaluation(player_name)
            
            elif choice == '3':
                player_name = input("请输入球员姓名 (留空查看可用球员): ").strip()
                if player_name:
                    self.run_career_trend_analysis(player_name)
                else:
                    self.run_career_trend_analysis()
            
            elif choice == '4':
                self.run_visualization(show=True)
            
            elif choice == '5':
                self.generate_reports()
            
            elif choice == '6':
                self.run_full_analysis()
            
            elif choice == '0':
                print("\n感谢使用NBA数据分析系统！再见！")
                break
            
            else:
                print("\n无效选项，请重新输入。")


def main():
    print("""
╔══════════════════════════════════════════════════════════════╗
║                    NBA 球员数据分析系统                        ║
║                   NBA Player Analysis System                   ║
╠══════════════════════════════════════════════════════════════╣
║  功能模块:                                                      ║
║    1. 球员价值评估模型 - 综合评分、排行榜                      ║
║    2. 生涯轨迹分析 - 赛季趋势、发展阶段判断                    ║
║    3. 可视化展示 - 雷达图、趋势图、综合分析图                  ║
║    4. 自动报告生成 - 球员分析报告、排行榜报告                  ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    system = NBAAnalysisSystem()
    system.initialize()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == '--full':
            system.run_full_analysis()
        elif sys.argv[1] == '--interactive' or sys.argv[1] == '-i':
            system.interactive_menu()
        elif sys.argv[1] == '--player' and len(sys.argv) > 2:
            system.run_player_evaluation(sys.argv[2])
        else:
            print(f"\n未知参数: {sys.argv[1]}")
            print("使用方式:")
            print("  python main.py              # 默认运行完整分析")
            print("  python main.py --full       # 运行完整分析流程")
            print("  python main.py -i           # 交互模式")
            print("  python main.py --player '库里'  # 分析特定球员")
    else:
        print("\n" + "=" * 80)
        print("运行模式选择:")
        print("  1. 完整分析流程 (推荐)")
        print("  2. 交互模式")
        print("  3. 仅查看排行榜")
        print("=" * 80)
        
        choice = input("\n请选择 (默认1): ").strip()
        
        if choice == '2':
            system.interactive_menu()
        elif choice == '3':
            system.run_player_evaluation()
        else:
            system.run_full_analysis()
            print("\n" + "=" * 80)
            print("系统执行完成！")
            print("=" * 80)
            print(f"\n您可以查看以下目录获取分析结果:")
            print(f"  可视化图表: {OUTPUT_DIR}")
            print(f"  分析报告: {REPORT_DIR}")
            print("\n如果需要交互操作，请运行: python main.py -i")


if __name__ == '__main__':
    main()
