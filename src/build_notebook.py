from pathlib import Path
import nbformat as nbf
from nbformat.v4 import new_notebook, new_markdown_cell, new_code_cell

ROOT = Path(__file__).resolve().parent.parent
NB = ROOT / "notebooks" / "01_电商分析全流程演示.ipynb"

nb = new_notebook()
cells = []

cells.append(new_markdown_cell(
    "# 国内多平台电商客户价值与退货分析\n"
    "从数据清洗、EDA、RFM 分层、同期群留存到退货风险建模的全流程演示，数据为国内多平台电商公开订单集。"
))

cells.append(new_markdown_cell("## 1. 环境与数据加载"))
cells.append(new_code_cell(
    "import sys, json\n"
    "from pathlib import Path\n"
    "import pandas as pd\n"
    "from IPython.display import Image, display\n"
    "\n"
    "sys.path.append(str(Path.cwd().parent / 'src'))\n"
    "from config import PROCESSED, FIGURES, MODELS\n"
    "\n"
    "if not (PROCESSED / 'orders_enriched.csv').exists():\n"
    "    from data_prep import build_order_level, build_customer_level\n"
    "    orders = build_order_level()\n"
    "    build_customer_level(orders)\n"
    "\n"
    "orders = pd.read_csv(PROCESSED / 'orders_enriched.csv', parse_dates=['purchase_date'])\n"
    "customers = pd.read_csv(PROCESSED / 'customers.csv')\n"
    "print('订单数', orders.shape[0], '用户数', customers.shape[0])"
))

cells.append(new_markdown_cell("## 2. 核心 KPI"))
cells.append(new_code_cell(
    "kpi = {\n"
    "    '有效订单数': len(orders),\n"
    "    'GMV(元)': round(orders['revenue'].sum(), 2),\n"
    "    '客单价(元)': round(orders['revenue'].mean(), 2),\n"
    "    '下单用户数': customers['user_id'].nunique(),\n"
    "    '复购率': round(customers['repeat'].mean(), 4),\n"
    "    '退货率': round(orders['is_return'].mean(), 4),\n"
    "    '平均评价': round(orders['review'].mean(), 3),\n"
    "}\n"
    "pd.Series(kpi, name='数值').to_frame()"
))

cells.append(new_markdown_cell("## 3. 趋势与收入结构"))
cells.append(new_code_cell(
    "display(Image(str(FIGURES / 'monthly_trend.png')))\n"
    "display(Image(str(FIGURES / 'revenue_by_platform.png')))\n"
    "display(Image(str(FIGURES / 'revenue_by_region.png')))\n"
    "display(Image(str(FIGURES / 'revenue_by_category.png')))"
))

cells.append(new_markdown_cell("## 4. RFM 客户分层"))
cells.append(new_code_cell(
    "segments = pd.read_csv(PROCESSED / 'rfm_segments.csv')\n"
    "display(segments)\n"
    "display(Image(str(FIGURES / 'rfm_segments.png')))"
))

cells.append(new_markdown_cell("## 5. 同期群留存"))
cells.append(new_code_cell(
    "display(Image(str(FIGURES / 'cohort_retention.png')))"
))

cells.append(new_markdown_cell("## 6. 退货分析"))
cells.append(new_code_cell(
    "display(pd.read_csv(PROCESSED / 'return_by_category.csv'))\n"
    "display(Image(str(FIGURES / 'return_by_category.png')))\n"
    "display(Image(str(FIGURES / 'return_by_review.png')))"
))

cells.append(new_markdown_cell("## 7. 退货风险预测模型"))
cells.append(new_code_cell(
    "with open(MODELS / 'metrics.json', encoding='utf-8') as f:\n"
    "    metrics = json.load(f)\n"
    "print('切分月份:', metrics['cutoff_month'], '| 测试集正例率:', metrics['test_positive_rate'])\n"
    "test = metrics['random_forest']['test']\n"
    "pd.Series({k: v for k, v in test.items() if k != 'confusion_matrix'}).to_frame('随机森林测试集')"
))
cells.append(new_code_cell(
    "display(Image(str(FIGURES / 'feature_importance.png')))\n"
    "pd.read_csv(MODELS / 'feature_importance.csv', index_col=0).head(10)"
))

cells.append(new_markdown_cell(
    "## 8. 结论\n"
    "- 收入集中在一线及新一线城市，服装鞋帽 GMV 第一且退货率最高。\n"
    "- 重要价值 + 忠诚客户贡献约 59% GMV，高价值沉默客户是召回重点。\n"
    "- 评价与退货相关性弱，需用订单与商品特征单独识别退货风险。\n"
    "- 完整报告见 `reports/analysis_report.md`。"
))

nb["cells"] = cells
nb["metadata"] = {
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python", "version": "3.12"},
}
NB.parent.mkdir(parents=True, exist_ok=True)
with open(NB, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print(f"written {NB}")
