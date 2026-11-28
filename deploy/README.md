1. 从仓库根目录打开 PowerShell，首次根据 `deploy/.env.example` 建立根目录 `.env`，填写至少 8 位的独立密码（完整可复制命令见 `docs/deploy_guide.md`）。
2. 在根目录执行 `docker compose up -d --build --wait`，等待 `api` 和 `neo4j` 均 healthy。
3. 打开 `http://127.0.0.1:8000/docs`，用 `curl.exe -fsS http://127.0.0.1:8000/health` 确认数据库已连接。
