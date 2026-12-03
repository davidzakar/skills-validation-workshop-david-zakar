"""Raw stream inspect script for Reasoning Engine."""

import json
import urllib.request
import google.auth
import google.auth.transport.requests

REASONING_ENGINE_URL = "https://us-central1-aiplatform.googleapis.com/v1beta1/projects/46844981605/locations/us-central1/reasoningEngines/358334412904988672:streamQuery"

def test_query(prompt: str):
    print(f"\n=== Prompt: {prompt} ===")
    credentials, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"])
    auth_req = google.auth.transport.requests.Request()
    credentials.refresh(auth_req)
    
    payload = {
        "classMethod": "streaming_agent_run_with_events",
        "input": {
            "message": prompt,
            "user_id": "test_user_001"
        }
    }

    req = urllib.request.Request(
        REASONING_ENGINE_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {credentials.token}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with urllib.request.urlopen(req) as resp:
        for i, line in enumerate(resp):
            line_str = line.decode("utf-8").strip()
            if line_str:
                print(f"Event {i}: {line_str[:200]}...")

if __name__ == "__main__":
    test_query("Where is the San Francisco office located?")
