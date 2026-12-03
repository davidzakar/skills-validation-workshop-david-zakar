"""Script to query and verify the deployed Vertex AI Reasoning Engine agent on Agent Platform."""

import os
import vertexai
from vertexai.preview import reasoning_engines

PROJECT_ID = "qwiklabs-gcp-00-b37a31a66896"
LOCATION = "us-central1"
REASONING_ENGINE_ID = "projects/46844981605/locations/us-central1/reasoningEngines/358334412904988672"

def main():
    print(f"Connecting to deployed Agent Engine: {REASONING_ENGINE_ID}...")
    vertexai.init(project=PROJECT_ID, location=LOCATION)

    try:
        agent = reasoning_engines.ReasoningEngine(REASONING_ENGINE_ID)
        print("✓ Loaded reasoning engine client successfully.")
        
        test_queries = [
            "Where is the San Francisco office located and what are the Wi-Fi credentials?",
            "What is our meal expense policy limit for business travel?",
            "Who do I contact for VPN access issues?"
        ]

        for query in test_queries:
            print(f"\n--- User Query: {query} ---")
            if hasattr(agent, "stream_query"):
                for chunk in agent.stream_query(input=query):
                    print(chunk, end="", flush=True)
                print()
            elif hasattr(agent, "stream"):
                for chunk in agent.stream(input=query):
                    print(chunk, end="", flush=True)
                print()
            else:
                print(f"Available methods on ReasoningEngine: {[m for m in dir(agent) if not m.startswith('_')]}")

    except Exception as e:
        print(f"Error querying deployed reasoning engine: {e}")

if __name__ == "__main__":
    main()
