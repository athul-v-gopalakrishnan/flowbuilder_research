import traceback
import asyncio
import json
import re
import os
from dotenv import load_dotenv

from typing import List, Dict, Any

from langchain.chat_models import init_chat_model
from langchain_openai import OpenAIEmbeddings
from langgraph.graph import StateGraph
from langchain_core.messages import SystemMessage, HumanMessage

from constants import llm_name

load_dotenv()  # Load environment variables from .env file

def create_flowbuilder_agent():
    # Initialize the chat model using the llm_name from constants.py
    chat_model = init_chat_model(llm_name=llm_name)
    return chat_model