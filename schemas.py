from pydantic import BaseModel
from typing import Optional, Any

# 统一的响应格式
class ResponseModel(BaseModel) :
    code: int           # 200 为成功，其他为错误码
    message: str        # 提示信息
    data: Optional[Any] = None  # 成功时返回的数据，如 ID 等