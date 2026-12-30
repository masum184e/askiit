from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit

from app.agent.llm import LLM
from app.core.config import settings


llm = LLM().get_model()

db = SQLDatabase.from_uri(
    settings.DATABASE_URL,
)

toolkit = SQLDatabaseToolkit(
    db=db,
    llm=llm,
)

DATABASE_TOOLS = toolkit.get_tools()