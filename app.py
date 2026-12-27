import uuid
from langgraph.graph import StateGraph,START,END
import streamlit as st
from dotenv import load_dotenv
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import Command,interrupt
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel
from typing import TypedDict

load_dotenv()
llm=ChatGoogleGenerativeAI(model='gemini-2.5-flash',google_api_key=os.getenv('GEMINI_API_KEY'))


# by default total = True in TypedDict means every field is required
class State(TypedDict,total=False):
    story:str
    scam_type:str
    details:str
    steps:str
    drafit:str
    feedback:str
    final:str










