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

        return response

    @staticmethod
    def _extract_text(messages) -> str:

        for message in reversed(messages):

            if not isinstance(message, AIMessage):
                continue

            # Ignore intermediate tool-calling messages
            if message.tool_calls:
                continue

            content = message.content

            # Normal string response
            if isinstance(content, str):
                if content.strip():
                    return content.strip()

            # Multimodal or structured response
            if isinstance(content, list):

                text_parts = []

                for block in content:

                    if isinstance(block, str):
                        text_parts.append(block)

                    elif isinstance(block, dict):
                        if block.get("type") == "text":
                            text_parts.append(
                                block.get("text", "")
                            )

                response = "".join(text_parts).strip()

                if response:
                    return response

        return "No response generated."

async def main():

    # Initialize agent
    agent = ReactAgent()

    # Unique conversation ID
    thread_id = "university_assistant_001"

    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() in ["exit", "quit", "bye"]:
            break

        if not user_input:
            continue

        response = await agent.chat(
            user_input=user_input,
            thread_id=thread_id,
        )

        print(f"AI: {response}")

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