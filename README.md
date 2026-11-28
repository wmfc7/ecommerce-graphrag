# 多模态电商售后 GraphRAG · 第一周部署

首次试装从[Windows 部署指南](docs/deploy_guide.md)的五步命令开始。成功后 PowerShell 会打印并打开实际使用的 Swagger 地址。默认端口可用时，Swagger 端口为 8000，Neo4j Browser 端口为 7474。现有 `/chat` 接收表单和图片，返回占位轨迹。

| 交付物 | 入口 |
| --- | --- |
| E-1 容器与端口 | [Compose](deploy/docker-compose.yml)、[环境变量模板](deploy/.env.example) |
| E-2 部署与复现 | [部署指南、截图、试装记录](docs/deploy_guide.md) |
| E-3 健康检查 | [接口与三次实测](docs/api_health.md) |
| E-4 初始化 | [灌数命令、数据边界及对接项](docs/init_data.md) |
| X-1 个人提交 | [徐峻威第一周自查](docs/week1_selfcheck_xujunwei.md) |
