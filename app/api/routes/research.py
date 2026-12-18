from typing import Any , List
from fastapi import APIRouter , Request , Depends , HTTPException , Query , Path
import logging
from app.schemas.research import ResearchRequest, ResearchResponse , ResearchHistoryResponse ,ResearchDetailResponse
from app.services.research import run_research , stream_research
from app.api.dependencies import get_research_agent
from app.core.rate_limiter import limiter
from app.services.research import save_research , fetch_research_history , fetch_research_by_id , delete_research_
from app.db.database import get_db
from sqlalchemy.orm import Session
from app.core.exceptions import EmptyResearchAnswerError
from fastapi.responses import StreamingResponse



router = APIRouter(prefix="/api/v1/research", tags=["Research"])


logger = logging.getLogger(__name__)



@router.post("/stream")
@limiter.limit("2/minute")
def research_stream(
    request: Request,
    payload: ResearchRequest,
    db: Session = Depends(get_db),
    agent: Any = Depends(get_research_agent)
):
    return StreamingResponse(
        stream_research(
            query=payload.query,
            agent=agent,
            db=db
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )




@router.get("/history" , response_model=List[ResearchHistoryResponse])
def get_history(
    db: Session = Depends(get_db),
    limit : int = Query(default=10 , ge=1 , le=100),
    offset : int = Query(default=0 , ge=0)
    ):
    try:
        records = fetch_research_history(db , limit , offset)
        return records
    except Exception:
        logger.exception("Failed to fetch research history")
        raise HTTPException(
            status_code=500,
            detail="Failed to fetch research history."
        )


@router.get("/detail/{research_id}" , response_model=ResearchDetailResponse)
def get_research_detail(  research_id : int = Path(gt=0) , db : Session = Depends(get_db)):
    
        record = fetch_research_by_id(db , research_id)
        if record is None:
            raise HTTPException(
                status_code=404,
                detail="Research not found."
            )
        return record



@router.delete("/{research_id}")
def delete_research( research_id : int = Path(gt=0),
    db :Session = Depends(get_db)
):
    record = delete_research_(db , research_id)

    if not record:
        raise HTTPException(
            status_code=404,
            detail="Research not found."
        )
    return {"message": "Research deleted successfully."}

