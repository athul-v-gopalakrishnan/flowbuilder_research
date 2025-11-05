from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import traceback
import pickle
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

load_dotenv()

state = Dict[str, Any]

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup code
    state["agent"] = None
    yield


app = FastAPI(
    title="FlowBuilderAI",
    description="Bot for automating FlowBuilder tasks in Happilee",
    version="1.0.0",
    lifespan=lifespan
)

origins = [
    "http://localhost",
    "http://localhost:8000",
    "http://localhost:5678",
    "http://127.0.0.1:5678",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

