import pickle
import pandas as pd
import numpy as np

def load_models():
    """加载训练好的聚类和回归模型。"""
    try:
        with open('route_cluster_model.pkl', 'rb') as f:
            cluster_model = pickle.load(f)
        with open('eta_predictor_model.pkl', 'rb') as f:
            eta_model = pickle.load(f)
        return cluster_model, eta_model
    except FileNotFoundError:
        print("错误：未找到模型。请先运行训练脚本。")
        return None, None

def predict_eta(start_lat, start_lon, end_lat, end_lon, avg_speed, distance_km):
    """
    预测给定航程的 ETA。
    """
    cluster_model, eta_model = load_models()
    if not cluster_model or not eta_model:
        return

    # 第一步：识别路线聚类（无监督）
    # 输入：[Start_Lat, Start_Lon, End_Lat, End_Lon]
    route_features = np.array([[start_lat, start_lon, end_lat, end_lon]])
    cluster_id = cluster_model.predict(route_features)[0]
    print(f"-> 识别出的路线聚类：{cluster_id}")

    # 第二步：预测持续时间（监督）
    # 输入：[Distance, AvgSpeed, ClusterID]
    # 注意：确保顺序与训练数据一致
    features = pd.DataFrame([{
        'distance_km': distance_km,
        'avg_speed': avg_speed,
        'cluster_id': cluster_id
    }])
    
    predicted_hours = eta_model.predict(features)[0]
    
    days = int(predicted_hours // 24)
    hours = int(predicted_hours % 24)
    minutes = int((predicted_hours * 60) % 60)
    
    print(f"-> 预测航行时间：{predicted_hours:.2f} 小时")
    print(f"-> ETA: {days} 天, {hours} 小时, {minutes} 分钟")
    return predicted_hours

if __name__ == "__main__":
    print("=== 船舶 ETA 预测系统 ===")
    print("输入起点和终点城市名以预测到达时间。")

    # 常用城市经纬度字典，可自行扩展
    city_coords = {
        "上海": (31.23, 121.47),
        "洛杉矶": (33.74, -118.27),
        "天津": (39.12, 117.20),
        "新加坡": (1.35, 103.82),
        "鹿特丹": (51.92, 4.48),
        "釜山": (35.10, 129.04),
        "香港": (22.30, 114.17),
        # 可继续添加
    }

    try:
        start_city = input("起点城市名: ")
        end_city = input("终点城市名: ")
        if start_city not in city_coords or end_city not in city_coords:
            print("未找到城市，请检查拼写或补充城市坐标。")
            exit(1)
        s_lat, s_lon = city_coords[start_city]
        e_lat, e_lon = city_coords[end_city]
        speed = float(input("平均速度 (节): ") or 15.0)
        dist = float(input("距离 (公里): ") or 10500)

        print(f"\n航程：{start_city} ({s_lat}, {s_lon}) -> {end_city} ({e_lat}, {e_lon})")
        print(f"速度：{speed} 节, 距离：{dist} 公里")

        predict_eta(s_lat, s_lon, e_lat, e_lon, speed, dist)

    except ValueError:
        print("无效输入。")
