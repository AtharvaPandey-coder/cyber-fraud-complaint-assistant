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

STEPS = {
    "UPI": "Report it to your bank and UPI app and ask them to block further payments.",
    "Phishing": "Change your passwords and ask your bank to block affected cards.",
    "Fake job": "Stop paying, and save all chats and offer letters.",
    "Investment": "Send no more money, even if they promise a refund.",
    "Other": "Stop contact with the scammer and inform your bank.",
}

def classify_scam(state:State):
    prompt=f"""
Classify this scam type {state['story']} into one of the following categories {STEPS} \n
also Note one thing that Dont invent anything.
"""
    result=llm.invoke(prompt).text.strip()
    return {'scam_type':result if result else "Other"}










