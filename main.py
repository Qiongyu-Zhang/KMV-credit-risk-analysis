from src.data_loader import merge_and_save_data, load_processed_data
from src.kmv_core import calculate_dd_edf
from src.plot_utils import plot_kmv_results


def main():
    """KMV模型分析主流程"""
    print("========== 开始获取并预处理数据 ==========")
    # 获取并保存原始数据
    merge_and_save_data()
    # 加载预处理后的数据
    data = load_processed_data()

    print("========== 开始计算KMV模型指标 ==========")
    # 计算违约距离和违约概率
    kmv_result = calculate_dd_edf(data)

    print("========== 绘制分析结果图表 ==========")
    # 可视化结果
    plot_kmv_results(kmv_result)

    # 输出结果前10行
    print("\n========== KMV模型分析结果（前10行） ==========")
    print(kmv_result.dropna().head(10))

    return kmv_result


if __name__ == "__main__":
    # 运行主程序
    result = main()
