import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app

if __name__ == '__main__':
    print("=" * 50)
    print("NBA球员数据分析系统启动中...")
    print("=" * 50)
    
    try:
        from app import get_players_data, get_game_data, model_accuracy
        players = get_players_data()
        games = get_game_data()
        
        print(f"球员数据加载完成，共{len(players)}名球员")
        print(f"虚拟比赛数据生成完成，共{len(games)}条记录")
        print(f"预测模型训练完成，准确率：{model_accuracy*100:.1f}%")
        print("=" * 50)
        print("服务器将在 http://localhost:5000 运行")
        print("按 Ctrl+C 停止服务器")
        print("=" * 50)
        
        app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
    except Exception as e:
        print(f"启动错误: {e}")
        import traceback
        traceback.print_exc()
