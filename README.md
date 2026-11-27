# 两本账

Android 和网页用同一套界面、同一个账号记账。手记按常见记账软件来做。导入微信和支付宝之后，不计入的每一笔都有规则和原因，对不上的停在待确认。

本仓库和「有据问答」没有代码、数据和进度上的依赖。

需求、验收、技术选型和周计划见 [需求与计划.md](需求与计划.md)。安装步骤见 [环境安装.md](环境安装.md)。

## 现在能跑的框架

界面在 `client/`，接口在 `server/`。两端首页都显示「两本账」。接口目前只有 `GET /health`。

```text
cd client
flutter test
flutter run -d chrome
flutter run -d liangben
```

```text
cd server
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m uvicorn app.main:app --reload
```

登录、账本和同步从第 1 周再接。数据库还没启动。
