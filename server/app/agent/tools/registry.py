from langchain_core.tools import BaseTool

from app.agent.tools.student import get_student_profile, search_students
from app.agent.tools.web_search import university_web_search
from app.agent.tools.retriever import search_knowledge_base
from app.agent.tools.db_search import DATABASE_TOOLS

ALL_AGENT_TOOLS: list[BaseTool] = [
    search_students,
    get_student_profile,
    university_web_search,
    search_knowledge_base,
    *DATABASE_TOOLS,
]


def get_tool_by_name(name: str) -> BaseTool | None:
    return next((tool for tool in ALL_AGENT_TOOLS if tool.name == name), None)