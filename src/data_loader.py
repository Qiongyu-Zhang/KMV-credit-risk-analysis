import akshare as ak
import pandas as pd
from config.settings import (
    STOCK_CODE, START_DATE, END_DATE, TOTAL_SHARES,
    RAW_DATA_PATH, STOCK_DATA_FILENAME, BOND_DATA_FILENAME
)

def get_stock_price_data():
    """获取股票历史价格数据并计算总市值"""
    price_df = ak.stock_zh_a_hist(
        symbol=STOCK_CODE, 
        period="daily", 
        start_date=START_DATE, 
        end_date=END_DATE, 
        adjust=""
    )
    price_df['日期'] = pd.to_datetime(price_df['日期'])
    price_df.rename(columns={'收盘': '收盘价(元)'}, inplace=True)
    # 计算总市值
    price_df['总市值(元)'] = price_df['收盘价(元)'] * TOTAL_SHARES
    return price_df

def get_balance_sheet_data():
    """获取资产负债表数据（短期/长期负债）"""
    balance_sheet = ak.stock_financial_report_sina(
        stock=STOCK_CODE, 
        symbol="资产负债表"
    )
    balance_sheet['日期'] = pd.to_datetime(balance_sheet['报告日'])
    bs_df = balance_sheet[['日期', '流动负债合计', '非流动负债合计', '负债合计']].copy()
    bs_df.rename(
        columns={'流动负债合计': '短期负债', '非流动负债合计': '长期负债'}, 
        inplace=True
    )
    return bs_df

def get_risk_free_rate():
    """获取十年期国债收益率（无风险利率）"""
    bond_yield = ak.bond_china_yield()
    bond_yield['日期'] = pd.to_datetime(bond_yield['日期'])
    bond_yield = bond_yield[['日期', '10年']]
    bond_yield.rename(columns={'10年': 'rf'}, inplace=True)
    bond_yield['rf'] = bond_yield['rf'] / 100  # 转换为小数
    return bond_yield

def merge_and_save_data():
    """合并所有数据并保存到指定路径"""
    # 获取各部分数据
    price_df = get_stock_price_data()
    bs_df = get_balance_sheet_data()
    bond_yield = get_risk_free_rate()

    # 合并财务数据到股价数据
    merged_df = pd.merge_asof(
        price_df.sort_values('日期'),
        bs_df.sort_values('日期'),
        on='日期',
        direction='backward'
    )

    # 合并无风险利率
    final_df = pd.merge(merged_df, bond_yield, on='日期', how='left')
    final_df['rf'] = final_df['rf'].ffill()  # 前向填充缺失值

    # 确保数据目录存在
    import os
    os.makedirs(RAW_DATA_PATH, exist_ok=True)

    # 保存数据
    final_df.to_csv(
        RAW_DATA_PATH + STOCK_DATA_FILENAME, 
        index=False, 
        encoding='gbk'
    )
    bond_yield.to_excel(
        RAW_DATA_PATH + BOND_DATA_FILENAME, 
        index=False
    )
    return final_df

def load_processed_data():
    """加载预处理后的股票数据（供建模使用）"""
    try:
        data = pd.read_csv(RAW_DATA_PATH + STOCK_DATA_FILENAME, encoding='gbk')
    except UnicodeDecodeError:
        data = pd.read_csv(RAW_DATA_PATH + STOCK_DATA_FILENAME, encoding='gb18030')
    
    # 日期格式转换+去重
    data['日期'] = pd.to_datetime(data['日期'], format='%Y-%m-%d')
    data = data.drop_duplicates(subset='日期', keep='last').reset_index(drop=True)
    
    # 检查必要列
    required_columns = ['日期', '收盘价(元)', '总市值(元)', '短期负债', '长期负债', 'rf']
    missing_columns = [col for col in required_columns if col not in data.columns]
    if missing_columns:
        raise ValueError(f"数据缺少必要列: {missing_columns}")
    
    return data