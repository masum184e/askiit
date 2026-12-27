
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchResults

search = DuckDuckGoSearchResults(output_format="list")

ALLOWED_DOMAINS = [
    "https://www.nstu.edu.bd/",
    "https://nstu.edu.bd/departments/IIT",
]


@tool
async def university_web_search(query: str) -> str:
    """
    Search only the approved university websites.

    Use this tool when university information is not
    available or incomplete in the knowledge base.
    """

    try:
        domain_query = " OR ".join(
            f"site:{domain}" for domain in ALLOWED_DOMAINS
        )

        restricted_query = f"{query} ({domain_query})"

        results = await search.ainvoke(restricted_query)

        if not results:
            return "No information found on approved websites."

        return str(results)

    except Exception as e:
        return f"Web search failed: {str(e)}"
