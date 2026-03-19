import os
import asyncio
from datetime import date
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import UploadFile

# 关键修复：导入 AsyncSessionLocal 而不是 SessionLocal
from database import Inspection, AsyncSessionLocal 
from AI import check_mine_compliance 

UPLOAD_DIR = "static/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 定义异步队列，存放 (记录ID, 图片路径)
image_queue = asyncio.Queue()

class InspectionService:
    @staticmethod
    async def create_record(
        db: AsyncSession,
        inspection_date: date,
        team_id: int,
        area_id: int,
        shift: str,
        photo: UploadFile
    ):
        try:
            # 1. 保存物理文件
            content = await photo.read()
            file_name = f"{team_id}_{date.today().isoformat()}_{photo.filename}"
            file_path = os.path.join(UPLOAD_DIR, file_name)
            with open(file_path, "wb") as buffer:
                buffer.write(content)

            # 2. 写入数据库，is_safe 默认为 None (待审核)
            new_inspection = Inspection(
                inspection_date=inspection_date,
                team_id=team_id,
                area_id=area_id,
                shift=shift,
                photo_path=file_path,
                is_safe=None 
            )
            db.add(new_inspection)
            await db.commit()
            await db.refresh(new_inspection)

            # 3. 秒回前端，并把任务丢给后台
            await image_queue.put((new_inspection.id, file_path))
            
            return {
                "success": True, 
                "id": new_inspection.id, 
                "message": "已提交，AI 正在后台计算..." 
            }
            
        except Exception as e:
            await db.rollback()
            return {"success": False, "error": f"提交错误: {str(e)}"}

    @staticmethod
    async def start_worker():
        print("Worker: 后台 AI 审核引擎已启动...")
        while True:
            record_id, file_path = await image_queue.get()
            try:
                # 1. 运行 AI 函数
                loop = asyncio.get_event_loop()
                # 此时 result 是一个字典: {"is_safe": bool, "reason": str}
                result = await loop.run_in_executor(None, check_mine_compliance, file_path)
                
                is_safe_val = result.get("is_safe", False)
                reason_val = result.get("reason", "无分析结果")

                # 2. 异步写入数据库
                async with AsyncSessionLocal() as db_session:
                    stmt = (
                        update(Inspection)
                        .where(Inspection.id == record_id)
                        .values(
                            is_safe=is_safe_val,
                            ai_result=reason_val  # 对应上面新增的字段名
                        )
                    )
                    await db_session.execute(stmt)
                    await db_session.commit()
                
                print(f"Worker: 记录 {record_id} 审核入库成功。结果: {is_safe_val}")

            except Exception as e:
                print(f"Worker 执行异常: {e}")
            finally:
                image_queue.task_done()