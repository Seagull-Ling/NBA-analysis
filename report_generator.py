import os
from datetime import datetime
from config import REPORT_DIR, OUTPUT_DIR
from player_evaluation import PlayerEvaluator
from career_trend import CareerTrendAnalyzer
from data_loader import find_player_by_name


class ReportGenerator:
    def __init__(self):
        self.evaluator = PlayerEvaluator()
        self.trend_analyzer = CareerTrendAnalyzer()
        self.evaluator.evaluate()
    
    def _find_season_player(self, player_name):
        player_name = player_name.strip()
        
        for p in self.trend_analyzer.available_players:
            if player_name == p:
                return p
        
        for p in self.trend_analyzer.available_players:
            if player_name in p or p in player_name:
                return p
        
        name_parts = player_name.replace('-', ' ').replace('·', ' ').split()
        for p in self.trend_analyzer.available_players:
            db_parts = p.replace('-', ' ').replace('·', ' ').split()
            common = set(name_parts) & set(db_parts)
            if len(common) >= 1:
                return p
        
        return None
    
    def generate_player_report(self, player_name):
        print(f"正在查找球员: {player_name}")
        
        player_analysis = self.evaluator.analyze_player_strengths_weaknesses(player_name)
        
        if player_analysis is None:
            return f"未找到球员: {player_name}\n可用球员: {self.evaluator.scores['球员'].tolist()}"
        
        print(f"找到球员: {player_analysis['球员']}")
        
        career_analysis = None
        season_player = self._find_season_player(player_analysis['球员'])
        if season_player:
            career_analysis = self.trend_analyzer.analyze_career_stage(season_player)
        else:
            season_player = self._find_season_player(player_name)
            if season_player:
                career_analysis = self.trend_analyzer.analyze_career_stage(season_player)
        
        report = []
        report.append("=" * 80)
        report.append("NBA球员分析报告")
        report.append("=" * 80)
        report.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"球员名称: {player_analysis['球员']}")
        report.append("")
        
        report.append("-" * 80)
        report.append("一、综合评分与排名")
        report.append("-" * 80)
        report.append(f"综合排名: 第 {player_analysis['综合排名']} 名")
        report.append(f"综合评分: {player_analysis['综合评分']:.2f} 分 (满分100)")
        report.append("")
        report.append("各项细分评分:")
        report.append(f"  进攻评分: {player_analysis['进攻评分']:.2f}")
        report.append(f"  组织评分: {player_analysis['组织评分']:.2f}")
        report.append(f"  防守评分: {player_analysis['防守评分']:.2f}")
        report.append("")
        
        report.append("-" * 80)
        report.append("二、技术特点分析")
        report.append("-" * 80)
        report.append("优势项目:")
        for strength in player_analysis['优势']:
            report.append(f"  ✓ {strength}")
        report.append("")
        report.append("待提升项目:")
        for weakness in player_analysis['短板']:
            report.append(f"  ✗ {weakness}")
        report.append("")
        
        report.append("-" * 80)
        report.append("三、详细数据统计")
        report.append("-" * 80)
        stats = player_analysis['各项数据']
        report.append(f"场均得分: {stats['得分']:.1f} 分")
        report.append(f"投篮命中率: {stats['命中率']:.1%}")
        report.append(f"三分命中率: {stats['三分命中率']:.1%}")
        report.append(f"罚球命中率: {stats['罚球命中率']:.1%}")
        report.append(f"场均篮板: {stats['篮板']:.1f} 个")
        report.append(f"场均助攻: {stats['助攻']:.1f} 次")
        report.append(f"场均抢断: {stats['抢断']:.2f} 次")
        report.append(f"场均盖帽: {stats['盖帽']:.2f} 次")
        report.append("")
        
        if career_analysis:
            report.append("-" * 80)
            report.append("四、生涯发展轨迹")
            report.append("-" * 80)
            report.append(f"当前生涯阶段: {career_analysis['生涯阶段']}")
            report.append(f"已有赛季数据: {career_analysis['赛季数']} 个赛季")
            report.append("")
            
            latest = career_analysis['最新赛季数据']
            report.append(f"最新赛季 ({latest['赛季']}) 表现:")
            report.append(f"  得分: {latest['得分']:.1f}")
            report.append(f"  命中率: {latest['命中率']:.1%}")
            report.append(f"  篮板: {latest['篮板']:.1f}")
            report.append(f"  助攻: {latest['助攻']:.1f}")
            report.append("")
            
            high = career_analysis['生涯最高分']
            report.append(f"生涯巅峰: {high['赛季']}赛季，场均 {high['得分']:.1f} 分")
            report.append("")
            
            report.append("各项数据趋势:")
            for stat, trend in career_analysis['各项趋势'].items():
                report.append(f"  {stat}: {trend['趋势']} (生涯均值: {trend['生涯均值']:.2f})")
            report.append("")
        
        report.append("-" * 80)
        report.append("五、综合评价")
        report.append("-" * 80)
        
        overall_rank = player_analysis['综合排名']
        total_players = len(self.evaluator.scores)
        
        if overall_rank <= 5:
            tier = "联盟顶级球星"
        elif overall_rank <= 15:
            tier = "全明星级别球员"
        elif overall_rank <= 30:
            tier = "优质首发球员"
        else:
            tier = "轮换级别球员"
        
        report.append(f"球员定位: {tier}")
        report.append(f"联盟排名: 第 {overall_rank} 位 (共 {total_players} 位球员)")
        report.append("")
        
        if career_analysis and career_analysis['生涯阶段'] == '上升期':
            report.append("发展前景: 球员正处于上升期，有望继续提升表现，未来可期。")
        elif career_analysis and career_analysis['生涯阶段'] == '下滑期':
            report.append("发展前景: 球员正处于下滑期，建议关注状态变化和伤病情况。")
        else:
            report.append("发展前景: 球员表现稳定，是球队可靠的战力。")
        
        report.append("")
        report.append("=" * 80)
        report.append("报告生成完毕")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def generate_ranking_report(self, top_n=20):
        rankings = self.evaluator.get_player_rankings(top_n=top_n)
        
        report = []
        report.append("=" * 80)
        report.append("NBA球员综合评分排行榜")
        report.append("=" * 80)
        report.append(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"显示排名: Top {top_n}")
        report.append("")
        
        report.append("-" * 80)
        report.append(f"{'排名':<6}{'球员':<15}{'球队':<10}{'综合评分':<10}{'进攻':<8}{'组织':<8}{'防守':<8}")
        report.append("-" * 80)
        
        for _, row in rankings.iterrows():
            report.append(f"{row['综合排名']:<6}{row['球员']:<15}{row['球队']:<10}{row['综合评分']:<10.2f}{row['进攻评分']:<8.1f}{row['组织评分']:<8.1f}{row['防守评分']:<8.1f}")
        
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)
    
    def save_report(self, report_content, filename):
        filepath = os.path.join(REPORT_DIR, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(report_content)
        return filepath
    
    def generate_full_analysis_package(self, player_name):
        player_report = self.generate_player_report(player_name)
        ranking_report = self.generate_ranking_report(top_n=20)
        
        full_report = player_report + "\n\n\n" + ranking_report
        
        filename = f"{player_name}_分析报告_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = self.save_report(full_report, filename)
        
        return {
            'player_report': player_report,
            'ranking_report': ranking_report,
            'full_report': full_report,
            'saved_path': filepath
        }


def main():
    print("=" * 80)
    print("NBA分析报告生成器")
    print("=" * 80)
    
    generator = ReportGenerator()
    
    print("\n[1] 生成排行榜报告...")
    ranking_report = generator.generate_ranking_report(top_n=10)
    print(ranking_report)
    
    print("\n[2] 生成球员详细报告（斯蒂芬-库里）...")
    player_report = generator.generate_player_report('库里')
    print(player_report)
    
    print("\n[3] 保存完整分析包...")
    result = generator.generate_full_analysis_package('斯蒂芬-库里')
    print(f"报告已保存至: {result['saved_path']}")


if __name__ == '__main__':
    main()
