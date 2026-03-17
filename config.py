# config.py
import os
from openai import OpenAI


API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=API_KEY) if API_KEY else None

MEMORY_FILE = "memory.json"