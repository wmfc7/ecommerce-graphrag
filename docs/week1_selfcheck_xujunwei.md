# 徐峻威 · 第 1 周自查 · 2026-11-28 · v0.1.0

## 已完成

| 编号 | 交付文件 | 按清单“通过条件”核对的证据 |
| --- | --- | --- |
| E-1 | `deploy/docker-compose.yml`、`deploy/.env.example`、`deploy/README.md` | 两项服务均 healthy，`docker compose config -q` 通过，8000 端口的 `/docs` 可访问；在 `.env` 修改三项端口后第二套环境成功启动。镜像使用明确版本标签。 |
| E-2 | `docs/deploy_guide.md`、`docs/week1_acceptance/deploy_step*.png` | 指南提供可复制的启动命令，已从全新克隆跑通。五类排障中实际复现了端口占用、只读卷权限和镜像拉取失败。非 E 成员从零启动并记录耗时 ≤30 分钟的通过条件，留待组长核验试装记录。 |
| E-3 | `api/main.py`、`docs/api_health.md`、`docs/week1_acceptance/api_health_swagger_20261128.png` | Swagger 实时请求 `/health` 和 `/version`，显示实际返回的四字段和版本。`ts` 使用 UTC+08:00 并随请求刷新。实测 `ok → degraded → ok` 均为 HTTP 200，耗时 2.1、2.4、7.5 ms，均低于 500 ms。停库期间 `/version` 仍返回 `0.1.0`。 |
| E-4 | `deploy/init_data.py`、`docs/init_data.md` | 正式 A-1/A-2/A-4 已接入。空库恢复 26.9 秒，重复灌数 33 节点、28 关系，规则覆盖 3/3，孤立节点 0。重置复测保留同订单号的外部订单和外部商品，跨项目关系触发事务回滚。数据冲突退出 1，连接失败退出 2。详见 `docs/graph_report.md`。 |
| X-1 | `README.md`、`.gitignore`、`requirements.txt`、本自查表 | 个人四段自查表及下列仓库复核证据已提交。五人自查表和每人提交次数由组长在团队仓库汇总核验。 |

**X-1 仓库复核（截至 `c5b1f44`）**

- `dev-xujunwei` 分支已有四次交付提交，Git 作者显示为 `weimo-mortal-dust`。用 `git log --oneline dev-xujunwei` 可复查 `0d9537c`（部署与探活）、`850411c`（灌数与重置）、`5ce9cbf`（部署指南与实测截图）、`c5b1f44`（正式图谱复验）。
- 根目录 `README.md` 链接五步启动指南，`requirements.txt` 引用 API 依赖清单。此前全新克隆至 `/health` 和 `/docs` 可访问用时 72.1 秒，本次 `docker compose config -q` 退出 0。
- `git check-ignore` 确认本地 `.env`、Python 缓存和 `raw_images` 原图目录被排除。受版本控制的环境模板为 `deploy/.env.example`，密码栏留空。对四次提交涉及的 40 个不同文件版本比对本机 `.env` 凭据并扫描常见令牌和私钥标记，匹配数为 0。

## 未完成

无。个人负责的具体交付要求已完成。

## 卡在等谁

无。

## 下周风险

第 2 周联调时，需与 C、D 核对标准分支从 Rule 出发的 4 跳口径。评测图片路径和请求字段若未冻结，跑批会在上传前失败，先用一条真实任务走通 `/chat` 和轨迹导出。
