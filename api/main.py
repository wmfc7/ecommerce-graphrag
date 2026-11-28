"""电商售后服务及数据库健康探测。"""
import argparse
import asyncio
import os
import uuid
from contextlib import asynccontextmanager, suppress
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.openapi.docs import get_swagger_ui_html, get_swagger_ui_oauth2_redirect_html
from fastapi.responses import HTMLResponse
from neo4j import AsyncGraphDatabase
from neo4j.exceptions import DriverError, Neo4jError
from pydantic import BaseModel, Field


# ==============================
# 1. 创建 FastAPI 应用
# ==============================

VERSION = "0.1.0"
HEALTH_TIMEZONE = timezone(timedelta(hours=8))


async def monitor_database(app, driver):
    while True:
        try:
            await asyncio.wait_for(driver.verify_connectivity(), timeout=2)
            app.state.connected = True
        except (ValueError, OSError, DriverError, Neo4jError):
            app.state.connected = False
        await asyncio.sleep(0.25)


@asynccontextmanager
async def lifespan(app):
    app.state.connected = False
    async with AsyncGraphDatabase.driver(
        os.getenv("NEO4J_URI", "bolt://localhost:7687"),
        auth=(os.getenv("NEO4J_USER", "neo4j"), os.getenv("NEO4J_PASSWORD", "")),
        connection_timeout=2,
        connection_acquisition_timeout=2,
        liveness_check_timeout=0,
    ) as driver:
        task = asyncio.create_task(monitor_database(app, driver))
        try:
            yield
        finally:
            task.cancel()
            with suppress(asyncio.CancelledError):
                await task


app = FastAPI(
    lifespan=lifespan,
    docs_url=None,
    title="多模态电商售后 GraphRAG 智能体",
    description="电商售后智能体统一服务接口",
    version=VERSION,
    swagger_ui_parameters={"displayRequestDuration": True},
)


LIVE_RESPONSES = Path(__file__).with_name("docs_live.html").read_text(encoding="utf-8")


@app.get("/docs", include_in_schema=False)
async def swagger_docs(request: Request) -> HTMLResponse:
    root = request.scope.get("root_path", "").rstrip("/")
    swagger = get_swagger_ui_html(
        openapi_url=f"{root}{app.openapi_url}",
        title=f"{app.title} - Swagger UI",
        oauth2_redirect_url=f"{root}{app.swagger_ui_oauth2_redirect_url}",
        swagger_ui_parameters=app.swagger_ui_parameters,
    )
    html = swagger.body.decode("utf-8").replace("</body>", f"{LIVE_RESPONSES}\n</body>", 1)
    return HTMLResponse(html)


@app.get("/docs/oauth2-redirect", include_in_schema=False)
async def swagger_oauth2_redirect() -> HTMLResponse:
    return get_swagger_ui_oauth2_redirect_html()


# ==============================
# 2. 配置图片保存目录
# ==============================

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", BASE_DIR / "data" / "uploads"))

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# 允许上传的图片格式
ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp"
}

# 最大图片大小：10MB
MAX_IMAGE_SIZE = 10 * 1024 * 1024


# ==============================
# 3. 首页接口
# ==============================

@app.get("/")
def home():
    return {
        "message": "GraphRAG 项目 API 已启动",
        "version": VERSION
    }


# ==============================
# 4. 健康检查接口
# ==============================

class VersionResponse(BaseModel):
    version: str = Field(description="API 版本")


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"] = Field(description="服务健康状态")
    neo4j: Literal["connected", "disconnected"] = Field(description="最近一次 Neo4j 探测结果")
    version: str = Field(description="API 版本")
    ts: datetime = Field(description="响应时间，使用 UTC+08:00 的 ISO 8601 格式")


@app.get(
    "/health",
    summary="服务健康检查",
    response_description="Neo4j 正常和断开时均返回 HTTP 200",
)
async def health() -> HealthResponse:
    connected = app.state.connected
    return HealthResponse(
        status="ok" if connected else "degraded",
        neo4j="connected" if connected else "disconnected",
        version=VERSION,
        ts=datetime.now(HEALTH_TIMEZONE),
    )


# ==============================
# 5. 核心售后接口
# ==============================

@app.get("/version", summary="查询 API 版本")
async def version() -> VersionResponse:
    return VersionResponse(version=VERSION)


@app.post("/chat")
async def chat(
    query: str = Form(...),
    order_no: str = Form(...),
    image: UploadFile = File(...)
):

    # 生成唯一任务 ID
    trace_id = uuid.uuid4().hex

    # 检查文字
    if not query.strip():
        raise HTTPException(
            status_code=400,
            detail="用户问题不能为空"
        )

    # 检查订单号
    if not order_no.strip():
        raise HTTPException(
            status_code=400,
            detail="订单号不能为空"
        )

    # 检查图片类型
    if image.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail="仅支持 JPG、PNG、WEBP 格式图片"
        )

    # 读取图片
    image_bytes = await image.read(MAX_IMAGE_SIZE + 1)

    # 检查图片大小
    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="图片不能超过 10MB"
        )

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail="上传的图片不能为空"
        )

    # 生成安全的图片文件名
    extension = ALLOWED_TYPES[image.content_type]

    filename = f"{trace_id}{extension}"

    # 保存图片
    image_path = UPLOAD_DIR / filename

    image_path.write_bytes(image_bytes)

    # 返回相对路径
    relative_path = f"data/uploads/{filename}"

    # ==============================
    # 暂时使用占位结果
    # 后续接入 LangGraph
    # ==============================

    return {
        "trace_id": trace_id,

        "status": "accepted",

        "message": (
            "请求和图片已成功接收。"
            "当前处于接口联调阶段，"
            "尚未接入真实视觉模型和 LangGraph。"
        ),

        "input": {
            "query": query,
            "order_no": order_no,
            "image_path": relative_path
        },

        # 暂时不生成真实裁决结论
        "decision": None,

        "basis": [],

        # 预留五个节点的执行轨迹
        "reasoning_chain": [
            {
                "node": "图片理解",
                "status": "pending"
            },
            {
                "node": "意图路由",
                "status": "pending"
            },
            {
                "node": "图谱检索",
                "status": "pending"
            },
            {
                "node": "订单查询",
                "status": "pending"
            },
            {
                "node": "裁决",
                "status": "pending"
            }
        ]
    }

if __name__ == "__main__":
    import uvicorn

    parser = argparse.ArgumentParser(description="启动售后 API 服务")
    parser.add_argument("--port", type=int, default=8000, help="监听端口")
    uvicorn.run(app, port=parser.parse_args().port)
