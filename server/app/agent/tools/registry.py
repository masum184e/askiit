from langchain_core.tools import BaseTool
from app.agent.tools.achievement_tools import get_achievement_details, search_achievements
from app.agent.tools.cf_tools import get_codeforces_profile, get_upcoming_cf_contests
from app.agent.tools.spl_tools import get_spl_details, search_spl_projects
from app.agent.tools.student_tools import get_student_profile, search_students
from app.agent.tools.syllabus_rag import search_bsse_syllabus

ALL_AGENT_TOOLS: list[BaseTool] = [
    search_students,
    get_student_profile,
    search_spl_projects,
    get_spl_details,
    search_achievements,
    get_achievement_details,
    get_codeforces_profile,
    get_upcoming_cf_contests,
    search_bsse_syllabus,
]


def get_tool_by_name(name: str) -> BaseTool | None:
    return next((tool for tool in ALL_AGENT_TOOLS if tool.name == name), None)