from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit

from app.agent.llm import LLM
from app.db.session import get_sync_db

# Initialize toolkit
llm = LLM().get_model()

toolkit = SQLDatabaseToolkit(
    db=get_sync_db,
    llm=llm,
)

DATABASE_TOOLS = toolkit.get_tools()