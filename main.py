from fastapi import FastAPI, File, UploadFile, Form, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date
from database import get_db, init_db
from services import InspectionService
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # 生产环境建议指定具体域名
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    await init_db()

@app.post("/inspect/")
async def handle_inspection(
    inspection_date: date = Form(...),
    team_id: int = Form(...),
    area_id: int = Form(...),
    shift: str = Form(...),
    photo: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    result = await InspectionService.create_record(
        db, inspection_date, team_id, area_id, shift, photo
    )

    if result["success"]:
        return {"code": 200, "message": "提交成功", "data": {"id": result["id"]}}
    
    return {"code": 500, "message": f"错误: {result['error']}"}


app.mount("/static", StaticFiles(directory="static"), name="static")

# 2. 添加一个路由，直接返回 index.html 页面
@app.get("/")
async def read_index():
    return FileResponse('static/index.html')