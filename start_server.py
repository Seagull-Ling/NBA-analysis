import os
import sys

os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("NBA球员数据分析系统")
print("=" * 60)
print("\n正在初始化系统...\n")

try:
    from app import app, get_players_data, get_game_data, model_accuracy
    
    players = get_players_data()
    games = get_game_data()
    
    print("系统初始化完成！")
    print("-" * 60)
    print(f"球员数据：{len(players)} 名球员已加载")
    print(f"比赛数据：{len(games)} 条虚拟比赛记录已生成")
    print(f"预测模型：准确率 {model_accuracy*100:.1f}%")
    print("-" * 60)
    print(f"\n服务器地址：http://localhost:5000")
    print(f"本地访问：http://127.0.0.1:5000")
    print(f"\n按 Ctrl+C 停止服务器")
    print("=" * 60)
    
    app.run(debug=False, host='0.0.0.0', port=5000)
    
except Exception as e:
    print(f"\n错误：{e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
