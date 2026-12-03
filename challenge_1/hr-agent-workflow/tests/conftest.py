import os
from dotenv import load_dotenv

# Load .env file located at root of hr-agent-workflow
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
if os.path.exists(env_path):
    load_dotenv(env_path)
