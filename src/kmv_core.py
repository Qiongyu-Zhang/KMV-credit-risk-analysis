import numpy as np
import pandas as pd
from scipy.optimize import fsolve
from scipy.stats import norm
from config.settings import WINDOW_SIZE, TIME_HORIZON

def calculate_equity_volatility(closing_prices):
    """计算股权年化波动率（滚动窗口）"""
    # 计算对数收益率
    returns = np.diff(np.log(closing_prices))
    # 滚动窗口计算波动率并年化
    sigmaE = pd.Series(returns).rolling(
        window=WINDOW_SIZE, 
        min_periods=WINDOW_SIZE
    ).std() * np.sqrt(252)
    # 补NaN对齐长度
    sigmaE = np.concatenate([[np.nan], sigmaE])
    return sigmaE

def solve_merton_equations(E, D, r, sigmaE):
    """
    求解Merton模型的非线性方程组，得到资产价值V和资产波动率sigmaV
    """
    T = TIME_HORIZON
    
    def merton_equations(x):
        V, sigmaV = x
        # 计算d1和d2
        d1 = (np.log(V / D) + (r + 0.5 * sigmaV**2) * T) / (sigmaV * np.sqrt(T))
        d2 = d1 - sigmaV * np.sqrt(T)
        # 股权价值方程
        eq1 = V * norm.cdf(d1) - D * np.exp(-r * T) * norm.cdf(d2) - E
        # 股权波动率方程
        eq2 = (V * norm.cdf(d1) * sigmaV) / E - sigmaE
        return [eq1, eq2]
    
    # 优化初始猜测值
    debt_pv = D * np.exp(-r * T)
    initial_V = E + debt_pv
    initial_sigmaV = sigmaE * E / initial_V
    initial_guess = [initial_V, initial_sigmaV]
    
    try:
        sol = fsolve(merton_equations, initial_guess, maxfev=1000, xtol=1e-6)
        return sol[0], sol[1]
    except:
        return np.nan, np.nan

def calculate_dd_edf(data):
    """计算违约距离(DD)和违约概率(EDF)"""
    # 计算违约点D
    data['D'] = data['短期负债'] + 0.5 * data['长期负债']
    
    # 提取核心数组
    E = data['总市值(元)'].values
    rf = data['rf'].values
    closing_prices = data['收盘价(元)'].values
    
    # 计算股权波动率
    sigmaE = calculate_equity_volatility(closing_prices)
    
    # 初始化违约距离和违约概率
    DD = np.full(len(E), np.nan)
    EDF = np.full(len(E), np.nan)
    valid_count = 0
    
    # 逐行计算
    for i in range(len(E)):
        if (i > WINDOW_SIZE 
            and not np.isnan(sigmaE[i]) 
            and E[i] > 0 
            and data['D'].iloc[i] > 0):
            try:
                V, sigmaV = solve_merton_equations(
                    E[i], data['D'].iloc[i], rf[i], sigmaE[i]
                )
                if np.isnan(V) or np.isnan(sigmaV):
                    continue
                
                # 计算违约距离DD
                d1 = (np.log(V / data['D'].iloc[i]) + (rf[i] + 0.5 * sigmaV**2) * TIME_HORIZON) / (sigmaV * np.sqrt(TIME_HORIZON))
                DD[i] = d1 - sigmaV * np.sqrt(TIME_HORIZON)
                valid_count += 1
            except Exception as e:
                print(f"第{i}行计算异常: {str(e)}")
                continue
    
    # 检查有效数据量
    if valid_count < 10:
        raise ValueError(f"有效计算点仅{valid_count}个，不足10个，请检查数据质量")
    
    # 计算违约概率EDF
    EDF = norm.cdf(-DD)
    EDF = np.clip(EDF, 0, 1)  # 限制在0-1之间
    
    # 封装结果
    result = pd.DataFrame({
        '日期': data['日期'],
        '违约距离(DD)': DD,
        '违约概率(EDF)': EDF
    })
    return result