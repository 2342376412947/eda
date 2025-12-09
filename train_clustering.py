import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
import sqlite3
import pickle
import os

# 获取项目根目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DB_PATH = os.path.join(PROJECT_ROOT, 'vessel_eta.db')

def extract_trips():
    """
    从原始日志中提取“航程”的简单逻辑。
    “航程”定义为船舶的连续移动。
    """
    if not os.path.exists(DB_PATH):
        print(f"Database {DB_PATH} not found. Please run data_loader.py first.")
        return pd.DataFrame()

    conn = sqlite3.connect(DB_PATH)
    # 按时间顺序查询原始日志
    query = "SELECT mmsi, lat, lon, timestamp FROM ais_logs ORDER BY mmsi, timestamp"
    df = pd.read_sql(query, conn)
    conn.close()
    
    if df.empty:
        return pd.DataFrame()

    # 转换 timestamp 为 datetime 对象 (SQLite 存储为字符串)
    df['timestamp'] = pd.to_datetime(df['timestamp'])

    trips = []
    # 将点分组为航程的逻辑（演示用简化版）
    # 实际上，你会根据长时间间隔（> 24小时）或港口停靠来分割
    # 这里为了简单起见，我们只取每艘船数据的开始和结束作为一个“航程”
    
    for mmsi, group in df.groupby('mmsi'):
        if len(group) < 10: continue # Skip short tracks
        
        start_point = group.iloc[0]
        end_point = group.iloc[-1]
        
        duration = (end_point['timestamp'] - start_point['timestamp']).total_seconds() / 3600.0
        
        # 聚类的特征向量：[Start_Lat, Start_Lon, End_Lat, End_Lon]
        # 这代表了“路线几何形状”
        trips.append({
            'mmsi': int(mmsi),
            'start_lat': start_point['lat'],
            'start_lon': start_point['lon'],
            'end_lat': end_point['lat'],
            'end_lon': end_point['lon'],
            'duration': duration
        })
        
    return pd.DataFrame(trips)

def train_clustering_model():
    print("正在从数据库提取航程...")
    trips_df = extract_trips()
    
    if trips_df.empty:
        print("未找到航程！请先加载数据。")
        return

    print(f"找到 {len(trips_df)} 个航程。正在训练 K-Means...")
    
    # 聚类特征：起点和终点坐标
    X = trips_df[['start_lat', 'start_lon', 'end_lat', 'end_lon']]
    
    # K-Means 聚类
    kmeans = KMeans(n_clusters=5, random_state=42) # 假设有 5 条主要路线
    trips_df['cluster_id'] = kmeans.fit_predict(X)
    
    # 保存模型
    with open('route_cluster_model.pkl', 'wb') as f:
        pickle.dump(kmeans, f)
        
    print("聚类完成。正在将结果保存到数据库...")
    
    # 更新数据库中的聚类 ID（模拟更新）
    # 在实际应用中，你会在此时更新 'trips' 表
    print(trips_df[['mmsi', 'cluster_id']].head())
    print("模型已保存到 'route_cluster_model.pkl'")

if __name__ == "__main__":
    train_clustering_model()
