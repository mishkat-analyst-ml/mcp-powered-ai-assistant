
import os
import sys
import json
import asyncio

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# ==========================================
# 1. LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

MODEL_NAME = "openai/gpt-oss-120b"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SERVER_FILE = os.path.join(BASE_DIR, "server.py")


# ==========================================
# 2. STREAMLIT CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="MCP AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 3. PAGE DESIGN
# ==========================================

st.title("🤖 MCP AI Assistant")

st.caption(
    "Intelligent AI Agent | Groq + MCP + Streamlit"
)

st.divider()


# ==========================================
# 4. SIDEBAR
# ==========================================

with st.sidebar:

    st.title("⚙️ Settings")

    st.subheader("AI Configuration")

    st.write("**Provider:** Groq")

    st.code(MODEL_NAME)

    st.write("**MCP Server:**")

    st.success("STDIO Connection")

    st.divider()

    st.subheader("🛠️ Available MCP Tools")

    st.write("🧮 Calculator")

    st.write("🕒 Current Date & Time")

    st.write("📝 Word Counter")

    st.divider()

    if st.button(
        "🗑️ Clear Conversation",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()

    st.divider()

    st.caption("Powered by Groq, MCP and Streamlit")


# ==========================================
# 5. CHECK API KEY
# ==========================================

if not GROQ_API_KEY:

    st.error(
        "GROQ_API_KEY is missing. "
        "Please add your API key to the .env file."
    )

    st.stop()


# ==========================================
# 6. CHECK MCP SERVER FILE
# ==========================================

if not os.path.exists(SERVER_FILE):

    st.error(
        f"MCP server file not found: {SERVER_FILE}"
    )

    st.stop()


# ==========================================
# 7. INITIALIZE CHAT HISTORY
# ==========================================

if "messages" not in st.session_state:

    st.session_state.messages = []


# ==========================================
# 8. CREATE GROQ CLIENT
# ==========================================

groq_client = Groq(
    api_key=GROQ_API_KEY
)


# ==========================================
# 9. CONNECT TO MCP SERVER
# ==========================================

async def run_mcp_assistant(
    user_message,
    conversation_history
):

    server_parameters = StdioServerParameters(

        command=sys.executable,

        args=[SERVER_FILE],

        env=os.environ.copy()
    )

    async with stdio_client(server_parameters) as (
        read_stream,
        write_stream
    ):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            # Initialize MCP connection
            await session.initialize()

            # Discover available MCP tools
            mcp_response = await session.list_tools()

            # Convert MCP tools to Groq function tools
            groq_tools = []

            for tool in mcp_response.tools:

                groq_tools.append({

                    "type": "function",

                    "function": {

                        "name": tool.name,

                        "description": tool.description or "",

                        "parameters": tool.inputSchema
                    }
                })

            # ==================================
            # 10. PREPARE AI MESSAGES
            # ==================================

            messages = [

                {
                    "role": "system",

                    "content": (
                        "You are a professional MCP AI Assistant. "

                        "You have access to three tools: "
                        "calculator, get_current_datetime, "
                        "and word_counter. "

                        "Use the calculator for mathematical "
                        "calculations. "

                        "Use get_current_datetime when the user "
                        "asks for the current date or time. "

                        "Use word_counter when the user requests "
                        "a word or character count. "

                        "Always use the available tools when "
                        "they are relevant. "

                        "Never invent tool results. "

                        "Explain the results clearly and helpfully."
                    )
                }
            ]

            # Add previous conversation
            messages.extend(conversation_history)

            # Add current user message
            messages.append({

                "role": "user",

                "content": user_message
            })

            # ==================================
            # 11. GROQ TOOL CALLING LOOP
            # ==================================

            for attempt in range(5):

                response = groq_client.chat.completions.create(

                    model=MODEL_NAME,

                    messages=messages,

                    tools=groq_tools,

                    tool_choice="auto",

                    temperature=0.2,

                    max_completion_tokens=1500
                )

                assistant_message = response.choices[0].message

                # If AI does not request tools
                if not assistant_message.tool_calls:

                    return assistant_message.content or (
                        "I couldn't generate a response."
                    )

                # Add assistant tool-call message
                messages.append(
                    assistant_message.model_dump(
                        exclude_none=True
                    )
                )

                # ==================================
                # 12. EXECUTE MCP TOOLS
                # ==================================

                for tool_call in assistant_message.tool_calls:

                    tool_name = tool_call.function.name

                    arguments = json.loads(
                        tool_call.function.arguments
                    )

                    # Execute MCP tool
                    tool_result = await session.call_tool(
                        tool_name,
                        arguments
                    )

                    # Extract tool response
                    result_text = "\n".join(

                        item.text

                        for item in tool_result.content

                        if hasattr(item, "text")
                    )

                    if tool_result.isError:

                        result_text = (
                            "MCP tool execution failed: "
                            + (result_text or "Unknown error")
                        )

                    # Return tool response to Groq
                    messages.append({

                        "role": "tool",

                        "tool_call_id": tool_call.id,

                        "content": result_text or "Tool completed."
                    })

            return (
                "I reached the maximum tool-call limit. "
                "Please try again."
            )


# ==========================================
# 13. DISPLAY CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# 14. USER CHAT INPUT
# ==========================================

user_input = st.chat_input(
    "Ask your MCP AI Assistant..."
)


# ==========================================
# 15. PROCESS USER MESSAGE
# ==========================================

if user_input:

    # Save user message
    st.session_state.messages.append({

        "role": "user",

        "content": user_input
    })

    # Display user message
    with st.chat_message("user"):

        st.markdown(user_input)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner(
            "🤖 Thinking and using MCP tools..."
        ):

            try:

                # Previous conversation history
                history = st.session_state.messages[:-1]

                # Run asynchronous MCP assistant
                answer = asyncio.run(

                    run_mcp_assistant(

                        user_input,

                        history
                    )
                )

                # Display AI response
                st.markdown(answer)

                # Save AI response
                st.session_state.messages.append({

                    "role": "assistant",

                    "content": answer
                })

            except Exception as error:

                st.error(
                    f"Something went wrong: {error}"
                )
