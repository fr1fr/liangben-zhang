# 两本账

Android 和网页用同一套界面、同一个账号记账。手记按常见记账软件来做。导入微信和支付宝之后，不计入的每一笔都有规则和原因，对不上的停在待确认。

本仓库和「有据问答」没有代码、数据和进度上的依赖。

需求、验收、技术选型和周计划见 [需求与计划.md](需求与计划.md)。安装步骤见 [环境安装.md](环境安装.md)。

## 现在能跑的框架

界面在 `client/`，接口在 `server/`。注册后有默认账本、分类和现金/微信/支付宝三个账户。可以记支出、收入和转账。转账不进本月支出。

本地数据库默认是 SQLite 文件 `server/data/liangben.db`。换 PostgreSQL 时设置环境变量 `DATABASE_URL`。

```text
cd server
.venv\Scripts\python -m uvicorn app.main:app --reload
```

```text
cd client
flutter run -d chrome
flutter run -d liangben
```

模拟器访问电脑上的接口用 `10.0.2.2:8000`，网页用 `127.0.0.1:8000`。先启动接口再开页面。
