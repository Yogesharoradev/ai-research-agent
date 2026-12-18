import os 
from dotenv import load_dotenv
from langchain_tavily import TavilySearch
from langchain_google_genai import ChatGoogleGenerativeAI

from langchain_classic.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import PromptTemplate



env = load_dotenv()

openai_api_key = os.getenv("OPENAI_API_KEY")
tavily_api_key = os.getenv("TAVILY_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


searchTool  = TavilySearch(max_results=3)

llm  = ChatGoogleGenerativeAI( model="gemini-3.5-flash-lite", google_api_key=GOOGLE_API_KEY)

prompt = PromptTemplate.from_template("""
You are a helpful research assistant.

You have access to the following tools:
{tools}

Use this format:

Question: the input question
Thought: think about what to do
Action: the action to take, must be one of [{tool_names}]
Action Input: the input for the action
Observation: the result of the action
... (repeat Thought/Action/Action Input/Observation if needed)
Thought: I now know the final answer
Final Answer: the final answer to the original question and should be in english language

Begin!

Question: {input}
Thought: {agent_scratchpad}
""")
tools = [searchTool]

agent = create_react_agent(llm, tools=tools, prompt=prompt)

executor = AgentExecutor(agent=agent, tools=tools, verbose=True ,   handle_parsing_errors=True,
    max_iterations=5)

response = executor.invoke({
    "input": "What is the latest news about AI in 2026?"
})

print(response["output"])