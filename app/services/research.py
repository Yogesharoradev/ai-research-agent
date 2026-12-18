
import json

from sqlalchemy.exc import SQLAlchemyError

from app.models.research_model import ResearchModel
from app.models.source import SourceModel

from app.core.exceptions import (
    ResearchDatabaseError,
    AIProviderError
)

from app.repositories.research_repo import (
    add_research,
    get_all_research,
    delete_research,
    get_research_by_id
)


# =========================================
# STREAM RESEARCH (SSE)
# =========================================

def stream_research(query: str, agent, db):
    answer = ""
    sources = []
    seen_urls = set()

    def extract_text(content):
        if isinstance(content, str):
            return content

        extracted = ""

        if isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    extracted += block.get("text", "")

        return extracted

    def collect_sources(messages):
        for message in messages:

            if getattr(message, "name", None) != "tavily_search":
                continue

            try:
                observation = json.loads(message.content)
            except (json.JSONDecodeError, TypeError):
                continue

            for result in observation.get("results", []):

                url = result.get("url")

                if not url or url in seen_urls:
                    continue

                seen_urls.add(url)

                sources.append({
                    "title": result.get("title") or "Untitled",
                    "url": url,
                    "content": result.get("content") or ""
                })

    try:
        # Stream model and tool updates from the existing agent.
        for chunk in agent.stream(
            {"messages": [{"role": "user", "content": query}]}
        ):

            if not isinstance(chunk, dict):
                continue

            # Collect Tavily search results.
            tool_data = chunk.get("tools", {})

            if isinstance(tool_data, dict):
                tool_messages = tool_data.get("messages", [])
                collect_sources(tool_messages)

            # Extract AI model response.
            model_data = chunk.get("model", {})

            if not isinstance(model_data, dict):
                continue

            model_messages = model_data.get("messages", [])

            for message in model_messages:

                token = extract_text(
                    getattr(message, "content", "")
                )

                if not token:
                    continue

                answer += token

                # Send each answer chunk to frontend.
                yield (
                    "event: token\n"
                    f"data: {json.dumps(token, ensure_ascii=False)}\n\n"
                )

        # Ensure answer is not empty.
        if not answer.strip():
            yield (
                "event: error\n"
                f"data: {json.dumps({'message': 'AI returned an empty research answer'})}\n\n"
            )
            return

        # Save research and sources in database.
        saved_research = save_research(
            db=db,
            query=query,
            answer=answer,
            sources=sources
        )

        # Send sources after answer generation.
        yield (
            "event: sources\n"
            f"data: {json.dumps(sources, ensure_ascii=False)}\n\n"
        )

        # Tell frontend that research is completed.
        yield (
            "event: done\n"
            f"data: {json.dumps({'research_id': saved_research.id})}\n\n"
        )

    except AIProviderError as exc:
        db.rollback()

        yield (
            "event: error\n"
            f"data: {json.dumps({'message': str(exc)})}\n\n"
        )

    except ResearchDatabaseError as exc:
        db.rollback()

        yield (
            "event: error\n"
            f"data: {json.dumps({'message': str(exc)})}\n\n"
        )

    except Exception as exc:
        db.rollback()

        yield (
            "event: error\n"
            f"data: {json.dumps({'message': 'Research failed. Please try again.'})}\n\n"
        )


# =========================================
# NORMAL RESEARCH
# =========================================

def run_research(query: str, agent):
    try:
        result = agent.invoke({
            "messages": [
                {
                    "role": "user",
                    "content": query
                }
            ]
        })

    except Exception as exc:
        raise AIProviderError(
            "AI research provider failed"
        ) from exc

    messages = result["messages"]

    final_message = messages[-1]
    answer = ""

    if isinstance(final_message.content, str):
        answer = final_message.content

    elif isinstance(final_message.content, list):
        for block in final_message.content:
            if isinstance(block, dict) and block.get("type") == "text":
                answer += block.get("text", "")

    sources = []
    seen_urls = set()

    for message in messages:

        if getattr(message, "name", None) != "tavily_search":
            continue

        try:
            observation = json.loads(message.content)
        except (json.JSONDecodeError, TypeError):
            continue

        for result in observation.get("results", []):

            url = result.get("url")

            if not url or url in seen_urls:
                continue

            seen_urls.add(url)

            sources.append({
                "title": result.get("title") or "Untitled",
                "url": url,
                "content": result.get("content") or ""
            })

    return {
        "answer": answer,
        "sources": sources
    }


# =========================================
# SAVE RESEARCH
# =========================================

def save_research(db, query, answer, sources):
    try:
        source_objects = [
            SourceModel(
                title=source["title"],
                url=source["url"],
                content=source["content"]
            )
            for source in sources
        ]

        research = ResearchModel(
            query=query,
            answer=answer,
            sources=source_objects
        )

        saved_research = add_research(db, research)

        db.commit()
        db.refresh(saved_research)

        return saved_research

    except SQLAlchemyError as exc:
        db.rollback()

        raise ResearchDatabaseError(
            "Failed to save research"
        ) from exc


# =========================================
# FETCH RESEARCH HISTORY
# =========================================

def fetch_research_history(db, limit, offset):
    records = get_all_research(db, limit, offset)
    return records


# =========================================
# FETCH RESEARCH DETAIL
# =========================================

def fetch_research_by_id(db, research_id):
    record = get_research_by_id(db, research_id)
    return record


# =========================================
# DELETE RESEARCH
# =========================================

def delete_research_(db, research_id):
    try:
        record = delete_research(db, research_id)

        if not record:
            return False

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise
