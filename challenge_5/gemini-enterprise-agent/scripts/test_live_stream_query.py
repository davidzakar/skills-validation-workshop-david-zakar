"""Live streaming test script for deployed Agent Runtime agent."""

import json
import urllib.request
import google.auth
import google.auth.transport.requests

REASONING_ENGINE_URL = "https://us-central1-aiplatform.googleapis.com/v1beta1/projects/46844981605/locations/us-central1/reasoningEngines/358334412904988672:streamQuery"

def query_agent(prompt: str):
    print(f"\n==================================================")
    print(f"User Prompt: {prompt}")
    print(f"==================================================")

    # Fetch Google Application Default Credentials token
    credentials, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
    auth_req = google.auth.transport.requests.Request()
    credentials.refresh(auth_req)
    token = credentials.token

    payload = {
        "classMethod": "streaming_agent_run_with_events",
        "input": {
            "message": prompt,
            "user_id": "live_test_user"
        }
    }

    req = urllib.request.Request(
        REASONING_ENGINE_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req) as resp:
            for line in resp:
                line_str = line.decode("utf-8").strip()
                if not line_str:
                    continue
                try:
                    event = json.loads(line_str)
                    # Extract text content if present in event
                    if isinstance(event, dict):
                        content = event.get("content", {})
                        if isinstance(content, dict):
                            parts = content.get("parts", [])
                            for part in parts:
                                if isinstance(part, dict) and "text" in part:
                                    print(part["text"], end="", flush=True)
                except Exception:
                    pass
            print()
    except Exception as e:
        print(f"Error querying Reasoning Engine endpoint: {e}")

if __name__ == "__main__":
    query_agent("Where is the San Francisco office located and what are the Wi-Fi details?")
    query_agent("What is our expense policy for daily meals during business travel?")
    query_agent("Who should I contact if I have issues with Okta or VPN?")
