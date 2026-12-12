# 🤖 MCP AI Assistant — Groq + Model Context Protocol + Streamlit

An AI-powered assistant built using **Groq API, Model Context Protocol (MCP), Python, and Streamlit**. The application connects an LLM to external Python tools through an MCP server, allowing the AI to dynamically select and execute tools based on user requests.

The project demonstrates how to build an AI assistant that goes beyond ordinary text generation by integrating external tool execution.

## 🚀 Project Overview

Traditional LLM chatbots primarily generate responses using their language models. This project extends that functionality by connecting Groq's LLM to an MCP server.

The assistant can identify user requests, select relevant tools, execute them through the MCP protocol, and use the returned results to generate responses.

### Key Features

- **AI-Powered Conversations:** Interact with an LLM using Groq API.
- **MCP Integration:** Connect an AI application to external tools using Model Context Protocol.
- **Automatic Tool Selection:** The LLM decides when a tool is relevant.
- **Safe Calculator:** Evaluate mathematical expressions using Python AST parsing.
- **Current Date & Time:** Retrieve the system's current local date and time.
- **Word Counter:** Analyze text and calculate words, characters, and sentences.
- **Conversation History:** Maintain previous messages during the Streamlit session.
- **Interactive Interface:** Chat with the assistant through a Streamlit interface.
- **STDIO Communication:** Establish communication between the MCP client and server.

## 🛠️ Available MCP Tools

| Tool | Description | Example Request |
|---|---|---|
| Calculator | Performs mathematical calculations | Calculate 25% of 80,000 |
| Current Date & Time | Retrieves current local date and time | What is the current date and time? |
| Word Counter | Counts words, characters, and sentences | Count the words in this paragraph |

### 1. Calculator

The calculator uses Python's Abstract Syntax Tree (AST) module to safely evaluate supported mathematical expressions without using Python's `eval()` function.

Supported operations:

- Addition (+)
- Subtraction (-)
- Multiplication (*)
- Division (/)
- Exponentiation (**)
- Modulus (%)
- Unary positive and negative operations

Example:

```text
User: Calculate 25% of 80,000.

AI: 25% of 80,000 is 20,000.
```

### 2. Current Date & Time

Retrieves the current local date and time using Python's `datetime` module.

Example:

```text
User: What is the current date and time?

AI: Provides the current system date and time.
```

### 3. Word Counter

Analyzes user-provided text and returns:

- Total word count
- Total character count
- Sentence count

Example:

```text
User: Count the words in my paragraph.

AI: Returns the word, character, and sentence statistics.
```

## 🏗️ System Architecture

The application follows a client-server architecture using MCP.

```text
                 USER
                   |
                   v
           STREAMLIT FRONTEND
                   |
                   v
             GROQ API (LLM)
                   |
             Tool Selection
                   |
                   v
              MCP CLIENT
                   |
             STDIO Transport
                   |
                   v
               MCP SERVER
                   |
        +----------+----------+
        |          |          |
        v          v          v
    Calculator  Date/Time  Word Counter
        |          |          |
        +----------+----------+
                   |
                   v
             TOOL RESULTS
                   |
                   v
               GROQ LLM
                   |
                   v
           FINAL AI RESPONSE
                   |
                   v
                  USER
```

### How It Works

1. The user submits a question through the Streamlit interface.
2. The application sends the conversation and available tool definitions to Groq.
3. The LLM determines whether an MCP tool is required.
4. If a tool is needed, Groq generates a tool call with its arguments.
5. The MCP client sends the request to the MCP server through STDIO.
6. The MCP server executes the selected Python function.
7. The tool result is returned to the MCP client.
8. The result is passed back to Groq.
9. The LLM generates a final response for the user.

## 💻 Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Groq API | LLM inference and tool calling |
| OpenAI GPT-OSS 120B | Language model served through Groq |
| Model Context Protocol | Standardized tool integration |
| MCP Python SDK | MCP client and server implementation |
| Streamlit | Interactive frontend |
| Python AST | Safe mathematical expression parsing |
| Python datetime | Date and time operations |
| asyncio | Asynchronous MCP communication |
| python-dotenv | Environment variable management |

## 📁 Project Structure

```text
MCP_AI_Assistant/
│
├── server.py
│
├── streamlit_app.py
│
├── .env
│
├── .env.example
│
├── .gitignore
│
├── requirements.txt
│
└── README.md
```

### File Descriptions

| File | Purpose |
|---|---|
| `server.py` | Defines and runs the MCP server and Python tools. |
| `streamlit_app.py` | Implements the Streamlit frontend, Groq integration, MCP client, and tool execution loop. |
| `.env` | Stores the private Groq API key. |
| `.env.example` | Provides an example environment configuration. |
| `.gitignore` | Prevents sensitive and unnecessary files from being uploaded to GitHub. |
| `requirements.txt` | Contains the required Python dependencies. |
| `README.md` | Project documentation. |

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

Navigate into the project directory:

```bash
cd MCP_AI_Assistant
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the Groq API Key

Create a `.env` file in the project root directory.

Add:

```env
GROQ_API_KEY=your_actual_groq_api_key
```

Get your API key from:

https://console.groq.com/keys

**Important:** Never upload your actual `.env` file or API key to GitHub.

### Step 5: Configure the Model

The application currently uses:

```python
MODEL_NAME = "openai/gpt-oss-120b"
```

This is an OpenAI open-weight model accessed through Groq. You do not need an OpenAI API key.

Check Groq's model availability and limits before deployment.

## ▶️ Run the Application

Make sure you are inside the project directory and your virtual environment is activated.

Run:

```bash
python -m streamlit run streamlit_app.py
```

The Streamlit application will open in your browser.

**Note:** The MCP server is launched automatically by the Streamlit application as a subprocess using STDIO. You do not need to start `server.py` in a separate terminal.

## 🔐 Environment Variables

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | Your private Groq API key |

Example `.env.example`:

```env
GROQ_API_KEY=your_groq_api_key_here
```

## 📦 Requirements

The project uses the following dependencies:

```text
streamlit
mcp>=1.9,<2
groq
python-dotenv
```

The current source code uses the MCP 1.x `FastMCP` API. The dependency constraint intentionally pins the SDK below version 2 to maintain compatibility.

## 🔒 Security Considerations

- The calculator uses AST-based expression evaluation instead of unrestricted `eval()`.
- Mathematical expressions have input-length and numeric limits.
- API keys are stored in environment variables.
- The MCP server communicates with the client through STDIO.
- Only explicitly registered MCP tools are exposed to the LLM.

## 🎯 Learning Outcomes

This project demonstrates practical experience with:

- Building LLM-powered applications.
- Integrating Groq API with Python.
- Understanding Model Context Protocol.
- Implementing MCP client-server communication.
- Defining and registering external tools.
- Implementing LLM function/tool calling.
- Executing asynchronous Python operations.
- Managing conversation history.
- Building interactive applications with Streamlit.
- Applying basic input validation and safe expression evaluation.

## 🔮 Future Improvements

Potential extensions include:

- GitHub MCP integration.
- PDF document analysis.
- SQL database integration.
- Web search capabilities.
- File processing tools.
- Multi-step AI agent workflows.
- More advanced tool orchestration.

## 👨‍💻 Author

**Mishkat Ullah**

Aspiring AI Engineer | Python | LLM Applications | LangChain | LangGraph | MCP | Streamlit


