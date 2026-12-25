import asyncio
import selectors
import sys

from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.messages import AIMessage

from app.agent.llm import LLM
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.tools import ALL_AGENT_TOOLS

class ReactAgent:

    def __init__(self):

        # Initialize LLM
        self.llm = LLM()

        # Initialize conversation memory
        self.checkpointer = InMemorySaver()

        # Create agent
        self.agent = create_agent(
            model=self.llm.get_model(),
            tools=ALL_AGENT_TOOLS,
            system_prompt=SYSTEM_PROMPT,
            checkpointer=self.checkpointer,
        )

    async def chat(
        self,
        user_input: str,
        thread_id: str = "default",
    ) -> str:

        print(f"\nUser: {user_input}")

        # Conversation configuration
        config = {
            "configurable": {
                "thread_id": thread_id,
            }
        }

        # Asynchronous agent execution
        result = await self.agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": user_input,
                    }
                ]
            },
            config=config,
        )

        # Extract final response
        response = self._extract_text(
            result["messages"]
        )

        print(f"\nAssistant: {response}")

        return response

    @staticmethod
    def _extract_text(messages) -> str:

        for message in reversed(messages):

            if (
                isinstance(message, AIMessage)
                and not message.tool_calls
            ):

                content = message.content

                if isinstance(content, str):
                    return content

                if isinstance(content, list):

                    return "".join(
                        block["text"]
                        for block in content
                        if isinstance(block, dict)
                        and block.get("type") == "text"
                    )

        return "No response generated."

async def main():

    # Initialize agent
    agent = ReactAgent()

    # Unique conversation ID
    thread_id = "university_assistant_001"

    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        try:

            response = await agent.chat(
                user_input=user_input,
                thread_id=thread_id,
            )

        except Exception as e:

            print(f"\nError: {str(e)}")


if __name__ == "__main__":

    if sys.platform == "win32":

        with asyncio.Runner(
            loop_factory=lambda: asyncio.SelectorEventLoop(
                selectors.SelectSelector()
            )
        ) as runner:
            runner.run(main())

    else:
        asyncio.run(main())