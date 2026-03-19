import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from main import app
from database import Base, engine
import os

# 1. 异步数据库初始化固件
# 使用 pytest_asyncio.fixture 并指定 loop_scope (如果 pytest 版本非常新)
@pytest_asyncio.fixture(autouse=True, scope="function")
async def setup_db():
    # 测试前：创建所有表
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield
    
    # 测试后：清理（如果使用的是文件数据库，测试完可以不删，或者手动移除）
    # 如果想彻底隔离，可以在 database.py 里临时把 DATABASE_URL 改为 sqlite+aiosqlite:///:memory:

# 2. 测试用例：正常提交
@pytest.mark.asyncio
async def test_create_inspection_success():
    """测试正常提交巡检记录"""
    # 在最新版 httpx 中，推荐显式指定 transport
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 准备模拟图片文件
        file_content = b"fake-image-content"
        files = {
            "photo": ("test_img.jpg", file_content, "image/jpeg")
        }
        # 准备表单数据
        data = {
            "inspection_date": "2023-10-27",
            "team_id": "101",
            "area_id": "5",
            "shift": "早班"
        }
        
        response = await ac.post("/inspect/", data=data, files=files)
        
    assert response.status_code == 200
    assert response.json()["code"] == 200
    assert "data" in response.json()
    assert response.json()["message"] == "提交成功"

# 3. 测试用例：缺失字段
@pytest.mark.asyncio
async def test_create_inspection_missing_field():
    """测试缺失字段时的报错（FastAPI 自动校验）"""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 故意不传 team_id
        data = {
            "inspection_date": "2023-10-27",
            "area_id": "5",
            "shift": "早班"
        }
        response = await ac.post("/inspect/", data=data)
        
    # FastAPI 对于缺失字段默认返回 422 Unprocessable Entity
    assert response.status_code == 422

# 4. 测试用例：日期格式错误
@pytest.mark.asyncio
async def test_invalid_date_format():
    """测试日期格式错误"""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        data = {
            "inspection_date": "not-a-date",
            "team_id": "101",
            "area_id": "5",
            "shift": "早班"
        }
        response = await ac.post("/inspect/", data=data)
        
    assert response.status_code == 422