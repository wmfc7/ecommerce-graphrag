# E-2 第一周部署与试装

按顺序在**同一个 Windows PowerShell 窗口**执行下面的命令。每一步只复制代码框里的内容。首次试装需要组长提供可访问的 Git 仓库地址，或者一份可用于 `git clone` 的本地仓库路径。

## 0. 打开 Docker Desktop 和 PowerShell

1. 确认电脑有至少 **8 GB 内存**，已安装 Git for Windows 和 Docker Desktop 4.x。项目需要支持 `include` 的 Docker Compose 2.20.0 或以上版本。
2. 打开 Docker Desktop，进入 **Settings → General**，确认已启用 **Use the WSL 2 based engine**，等 Docker 显示引擎已运行。Docker 容器会自带 Python。
3. 从开始菜单打开 **Windows PowerShell**，粘贴这一段并按 Enter。

```powershell
git --version
wsl --version
docker info --format '{{.OSType}}'
docker compose version
Get-NetTCPConnection -State Listen -LocalPort 7474,7687,8000 -ErrorAction SilentlyContinue
```

前三个工具都应能显示结果，`docker info` 应显示 `linux`。最后一条列出已占用的默认端口，空白表示这些端口当前可用。第三步会自动为已占用的端口选择替代端口。

缺少软件时按官方安装页操作，安装完成后重新打开 PowerShell。[Git for Windows](https://git-scm.com/install/windows) · [Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/)

## 1. 下载项目

复制执行下面整段。看到提示后，粘贴组长给的仓库地址或本地仓库路径，再按 Enter。试装计时从这一步开始。

```powershell
$trialDir = Join-Path $HOME 'ecommerce-graphrag-week1-test'
if (-not (Test-Path -LiteralPath (Join-Path $trialDir '.git'))) {
    $repo = (Read-Host '粘贴 Git 仓库地址或本地仓库路径').Trim()
    if (-not $repo) { throw '请重新执行第 1 步并输入仓库地址或路径。' }
    git clone -- $repo $trialDir
    if ($LASTEXITCODE -ne 0) { throw '克隆失败。确认仓库地址和访问权限后重做第 1 步。' }
}
```

看到 `Cloning into` 并回到 PowerShell 提示符后继续。再次试装时，已有克隆会直接复用。

## 2. 进入项目目录

```powershell
Set-Location -LiteralPath $trialDir
Get-Item -LiteralPath docker-compose.yml
```

看到 `docker-compose.yml` 后继续。

## 3. 自动配置密码和端口

复制整段执行。它会从 `deploy/.env.example` 创建本机 `.env`，自动生成密码、分配端口和设置独立的 Compose 项目名。已有 `.env` 时会直接复用，原数据卷继续使用原密码。

```powershell
if (-not (Test-Path -LiteralPath '.env')) {
    $trialId = [guid]::NewGuid().ToString('N')
    $settings = @(
        @{ Key = 'NEO4J_HTTP_PORT'; Port = 7474 }
        @{ Key = 'NEO4J_BOLT_PORT'; Port = 7687 }
        @{ Key = 'API_PORT'; Port = 8000 }
    )
    $config = (Get-Content -LiteralPath 'deploy/.env.example' -Raw -Encoding UTF8).Replace('NEO4J_PASSWORD=', "NEO4J_PASSWORD=$trialId")
    foreach ($setting in $settings) {
        $port = $setting.Port
        $listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, $port)
        try { $listener.Start() }
        catch [Net.Sockets.SocketException] {
            $listener.Stop()
            $listener = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, 0)
            $listener.Start()
        }
        $port = $listener.LocalEndpoint.Port
        $listener.Stop()
        $config = $config.Replace("$($setting.Key)=$($setting.Port)", "$($setting.Key)=$port")
    }
    $projectName = 'graphrag-week1-' + $trialId.Substring(0, 8)
    [IO.File]::WriteAllText((Join-Path $PWD '.env'), $config.TrimEnd() + "`nCOMPOSE_PROJECT_NAME=$projectName`n")
}
Write-Output '本机配置已就绪'
```

看到 `本机配置已就绪` 后继续。

## 4. 启动两个服务

```powershell
docker compose config -q
if ($LASTEXITCODE -ne 0) { throw '配置检查失败。请确认第 2、3 步已执行。' }
docker compose up -d --build --wait --wait-timeout 180
if ($LASTEXITCODE -ne 0) { throw '启动失败。请按文末的报错表处理后重跑第 4 步。' }
```

第一次可能需要下载镜像。等 `api` 和 `neo4j` 均显示 `Healthy`，再执行下一步。

## 5. 打开 Swagger 并确认成功

```powershell
docker compose ps
$address = docker compose port api 8000
if ($LASTEXITCODE -ne 0 -or -not $address) { throw 'API 尚未启动。请先完成第 4 步。' }
$apiUrl = "http://$address"
$healthOk = $false
for ($attempt = 0; $attempt -lt 10; $attempt++) {
    $health = curl.exe -fsS --max-time 2 "$apiUrl/health"
    if ($LASTEXITCODE -eq 0) {
        $result = $health | ConvertFrom-Json
        if ($result.status -eq 'ok' -and $result.neo4j -eq 'connected') {
            $healthOk = $true
            break
        }
    }
    Start-Sleep -Seconds 1
}
if (-not $healthOk) { throw '健康检查未通过。请检查第 4 步和文末报错表。' }
$health
Write-Output "Swagger 地址 $apiUrl/docs"
Start-Process "$apiUrl/docs"
```

两个服务显示 `healthy`，JSON 中出现 `"status":"ok"` 和 `"neo4j":"connected"`，浏览器成功打开 Swagger，即可停止计时。展开 `GET /health` 或 `GET /version`，在各自的 **Responses** 中查看实时结果。`ts` 每次刷新都会更新，时区为 `+08:00`。

## 试装结束后

关闭服务并保留数据时执行 `docker compose stop`。下次打开 PowerShell，从第 1 步顺着执行即可复用原试装目录。需要导入正式演示数据时，服务启动后执行下面这条命令。成功后终端会打印 `项目节点 33，项目关系 28`。

```powershell
docker compose exec api python /app/deploy/init_data.py
```

## 卡住时看这里

| 屏幕上的提示 | 照做 | 已发生的情况 |
| --- | --- | --- |
| `port is already allocated` | 执行 `docker ps --format '{{.Names}} {{.Ports}}'`，找到占用端口的容器。可以停止自己之前开的服务，或用 `notepad .env` 把冲突的 `API_PORT`、`NEO4J_HTTP_PORT` 或 `NEO4J_BOLT_PORT` 那一行的值改为 `0`，让 Docker 分配端口。保存后重做第 4、5 步。 | 曾遇到默认端口 8000 被占用。 |
| `exit 137` 或 Docker 内存不足 | 打开 Docker Desktop 确认进程仍在运行。执行 `docker inspect (docker compose ps -aq neo4j) --format '{{.State.OOMKilled}}'`。若为 `true`，用 `notepad (Join-Path $HOME '.wslconfig')` 打开配置，在 `[wsl2]` 下将 `memory` 设为 `6GB` 或更高。保存工作后执行 `wsl --shutdown`，重新打开 Docker Desktop，再做第 4 步。 | 排查方法。 |
| `chown … Read-only file system` | 执行 `docker compose logs --tail 20 neo4j`。如果错误指向 Neo4j 自带的 `import` 目录，请向组长取带 `/seed:ro` 挂载的交付版本，再做第 4 步。 | 曾因种子目录挂载到镜像自带的 `import` 目录而失败，交付配置已改用 `/seed`。 |
| `failed to fetch oauth token`、`failed to pull image` | 在 Docker Desktop 检查代理能否联网。分别执行 `docker pull python:3.11-slim` 和 `docker pull neo4j:5.26-community`，两条都成功后重做第 4 步。 | 曾遇到 Python 基础镜像鉴权连接被重置，预拉后构建成功。 |
| Neo4j 一直 `Waiting`，日志提示 `authentication failure` | 执行 `docker compose logs --tail 30 neo4j`。复用旧卷时，请恢复该数据卷首次初始化所用的 `.env`。原密码丢失且需要保留库时，请交给原库管理员处理。 | 曾因嵌套克隆生成新 `.env`、同时复用同名 Compose 数据卷而认证失败。 |

## 数据卷、备份与清库

Neo4j 数据存放在 Docker Desktop 管理的 `<COMPOSE_PROJECT_NAME>_neo4j_data` 卷，容器内路径为 `/data`。备份时，在项目目录执行下列命令。归档会出现在当前目录，文件名包含时间。备份完成后会重新启动服务。

```powershell
$dbContainer = docker compose ps -aq neo4j
if ($LASTEXITCODE -ne 0 -or -not $dbContainer) { throw '请先完成第 4 步以创建容器。' }
$backupName = 'neo4j_data_' + (Get-Date -Format 'yyyyMMdd_HHmmss') + '.tar.gz'
docker compose stop api neo4j
if ($LASTEXITCODE -ne 0) { throw '停库失败，未开始备份。' }
docker run --rm --volumes-from "${dbContainer}:ro" --mount "type=bind,source=$($PWD.Path),target=/backup" python:3.11-slim tar -czf "/backup/$backupName" -C /data .
if ($LASTEXITCODE -ne 0) { throw '备份失败。先重做第 4 步恢复服务，再排查备份错误。' }
Get-Item -LiteralPath $backupName
docker compose up -d --wait
```

下面的命令会**删除本次试装项目的整个 Neo4j 数据卷**。仅在确认已备份、且当前试装库允许清空时执行。重建后会导入正式演示数据。

```powershell
docker compose down -v
if ($LASTEXITCODE -ne 0) { throw '清库失败。' }
docker compose up -d --wait
if ($LASTEXITCODE -ne 0) { throw '启动失败，请先查看报错表。' }
docker compose exec api python /app/deploy/init_data.py
```

## 运行截图与组长验收

1. [Swagger 页面](week1_acceptance/deploy_step1_20261127.png)
2. [Neo4j 已连接](week1_acceptance/deploy_step2_20261127.png)
3. [停库时 API 仍可访问](week1_acceptance/deploy_step3_20261127.png)
4. [Neo4j 恢复连接](week1_acceptance/deploy_step4_20261127.png)

2026-11-28 本机在独立目录按五步从零复跑。默认端口已被占用，脚本自动分配了可用端口。镜像已缓存，从克隆到 Swagger 可访问用时 23.7 秒，另验证了数据卷备份和清库后重新灌数。

非 E 成员从第 1 步开始计时，第 5 步成功后填写，由组长核验是否在 30 分钟内完成。

| 试装人 | 日期和耗时 | 两服务状态 | Swagger 与 `/health` 结果 | 本人签认 |
| --- | --- | --- | --- | --- |
| 待填写 | 待填写 | 待填写 | 待填写 | 待填写 |
