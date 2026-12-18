ResearchAI — AI-Powered Research Assistant
ResearchAI is an AI-powered research assistant that takes a topic, searches the web for relevant information, generates a structured answer, and saves the research with its sources so it can be revisited later.

The application uses a FastAPI backend, a Streamlit frontend, a LangChain-powered research agent, Tavily web search, and PostgreSQL for persistent research history.
Features

- AI-powered research: Enter a topic and receive an AI-generated research response.
- Web search: Uses Tavily to discover relevant web sources.
- Streaming responses: The research endpoint streams answer chunks to the Streamlit interface using Server-Sent Events (SSE).
- Source collection: Captures source titles, URLs, and available content from search results.
- Research history: Stores completed research in PostgreSQL.
- Research library: Browse previous research, open saved answers, and delete records.
- API validation and error handling: Uses FastAPI request/response schemas and application-level exception handling.
- Rate limiting: The research endpoint is rate-limited to help control usage.
  Tech Stack
  Layer Technology
  Backend API Python, FastAPI
  AI orchestration LangChain
  Language model Google Gemini
  Web search Tavily
  Database PostgreSQL
  ORM SQLAlchemy
  Frontend Streamlit
  Streaming Server-Sent Events (SSE)
  Application Flow

1. A user submits a research topic from the Streamlit frontend.
2. Streamlit sends the request to the FastAPI streaming endpoint.
3. The research agent uses the language model and Tavily search tool to investigate the topic.
4. Answer chunks are sent to the frontend as SSE token events.
5. Search results are collected as research sources.
6. The completed answer and sources are saved in PostgreSQL.
7. The backend sends sources and done events to the frontend.
8. The saved research can be viewed later from the Research Library.
   Project Structure
   ai-research-assistant/
   │
   ├── app/
   │ ├── agents/
   │ │ ├── llm.py
   │ │ ├── prompts.py
   │ │ └── research.py
   │ │
   │ ├── api/
   │ │ ├── dependencies.py
   │ │ └── routes/
   │ │ └── research.py
   │ │
   │ ├── core/
   │ │ ├── config.py
   │ │ ├── exceptions.py
   │ │ └── rate_limiter.py
   │ │
   │ ├── db/
   │ │ └── database.py
   │ │
   │ ├── models/
   │ │ ├── research_model.py
   │ │ └── source.py
   │ │
   │ ├── repositories/
   │ │ └── research_repo.py
   │ │
   │ ├── schemas/
   │ │ └── research.py
   │ │
   │ ├── services/
   │ │ └── research.py
   │ │
   │ └── main.py
   │
   ├── frontend.py
   ├── requirements.txt
   ├── .env.example
   ├── .gitignore
   └── README.md
   The tree shows the main application areas. Keep it aligned with the actual files in your repository if your local structure differs.

Prerequisites
Before running the project, make sure you have:

- Python 3.10 or newer
- PostgreSQL
- A Google Gemini API key
- A Tavily API key
  Local Setup

1. Clone the repository
   git clone <YOUR_GITHUB_REPOSITORY_URL>
   cd ai-research-assistant
2. Create and activate a virtual environment
   Windows — Git Bash
   python -m venv .venv
   source .venv/Scripts/activate
   If activation does not work in your shell, you can use the environment's Python executable directly:
   ./.venv/Scripts/python.exe -m pip install -r requirements.txt
   macOS / Linux
   python3 -m venv .venv
   source .venv/bin/activate
3. Install dependencies
   python -m pip install -r requirements.txt
4. Configure environment variables
   Create a .env file in the project root. Use .env.example as a reference.
   DATABASE_URL=postgresql://USERNAME:PASSWORD@localhost:5432/ai_research_db
   GOOGLE_API_KEY=your_google_gemini_api_key
   TAVILY_API_KEY=your_tavily_api_key
   Use your own credentials. Never commit .env or publish API keys.
   The variable names in .env must match the names read by your application's settings/configuration code. If your config.py uses different names, update this example to match it.

5. Create the PostgreSQL database
   Create a PostgreSQL database named ai_research_db, or change DATABASE_URL to point to a database you have created.

For example, from psql:
CREATE DATABASE ai_research_db; 6. Start the FastAPI backend
python -m uvicorn app.main:app --reload
The API should be available at:

- API: http://127.0.0.1:8000
- Swagger documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

7. Start the Streamlit frontend
   Open a second terminal in the project directory, activate the same virtual environment, and run:
   python -m streamlit run frontend.py
   Streamlit will print the local URL in the terminal (usually http://localhost:8501).
   API Endpoints
   The current API routes are:
   Method Endpoint Purpose
   GET /health Backend health check
   POST /api/v1/research/ Run a standard research request
   POST /api/v1/research/stream Stream a research response using SSE
   GET /api/v1/research/history Get saved research history
   GET /api/v1/research/detail/{research_id} Get a saved research record
   DELETE /api/v1/research/{research_id} Delete a saved research record
   Streaming request
   POST /api/v1/research/stream

Request body:
{
"query": "How are AI agents changing software development?"
}
The streaming endpoint returns Server-Sent Events. The frontend handles these event types:
Event Data
token A JSON-encoded text chunk
sources A JSON array of collected source objects
done A JSON object containing the saved research_id
error A JSON object containing an error message
Example event format:
event: token
data: "The topic is..."

event: sources
data: [{"title":"Example source","url":"https://example.com","content":"..."}]

event: done
data: {"research_id": 1}
The exact response schemas and validation rules are defined in the FastAPI application.
Security Notes

- Keep API keys and database credentials in .env.
- Do not commit .env, virtual environments, cache folders, or local database files.
- Use environment variables for secrets in deployment platforms.
- Configure production CORS, trusted hosts, HTTPS, and database access rules before exposing the application publicly.
- Review rate limits and provider usage limits before allowing public traffic.
  Deployment
  The application has two separately runnable parts:

1. FastAPI backend — deploy the API and configure its environment variables and PostgreSQL connection.
2. Streamlit frontend — deploy the Streamlit app and configure its API base URL to point to the deployed backend.
   Before deployment:

- Use a managed PostgreSQL database or another persistent PostgreSQL instance.
- Set all required secrets in the deployment platform's environment-variable settings.
- Ensure the frontend's API_BASE_URL points to the public backend URL, not 127.0.0.1.
- Ensure the hosting platform supports long-lived streaming HTTP responses for the SSE endpoint.
- Test research generation, streaming, history retrieval, detail view, and deletion using the deployed URLs.
  Do not assume that a local database or local .env file is available in the deployment environment.
  Current Limitations
- Research quality depends on the configured language model and the web results returned by Tavily.
- Provider API usage may incur costs or be subject to rate limits.
- Streaming behavior depends on the model/agent implementation and hosting platform's support for streaming responses.
- The application is an educational/personal project and should be reviewed and hardened before production use.
  Future Improvements
  Potential next steps:
- User authentication and per-user research history
- More advanced source ranking and citation handling
- Background research jobs for long-running tasks
- Export research as PDF or Markdown
- Automated tests and CI
- Production logging, monitoring, and deployment automation
  Author
  Built as a hands-on project to explore backend engineering, AI agent workflows, web search integration, API design, streaming responses, and database-backed application development.
