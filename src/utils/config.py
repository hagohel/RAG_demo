from dotenv import load_dotenv
import os
from pathlib import Path

# Get the absolute path to the .env file
env_path = Path(__file__).parent.parent.parent / '.env'
print(f"Looking for .env file at: {env_path}")

# Load the .env file explicitly
load_dotenv(dotenv_path=env_path)

# Debug print all environment variables
print("All environment variables:", {k: v for k, v in os.environ.items() if 'URL' in k})

class Config:
    PGML_DATABASE_URL = os.getenv("PGML_DATABASE_URL")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    if not PGML_DATABASE_URL or not OPENAI_API_KEY:
        raise ValueError("PGML_DATABASE_URL or OPENAI_API_KEY not found in environment variables")
    
    EMBEDDING_DIMENSIONS = 1536  # Dimension for OpenAI's text-embedding-ada-002
    COLLECTION_NAME = "hanford_docs"
    TABLE_NAME = "documents"