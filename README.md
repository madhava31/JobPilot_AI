# JobPilot AI

### MCP-Powered Career Assistant

JobPilot AI is a career assistance tool that demonstrates a deep understanding of MCP (Master Control Program) architecture, LangGraph, and AI agentic workflows. It analyzes resumes, evaluates GitHub profiles, discovers real-time jobs, and identifies skill gaps through a unified, modular system.

## Architecture

The project is built with a Python (FastAPI) backend and a Next.js frontend. The core logic resides in an agentic workflow powered by LangGraph, which orchestrates a series of "MCP" tools to process a user's resume and career data.

```
                Frontend
                    |
                    v
               FastAPI API
                    |
                    v
               LangGraph
                    |
     --------------------------------
     |              |             |
     v              v             v
 Local MCP     GitHub MCP    Job Search Tool
     |              |             |
 - Skills         - Repos       - Live Jobs
 - ATS            - Languages
 - Summary        - Projects
 - Skill Gap
 - Roadmap
```

- **Frontend:** A Next.js and TypeScript application for user interaction.
- **Backend:** A FastAPI server that exposes the analysis endpoint.
- **LangGraph:** Orchestrates the entire analysis workflow, managing state and calling the appropriate tools in sequence.
- **MCP (Master Control Program) Framework:** A set of tools and clients that perform specific tasks.
  - **Local MCP:** A custom-built set of tools for core resume analysis (skill extraction, ATS scoring, etc.).
  - **GitHub MCP:** A client that interacts with the GitHub API to analyze a user's profile.
  - **Job Search Tool:** A tool that searches for jobs from multiple online sources.

## Getting Started

Follow these instructions to set up and run the project locally.

### Prerequisites

- Python 3.9+
- Node.js 18+
- An NVIDIA API Key (for the backend LLM)

### 1. Environment Setup

The backend requires API keys and configuration to be set as environment variables.

Navigate to the `backend` directory and create a `.env` file by copying the example:

```sh
cd backend
cp .env.example .env
```

Now, open `backend/.env` and add your API keys. At a minimum, you will need `NVIDIA_API_KEY`.

```env
NVIDIA_API_KEY=your_nvidia_api_key
GITHUB_TOKEN=your_github_token
BRAVE_SEARCH_API_KEY=your_brave_search_api_key
APIFY_TOKEN=
APIFY_JOBS_ACTOR_ID=
APIFY_MCP_SERVER_URL=https://mcp.apify.com
APIFY_MCP_TOOL_NAME=
LLM_TIMEOUT_SECONDS=5
```

### 2. Backend Installation

From the project root, navigate to the `backend` directory, create a Python virtual environment, and install the required packages.

```sh
cd backend
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Frontend Installation

In a separate terminal, navigate to the `frontend` directory and install the Node.js dependencies.

```sh
cd frontend
npm install
```

## Running the Application

You will need two separate terminal windows to run both the backend and frontend servers.

### Run Backend

In your terminal with the Python virtual environment activated:

```sh
cd backend
uvicorn main:app --reload
```

The backend server will start on `http://localhost:8000`.

### Run Frontend

In your second terminal:

```sh
cd frontend
npm run dev
```

The frontend development server will start on `http://localhost:3000`. You can now open this URL in your browser.

## API Endpoints

- `POST /analyze`: The main endpoint to upload a resume and trigger the analysis workflow.
- `GET /mcp/tools`: Lists the tools available in the Local MCP.
- `GET /mcp/local/health`: Checks the health of the local server.
- `GET /mcp/remote/health`: Checks the health of the remote MCP clients.
