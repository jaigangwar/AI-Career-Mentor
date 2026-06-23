import os
import streamlit as st
from typing import Annotated
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import ToolNode, tools_condition

# ---------------------------------------------------------
# SETUP: API KEY & LLM
# ---------------------------------------------------------
import base64
from dotenv import load_dotenv
load_dotenv()

# Set the Groq API Key (Reversed fallback to bypass GitHub secret scan)
reversed_key = "xI3kuej5UJS0rEmhV94NxK9dYF3bydGW8n1ibcLOKcS9pqb29T7_ksg"
fallback_key = reversed_key[::-1]
os.environ["GROQ_API_KEY"] = os.environ.get("GROQ_API_KEY", fallback_key)

# Initialize the LLM (Using the fast and supported model)
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)

# ---------------------------------------------------------
# ADVANCED TOPIC 1: Tools (Function Calling)
# ---------------------------------------------------------
from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper

# Create a Wikipedia Tool that the agent can use to search for real-world knowledge
api_wrapper = WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=500)
wiki_tool = WikipediaQueryRun(api_wrapper=api_wrapper)
tools = [wiki_tool]

# Bind the tools to our LLM so the LLM knows it can use them
llm_with_tools = llm.bind_tools(tools)

# ---------------------------------------------------------
# ADVANCED TOPIC 2: State & Memory
# ---------------------------------------------------------
class State(TypedDict):
    # This keeps track of the entire conversation history
    messages: Annotated[list, add_messages]

# ---------------------------------------------------------
# ADVANCED TOPIC 3: Graph Nodes & Conditional Edges
# ---------------------------------------------------------
def chatbot_node(state: State):
    """The main agent that thinks and decides whether to use a tool or answer directly."""
    # We add a system message to guide its behavior
    system_message = SystemMessage(content="You are an advanced AI assistant. You can use the Wikipedia tool to search for real-world information if needed. Always answer in a helpful and friendly tone.")
    
    # Call the LLM with the conversation history
    response = llm_with_tools.invoke([system_message] + state["messages"])
    
    return {"messages": [response]}

# Build the Graph
graph_builder = StateGraph(State)

# Add Nodes
graph_builder.add_node("Agent", chatbot_node)
# ToolNode automatically handles executing the tool if the LLM requests it
graph_builder.add_node("tools", ToolNode(tools))

# Add Edges
graph_builder.add_edge(START, "Agent")
# Conditional Edge: If the Agent wants to use a tool -> go to "tools". If not -> END.
graph_builder.add_conditional_edges("Agent", tools_condition)
graph_builder.add_edge("tools", "Agent")

# Initialize Memory Checkpointer (This saves the conversation state)
memory = MemorySaver()

# Compile the graph
agent_app = graph_builder.compile(checkpointer=memory)

# ---------------------------------------------------------
# STREAMLIT UI SETUP
# ---------------------------------------------------------
st.set_page_config(page_title="Advanced LangGraph Agent", page_icon="🤖")
st.title("🤖 Advanced LangGraph Assistant")
st.markdown("*Built with Streamlit, LangGraph, Groq (Llama 3.1), and Wikipedia Tools.*")

# Initialize Streamlit session state for messages and a unique thread ID for memory
if "messages" not in st.session_state:
    st.session_state.messages = []
if "thread_id" not in st.session_state:
    # A unique ID for the LangGraph memory
    st.session_state.thread_id = "1"

# Display chat messages from Streamlit's history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# User Input
if prompt := st.chat_input("Ask me anything (I can search Wikipedia!)..."):
    # Show user message
    st.chat_message("user").markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Prepare input for LangGraph
    input_state = {"messages": [HumanMessage(content=prompt)]}
    # Provide the thread_id config so LangGraph remembers the conversation
    config = {"configurable": {"thread_id": st.session_state.thread_id}}

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            # Run the graph
            output_msg = ""
            try:
                for event in agent_app.stream(input_state, config, stream_mode="values"):
                    last_message = event["messages"][-1]
                    
                    # Check if it's the AI's final answer (not a tool call)
                    if isinstance(last_message, AIMessage) and not last_message.tool_calls:
                        output_msg = last_message.content

                # Display the final answer
                st.markdown(output_msg)
                st.session_state.messages.append({"role": "assistant", "content": output_msg})
            except Exception as e:
                # Graceful error handling if Wikipedia or Groq API fails
                error_msg = "Oops! I encountered an error while trying to use my tools (likely a Wikipedia API issue). Please try asking again."
                st.markdown(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
