import uuid
from langgraph.graph import StateGraph,START,END
import streamlit as st
from dotenv import load_dotenv
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import Command,interrupt
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel,Field
from typing import TypedDict

load_dotenv()
llm=ChatGoogleGenerativeAI(model='gemini-2.5-flash',google_api_key=os.getenv('GEMINI_API_KEY'))


# by default total = True in TypedDict means every field is required
class State(TypedDict,total=False):
    story:str
    scam_type:str
    details:str
    steps:str
    drafi:str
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
    return {'scam_type':result if result in STEPS else "Other"}


## For gettting the Structured Output 
class Details(BaseModel):
    amount:str=Field(description='The amount that the user lost with currency. \n  Do not invent anything or writre from your owm. \n Retruns empty string if not mentioned')
    date:str=Field(description="When it happened, as the user wrote it. Empty string if not given")
    transcation_id:str=Field(description="UPI reference or transaction number. Empty string if not given")
    bank_or_app:str= Field(description="Victim's bank or payment app. Empty string if not given")
    scammer_contact:str= Field(description="Scammer's phone, UPI ID, email or link. Empty string if not given")



structured_model=llm.with_structured_output(Details)

def extract_text(state:State):
    result=structured_model.invoke(
        f"extract only text written there .do not invent anything. \n if something is missing return empty string {state['story']}"

    )
    return {'details':result.model_dump()}

def ask_user(state:State):
    missing=[k for k,v in state["details"].items() if not v]
    answer=interrupt({'type':'missing','fields':missing})
    return {'details':{**state["details"], **answer}}


def urgent_steps(state:State):
    return {'steps':'Call 1930 now and report at cybercrime.gov.in. '
             + STEPS[state["scam_type"]] + " Keep screenshots as proof."}


def draft_complaint(state:State):
    prompt = f"""Write a short, formal cyber crime complaint.
Use only these facts, invent nothing.
Put [Your name] and [Your phone] as placeholders.
Type: {state['scam_type']}
Story: {state['story']}
Details: {state['details']}"""

    if state.get('feedback'):
        prompt += f"\nOld draft: {state['draft']}\nChange this: {state['feedback']}"
    return {'draft':llm.invoke(prompt).text}


def review(state:State):
    answer=interrupt({'type':'review','draft':state['draft']})
    return {'feedback':answer}


######### CONDITIONS ##############
def after_extract(state:State):
    return 'ask_user' if "" in state['details'].values() else 'urgent_steps'

def after_review(state:State):
    return 'draft_complaint' if state['feedback'] else END

###### Building the graph ##############

def Build_graph():
    g=StateGraph(State)
    g.add_node('classify_scam',classify_scam)
    g.add_node('extract',extract_text)
    g.add_node('ask_user',ask_user)
    g.add_node('urgent_steps',urgent_steps)
    g.add_node('draft_complaint',draft_complaint)
    g.add_node('review',review)

    ## Adding the edges
    g.add_edge(START,'classify_scams')
    g.add_edge('classify_scam','extract')
    g.add_conditional_edges(
        'extract_text',after_extract,['ask_user','urgent_steps']
    )
    g.add_edge('ask_user','urgent_steps')
    g.add_edge('urgent_steps','draft_complaint')
    g.add_edge('draft_complaint','review')
    g.add_conditional_edges('review',after_review,['draft_complaint',END])
    return g.compile(checkpointer=InMemorySaver())

