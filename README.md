# 用户行为分析看板

基于 Flask + SQLite + ECharts 的用户行为分析看板。

## 功能模块
- KPI 卡片：PV / UV / 会话数 / 跳出率
- 访问趋势折线图
- 转化漏斗图
- 活跃时段热力图
- 热门页面 Top 10
- 设备 & 地区分布
- 7日用户留存矩阵

## 快速启动
```bash
pip install -r requirements.txt
python init_db.py       # 初始化数据库
python api.py           # 启动 API 服务（端口 5050）
```
然后用浏览器打开 `dashboard.html`。
