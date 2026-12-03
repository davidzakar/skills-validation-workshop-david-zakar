"""Interactive CLI Chat Utility for Apex Retail Customer Service Agent.

Allows testing different Gemini models and prompt versions (Baseline vs. Revised)
in real-time.
"""

import argparse
import asyncio
import os
import sys
from dotenv import load_dotenv

# Load environment
load_dotenv()

from google.genai import types
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from app.agent import create_customer_service_agent, SUPPORTED_MODELS


async def interactive_chat(model_name: str, prompt_version: str):
    """Runs an interactive multi-turn terminal chat session."""
    sanitized_model = model_name.replace(".", "_").replace("-", "_")
    agent = create_customer_service_agent(
        model_name=model_name,
        prompt_version=prompt_version,
        agent_name=f"cli_agent_{prompt_version}_{sanitized_model}",
    )
    
    session_service = InMemorySessionService()
    session = await session_service.create_session(
        session_id=f"cli-session-{os.urandom(4).hex()}",
        app_name="apex_retail_cli",
        user_id="local_user",
    )
    runner = Runner(
        agent=agent,
        app_name="apex_retail_cli",
        session_service=session_service,
    )
    
    print("=" * 70)
    print("🛍️  Apex Retail Customer Service Agent — Interactive CLI")
    print(f"🤖 Model:          {model_name}")
    print(f"📜 Prompt Version: {prompt_version.upper()}")
    print("💡 Type 'exit', 'quit', or 'q' to end the session.")
    print("=" * 70)
    print()

    while True:
        try:
            user_input = input("\n👤 Customer: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Ending chat session. Goodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ["exit", "quit", "q"]:
            print("👋 Ending chat session. Goodbye!")
            break

        print("\n🤖 Apex Agent: ", end="", flush=True)
        msg = types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_input)],
        )

        try:
            async for event in runner.run_async(
                session_id=session.id,
                user_id="local_user",
                new_message=msg,
            ):
                content = getattr(event, "content", None)
                if content and getattr(content, "parts", None):
                    for part in content.parts:
                        text = getattr(part, "text", None)
                        if text:
                            print(text, end="", flush=True)
            print()
        except Exception as e:
            print(f"\n❌ Error during execution: {e}")


def main():
    parser = argparse.ArgumentParser(description="Chat with Apex Customer Service Agent")
    parser.add_argument(
        "--model",
        type=str,
        default="gemini-3.5-flash",
        choices=SUPPORTED_MODELS,
        help="Gemini model to use (default: gemini-3.5-flash)",
    )
    parser.add_argument(
        "--prompt",
        type=str,
        default="revised",
        choices=["baseline", "revised"],
        help="Prompt version to use: 'baseline' (V1) or 'revised' (V2) (default: revised)",
    )
    args = parser.parse_args()

    asyncio.run(interactive_chat(model_name=args.model, prompt_version=args.prompt))


if __name__ == "__main__":
    main()
