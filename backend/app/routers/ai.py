import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.ai_agents import AGENTS, get_agent, route_query
from app.security import Principal, require_scope
from app.settings import settings

router = APIRouter(prefix="/ai", tags=["AI HUB"])


class AIAskRequest(BaseModel):
    query: str = Field(min_length=1, max_length=10000)
    agent_id: str = Field(default="auto", max_length=40)
    language: str = Field(default="mn", pattern=r"^(mn|en)$")
    confirm_no_sensitive_data: bool = False


class AIAgentRead(BaseModel):
    id: str
    name: str
    specialty: str


class AIAskResponse(BaseModel):
    agent_id: str
    agent_name: str
    answer: str
    notice: str


@router.get("/agents", response_model=list[AIAgentRead])
def list_ai_agents(
    _principal: Principal = Depends(require_scope("ai:use")),
) -> list[AIAgentRead]:
    return [
        AIAgentRead(id=agent.id, name=agent.name, specialty=agent.specialty)
        for agent in AGENTS
    ]


@router.post("/ask", response_model=AIAskResponse)
async def ask_ai_team(
    payload: AIAskRequest,
    _principal: Principal = Depends(require_scope("ai:use")),
) -> AIAskResponse:
    if not payload.confirm_no_sensitive_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "External AI руу зөвхөн нууц бус мэдээлэл илгээнэ. "
                "confirm_no_sensitive_data=true гэж баталгаажуулна уу."
            ),
        )

    agent_id = route_query(payload.query) if payload.agent_id == "auto" else payload.agent_id
    agent = get_agent(agent_id)
    if agent is None:
        raise HTTPException(status_code=422, detail="Unknown AI agent")

    if not settings.ai_api_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI provider is not configured. Set AI_API_KEY privately in the server environment.",
        )

    language_instruction = (
        "Хариултыг монгол хэлээр өг." if payload.language == "mn"
        else "Respond in English."
    )
    system_prompt = (
        agent.system_prompt
        + "\n\n"
        + language_instruction
        + "\nDo not claim to have searched the web or verified current law unless sources were actually supplied. "
        + "Separate verified facts, assumptions, and recommendations. "
        + "Never request passwords, access tokens, or real member personal data."
    )

    base_url = settings.ai_api_base_url.rstrip("/")
    request_body = {
        "model": settings.ai_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": payload.query},
        ],
        "temperature": 0.2,
        # Bound provider output to keep response size and usage predictable.
        "max_tokens": 1500,
    }
    headers = {
        "Authorization": f"Bearer {settings.ai_api_key}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                json=request_body,
                headers=headers,
            )
            response.raise_for_status()
            result = response.json()
            answer = result["choices"][0]["message"]["content"]
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError("Empty AI response")
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError, AttributeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI provider request failed. Check server configuration and provider availability.",
        ) from exc

    return AIAskResponse(
        agent_id=agent.id,
        agent_name=agent.name,
        answer=answer.strip(),
        notice=(
            "AI-ийн хариулт нь зөвлөмжийн шинжтэй. Хууль, хөдөлмөр, санхүү, "
            "гишүүний эрхтэй холбоотой шийдвэрийг эрх бүхий хүн шалгаж батална."
        ),
    )
