import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import pickle


# 你应该用 `pd.read_sql("SELECT * FROM trips", conn)` 替换这部分
def get_training_data():
    # 特征：距离 (km), 平均速度 (knots), ClusterID (路线类型)
    # 目标：持续时间 (小时)
    data = {
        'distance_km': np.random.uniform(100, 5000, 1000),
        'avg_speed': np.random.uniform(10, 25, 1000),
        'cluster_id': np.random.randint(0, 5, 1000)
    }
    df = pd.DataFrame(data)
    
    # 生成带有噪音的合成目标数据
    # 时间 = 距离 / 速度 + 路线因子 + 噪音
    df['duration'] = (df['distance_km'] / (df['avg_speed'] * 1.852)) * (1 + df['cluster_id'] * 0.05) + np.random.normal(0, 2, 1000)
    
    return df

def train_eta_predictor():
    print("正在加载训练数据...")
    df = get_training_data()
    
    X = df[['distance_km', 'avg_speed', 'cluster_id']]
    y = df['duration']
    
    # 分割数据
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("正在训练随机森林回归器...")
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    # 评估
    predictions = model.predict(X_test)
    mae = mean_absolute_error(y_test, predictions)
    print(f"模型训练完成。MAE: {mae:.2f} 小时")
    
    # 保存模型
    with open('eta_predictor_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    print("模型已保存到 'eta_predictor_model.pkl'")

if __name__ == "__main__":
    train_eta_predictor()
