# 股票配置
STOCK_CODE = "601600"  # 中国铝业
START_DATE = "20210101"
END_DATE = "20241231"
TOTAL_SHARES = 1715910.6441 * 1e4  # 中国铝业总股本（股）

# KMV模型配置
WINDOW_SIZE = 252  # 波动率计算窗口（交易日）
TIME_HORIZON = 1   # 时间期限（年）
EDF_ALERT_THRESHOLD = 5  # 违约概率警戒阈值（%）

# 路径配置
RAW_DATA_PATH = "data/raw/"
PROCESSED_DATA_PATH = "data/processed/"
STOCK_DATA_FILENAME = "中国铝业.csv"
BOND_DATA_FILENAME = "BND_TreasYield.xlsx"