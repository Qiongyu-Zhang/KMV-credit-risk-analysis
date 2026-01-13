import matplotlib.pyplot as plt
from config.settings import EDF_ALERT_THRESHOLD
import numpy as np

# 设置中文字体
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False


def plot_kmv_results(result):
    """绘制违约距离和违约概率时序图"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    fig.subplots_adjust(wspace=0.3)

    # 违约距离时序图
    ax1.plot(result["日期"], result["违约距离(DD)"], color="#0072BD", linewidth=1.5)
    ax1.set_title("(a) 违约距离时序", fontsize=12)
    ax1.set_ylabel("违约距离 (DD)")
    ax1.grid(linestyle="--", alpha=0.7)
    ax1.tick_params(axis="x", rotation=45)

    # 违约概率演化图
    valid_mask = ~np.isnan(result["违约概率(EDF)"])
    ax2.plot(
        result["日期"][valid_mask],
        result["违约概率(EDF)"][valid_mask] * 100,
        color="#D95319",
        linewidth=1.5,
    )
    ax2.axhline(
        y=EDF_ALERT_THRESHOLD,
        linestyle="--",
        color="#7F7F7F",
        label=f"警戒阈值 ({EDF_ALERT_THRESHOLD}%)",
    )
    ax2.set_title("(b) 违约概率演化", fontsize=12)
    ax2.set_ylabel("违约概率 (EDF, %)")
    ax2.grid(linestyle="--", alpha=0.7)
    ax2.legend()
    ax2.tick_params(axis="x", rotation=45)

    plt.tight_layout()
    plt.show()
