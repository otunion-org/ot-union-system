from fastapi import APIRouter, Depends, HTTPException
from openai import AsyncOpenAI
from pydantic import BaseModel, Field

from app.security import Principal, require_scope
from app.settings import settings

router = APIRouter(prefix="/ai", tags=["ai-assistant"])

class AIRequest(BaseModel):
    assistant: str = Field(min_length=2, max_length=80)
    task: str = Field(min_length=3, max_length=12000)
    context: str = Field(default="", max_length=12000)

class AIResponse(BaseModel):
    assistant: str
    answer: str
    model: str

@router.get("/status")
def ai_status(principal: Principal = Depends(require_scope("ai:use"))):
    return {"configured": bool(settings.ai_api_key), "provider": "openai-compatible",
            "model": settings.ai_model if settings.ai_api_key else None}

@router.post("/chat", response_model=AIResponse)
async def ai_chat(payload: AIRequest, principal: Principal = Depends(require_scope("ai:use"))):
    if not settings.ai_api_key:
        raise HTTPException(status_code=503, detail="AI_API_KEY тохируулаагүй байна.")
    client = AsyncOpenAI(api_key=settings.ai_api_key, base_url=settings.ai_base_url or None,
                         timeout=45.0, max_retries=1)
    system = ("Та OT UNION-ийн мэргэжлийн туслах. Монгол хэлээр хариул. "
              "Баримтаар батлагдаагүй зүйл бүү зохио. Хуулийн асуудалд эх сурвалж, "
              "хүчин төгөлдөр огноог ялгаж, эргэлзээтэйг тодорхой тэмдэглэ. "
              "Хувийн болон нууц мэдээллийг шаардлагагүйгээр давтаж бүү гарга.")
    try:
        response = await client.chat.completions.create(
            model=settings.ai_model,
            messages=[{"role":"system","content":system},
                      {"role":"user","content":f"Туслахын төрөл: {payload.assistant}\n\nДаалгавар:\n{payload.task}\n\nНэмэлт нөхцөл:\n{payload.context}"}],
            temperature=0.2)
        return AIResponse(assistant=payload.assistant,
                          answer=response.choices[0].message.content or "",
                          model=settings.ai_model)
    except Exception as exc:
        raise HTTPException(status_code=502, detail="AI үйлчилгээний хүсэлт амжилтгүй. Тохиргоог шалгана уу.") from exc
