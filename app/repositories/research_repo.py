from sqlalchemy import select
from sqlalchemy.orm import selectinload , load_only
from app.models.research_model import ResearchModel
from app.models.source import SourceModel

def add_research(db, research):
    db.add(research)
    db.flush()
    return research

def get_research_by_id(db, research_id):
    query = select(ResearchModel).options(selectinload(ResearchModel.sources)).where(ResearchModel.id == research_id)
    result = db.scalars(query).first()
    return result


def get_all_research(db, limit: int, offset: int):
    query = (
        select(ResearchModel)
        .options(
            load_only(
                ResearchModel.id,
                ResearchModel.query,
                ResearchModel.answer,
                ResearchModel.created_at
            ),
            selectinload(ResearchModel.sources).load_only(
                SourceModel.id,
                SourceModel.title,
                SourceModel.url
            )
        )
        .order_by(ResearchModel.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    result = db.scalars(query).all()
    return result
def delete_research(db, research_id):
    
    
    query = select(ResearchModel).where(ResearchModel.id == research_id)
    research = db.scalar(query)

    if research is None:
       return False
    
    db.delete(research)
    return True
    
