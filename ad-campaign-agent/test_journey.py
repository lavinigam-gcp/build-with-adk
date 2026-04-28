import asyncio
import sys
from app.agent import root_agent
from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.adk.artifacts.in_memory_artifact_service import InMemoryArtifactService
from google.genai import types

async def run_query(query: str, runner, session_id):
    print(f"\n=== Running Query: {query} ===")
    try:
        content = types.Content(role='user', parts=[types.Part(text=query)])
        
        print(f"Calling runner.run_async...")
        async for event in runner.run_async(user_id="user", session_id=session_id, new_message=content):
            if hasattr(event, 'is_final_response') and event.is_final_response():
                if event.content and event.content.parts:
                    print(f"Agent Response: {event.content.parts[0].text}")
                break
            elif event.content and event.content.parts:
                 for part in event.content.parts:
                     if part.text:
                         print(part.text, end="")
        print() # New line after response
    except Exception as e:
        print(f"Error running query: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()

async def main():
    session_service = InMemorySessionService()
    session = await session_service.create_session(app_name="test_app", user_id="user")
    artifact_service = InMemoryArtifactService()
    
    runner = Runner(
        app_name="test_app",
        agent=root_agent,
        session_service=session_service,
        artifact_service=artifact_service
    )
    
    queries = [
        "What agents are available and what are our current campaigns?",
        "Show me all available products with their image links",
        "Generate a video for campaign 1 with an Asian model on a beach at golden hour"
    ]
    for q in queries:
        await run_query(q, runner, session.id)

if __name__ == "__main__":
    asyncio.run(main())
