import pandas as pd
import sqlite3
from datetime import datetime
import os

# 获取项目根目录 (保持不变，用于确定数据库生成在哪里)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DB_PATH = os.path.join(PROJECT_ROOT, 'vessel_eta.db')

def load_ais_data(csv_file_path):
    """
    读取 AIS CSV 数据，进行清洗，并将其插入数据库。
    """
    if not os.path.exists(csv_file_path):
        print(f"Error: File {csv_file_path} not found.")
        print("请检查路径是否正确，或者文件名是否包含隐藏的空格。")
        return

    print(f"Loading data from {csv_file_path}...")
    
    # 1. 读取 CSV
    cols = ['MMSI', 'BaseDateTime', 'LAT', 'LON', 'SOG', 'COG', 'VesselType']
    try:
        df = pd.read_csv(csv_file_path, usecols=cols)
    except ValueError as e:
        print(f"列名匹配错误: {e}")
        print("尝试读取 CSV 前几行以确认列名...")
        df_head = pd.read_csv(csv_file_path, nrows=1)
        print(f"CSV 实际列名: {df_head.columns.tolist()}")
        return
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return
    
    # 2. 数据清洗
    print("Cleaning data...")
    df = df[(df['VesselType'] >= 70) & (df['VesselType'] <= 79)] # 筛选货船
    df = df[df['SOG'] > 1.0] # 筛选移动中的船舶
    df.dropna(subset=['LAT', 'LON', 'BaseDateTime'], inplace=True)
    
    # 转换时间戳
    df['BaseDateTime'] = pd.to_datetime(df['BaseDateTime'])
    
    # 3. 插入数据库
    print(f"Connecting to database {DB_PATH}...")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 即使 schema.sql 没找到，这里也最好手动建一下表，防止报错
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vessels (
            mmsi INTEGER PRIMARY KEY,
            vessel_type INTEGER
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ais_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            mmsi INTEGER,
            lat REAL,
            lon REAL,
            speed REAL,
            course REAL,
            timestamp TEXT
        )
    """)
    
    # 插入船舶信息 (唯一的 MMSI)
    unique_vessels = df[['MMSI', 'VesselType']].drop_duplicates('MMSI')
    print(f"Inserting {len(unique_vessels)} unique vessels...")
    
    for _, row in unique_vessels.iterrows():
        sql = "INSERT OR IGNORE INTO vessels (mmsi, vessel_type) VALUES (?, ?)"
        cursor.execute(sql, (row['MMSI'], row['VesselType']))
        
    # 插入日志
    print(f"Inserting {len(df)} log entries...")
    sql = "INSERT INTO ais_logs (mmsi, lat, lon, speed, course, timestamp) VALUES (?, ?, ?, ?, ?, ?)"
    
    batch_size = 5000 # 稍微调大一点以加快速度
    val_batch = []
    
    for _, row in df.iterrows():
        timestamp_str = row['BaseDateTime'].strftime('%Y-%m-%d %H:%M:%S')
        val_batch.append((
            row['MMSI'], row['LAT'], row['LON'], 
            row['SOG'], row['COG'], timestamp_str
        ))
        
        if len(val_batch) >= batch_size:
            cursor.executemany(sql, val_batch)
            conn.commit()
            val_batch = []
            
    if val_batch:
        cursor.executemany(sql, val_batch)
        conn.commit()
        
    print("Data loading complete!")
    cursor.close()
    conn.close()

if __name__ == "__main__":

    target_csv = r"E:\大三上\机器学习数据库课设\AIS_2022_01_01.csv"
    
    print(f"目标数据文件: {target_csv}")
    load_ais_data(target_csv)