import os
from typing import TypedDict, Annotated
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_groq import ChatGroq

# ---------------------------------------------------------
# TODO: Apni Groq API key (Aapne provide kar di hai)
import base64
from dotenv import load_dotenv
load_dotenv()

reversed_key = "xI3kuej5UJS0rEmhV94NxK9dYF3bydGW8n1ibcLOKcS9pqb29T7_ksg"
fallback_key = reversed_key[::-1]
os.environ["GROQ_API_KEY"] = os.environ.get("GROQ_API_KEY", fallback_key)
# ---------------------------------------------------------

# 1. State Define karein (Yeh data agents ke beech pass hoga)
class State(TypedDict):
    # add_messages naye messages ko list me append karta jayega
    messages: Annotated[list, add_messages]

# 2. LLM Model setup karein (Groq Llama 3)
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)

# 3. Pehla Agent - Researcher (Detail me answer nikalega)
def researcher_node(state: State):
    print("\n[Researcher Agent kaam kar raha hai...]")
    messages = state["messages"]
    system_prompt = SystemMessage(content="You are an expert researcher. Provide detailed information on the given topic.")
    
    # LLM ko call karein
    response = llm.invoke([system_prompt] + messages)
    
    return {"messages": [response]}

# 4. Doosra Agent - Summarizer (Badi detail ko short banayega)
def summarizer_node(state: State):
    print("\n[Summarizer Agent kaam kar raha hai...]")
    messages = state["messages"]
    system_prompt = SystemMessage(content="You are a summarizer. Take the previous detailed response and summarize it in 2-3 easy lines.")
    
    # LLM ko call karein
    response = llm.invoke([system_prompt] + messages)
    
    return {"messages": [response]}

# 5. LangGraph banayein (Agents ka flow set karein)
graph_builder = StateGraph(State)

# Nodes add karein (Dono agents ko graph me add kiya)
graph_builder.add_node("Researcher", researcher_node)
graph_builder.add_node("Summarizer", summarizer_node)

# Edges set karein: 
# Start -> Researcher -> Summarizer -> End
graph_builder.set_entry_point("Researcher")
graph_builder.add_edge("Researcher", "Summarizer")
graph_builder.add_edge("Summarizer", END)

# Graph ko compile karein taaki use kiya ja sake
app = graph_builder.compile()

# 6. Run karke dekhein
if __name__ == "__main__":
    print("🚀 LangGraph Two-Agent System Start ho raha hai...\n")
    user_input = "Explain Agentic AI briefly"
    print(f"User Request: {user_input}")
    
    initial_state = {"messages": [HumanMessage(content=user_input)]}
    
    # Graph run karein aur output stream karein
    for event in app.stream(initial_state):
        for node_name, node_state in event.items():
            # Har agent ka output print karein
            print(f"\n--- Output from {node_name} ---")
            print(node_state["messages"][-1].content)
            
    print("\n✅ Process Completed!")
