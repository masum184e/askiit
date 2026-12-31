
from langchain_core.tools import tool

from app.agent.rag.retriever import Retriever

# Initialize retriever once
retriever = Retriever()

@tool
def search_knowledge_base(query: str) -> str:
    """
    Search the university's academic knowledge base for information
    related to academic programs, syllabuses, and course structures.

    Use this tool when users ask about:

    - Academic syllabuses and syllabus requirements.
    - Course curricula and curriculum structures.
    - Term-wise or semester-wise course distribution.
    - Course codes, titles, and descriptions.
    - Course credit hours and total program credits.
    - Core, elective, optional, and prerequisite courses.
    - Program structures and degree requirements.
    - Academic regulations related to courses and credits.
    - Course offerings across different terms or semesters.
    - Graduation requirements and credit completion.

    Use this tool to retrieve information from the university's
    indexed academic documents.

    Args:
        query: A natural-language question about academic syllabuses,
               curricula, courses, terms, semesters, or credit requirements.

    Returns:
        Relevant academic document contents with retrieval relevance scores.
    """

    results = retriever.retrieve(query=query)

    if not results:
        return "No relevant documents found in the knowledge base."

    formatted_results = []

    for i, (doc, score) in enumerate(results, start=1):

        formatted_results.append(
                # {
                    doc.page_content
            #         }
            # f"""
            #     Document {i}
            #     Relevance Score: {score:.4f}

            #     Content:

            #     Metadata:
            #     {doc.metadata}
            #     """
        )

    return "\n\n".join(formatted_results)
