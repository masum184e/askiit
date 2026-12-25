from langchain_core.tools import BaseTool

from app.agent.tools.student import get_student_profile, search_students

ALL_AGENT_TOOLS: list[BaseTool] = [
    search_students,
    get_student_profile,
]


def get_tool_by_name(name: str) -> BaseTool | None:
    return next((tool for tool in ALL_AGENT_TOOLS if tool.name == name), None)