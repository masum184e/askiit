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
        # Print token usage
        for message in reversed(result["messages"]):
        
            if isinstance(message, AIMessage) and not message.tool_calls:
            
                print("\n--- TOKEN USAGE ---")

                print(
                    "Input Tokens:",
                    message.usage_metadata.get("input_tokens", 0)
                )
                
                print(
                    "Output Tokens:",
                    message.usage_metadata.get("output_tokens", 0)
                )

                print(
                    "Total Tokens:",
                    message.usage_metadata.get("total_tokens", 0)
                )

                print(
                    "Finish Reason:",
                    message.response_metadata.get("finish_reason")
                )

                break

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