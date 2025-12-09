-- 船舶 ETA 预测系统的数据库模式 (SQLite版)

-- 1. 船舶表
-- 存储每艘船的静态信息
CREATE TABLE IF NOT EXISTS vessels (
    mmsi INTEGER PRIMARY KEY,
    vessel_name TEXT,
    vessel_type INTEGER, -- AIS 船舶类型代码（例如 70 代表货船）
    length REAL,
    width REAL,
    flag_country TEXT
);

-- 2. 原始 AIS 日志表
-- 存储原始 GPS 点（海量数据）
CREATE TABLE IF NOT EXISTS ais_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    mmsi INTEGER,
    lat REAL NOT NULL,
    lon REAL NOT NULL,
    speed REAL, -- SOG (对地速度)
    course REAL, -- COG (对地航向)
    timestamp TEXT NOT NULL, -- SQLite通常用TEXT存储ISO8601时间
    status TEXT,
    FOREIGN KEY (mmsi) REFERENCES vessels(mmsi)
);

-- 查询航程的关键索引
CREATE INDEX IF NOT EXISTS idx_mmsi_time ON ais_logs (mmsi, timestamp);

-- 3. 航程表（处理后的数据）
-- 代表从港口 A 到港口 B 的单次航行
CREATE TABLE IF NOT EXISTS trips (
    trip_id INTEGER PRIMARY KEY AUTOINCREMENT,
    mmsi INTEGER,
    start_lat REAL,
    start_lon REAL,
    end_lat REAL,
    end_lon REAL,
    start_time TEXT,
    end_time TEXT,
    duration_hours REAL, -- 回归的目标变量
    distance_km REAL,
    avg_speed REAL,
    cluster_id INTEGER DEFAULT -1, -- 由无监督学习分配
    FOREIGN KEY (mmsi) REFERENCES vessels(mmsi)
);

-- 4. 路线聚类表（无监督学习结果）
-- 存储识别出的路线的质心或元数据
CREATE TABLE IF NOT EXISTS route_clusters (
    cluster_id INTEGER PRIMARY KEY,
    cluster_name TEXT, -- 例如 "路线 A: 上海 -> 洛杉矶"
    avg_duration REAL,
    avg_distance REAL,
    description TEXT
);
