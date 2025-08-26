# 🤖 CrewAI Dynamic Agents

# CrewAI Dynamic Agent Creation System

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![CrewAI](https://img.shields.io/badge/CrewAI-0.28.8+-green.svg)](https://github.com/crewAIInc/crewAI)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

> **Intelligent AI agent orchestration system that dynamically creates specialized agents based on query analysis, powered by CrewAI and RAG capabilities.**

## 🚀 Overview

The CrewAI Dynamic Agent Creation System is an advanced AI orchestration platform that automatically analyzes user queries, breaks them down into specialized subtasks, and dynamically generates purpose-built AI agents to handle each component. The system combines the power of CrewAI for agent management, LangChain for AI workflows, and RAG (Retrieval-Augmented Generation) for knowledge-enhanced responses.

### ✨ Key Features

- **🧠 Intelligent Query Analysis**: Principal agent analyzes queries and breaks them into optimal subtasks
- **🏗️ Dynamic Agent Generation**: Automatically creates specialized agents with appropriate tools and expertise
- **📚 RAG-Powered Knowledge Base**: Advanced document processing with reranking and entity extraction
- **🔧 Smart Tool Assignment**: Intelligently assigns tools (search, reranker, NER) based on task requirements
- **📊 Comprehensive Output**: Generates both JSON artifacts and standalone Python code
- **⚡ Interactive Interface**: User-friendly command-line interface with real-time feedback

## 🏗️ Architecture

```mermaid
graph TD
    A[User Query] --> B[Principal Agent]
    B --> C[Query Analysis & Task Breakdown]
    C --> D[Builder Agent]
    D --> E[Generate Agent & Task Code]
    E --> F[Dynamic Crew Creation]
    F --> G[Execute Specialized Agents]
    G --> H[Collect & Synthesize Results]
```

## 📌 Components

* **Principal Agent**
  Summarises queries into structured subtasks and assigns tools based on requirements.

* **Builder Agent**
  Dynamically generates Python code (`Agent` + `Task`) from structured specs.

* **Dynamic Crew Assembly**
  Automatically builds, executes, and persists a runnable Crew for each user query.

* **Integrated Tools**

  * 🔍 `SearchTool` → Web search via DuckDuckGo
  * 📚 `RAGRerankerTool` → Improves RAG responses with LLM-based reranking
  * 🧾 `EntityExtractionTool` → Extracts entities from retrieved docs
  * 📂 Local vector database (Chroma) with PDF ingestion via `pdfplumber`

* **Artifacts Export**
  Saves structured JSON outputs and generated Python code (`all_agents_tasks.py`) under `output/`.

---

## 🛠️ Project Structure

```
crewai-dynamic-agents/
├── README.md
├── requirements.txt
├── setup.py
├── tests/test_all_components.py
├── .env
├── config/
│   └── settings.py
├── src/
│   ├── agents/          # Principal & Builder agents
│   ├── tools/           # Search, RAG reranker, entity extraction
│   ├── core/            # Dynamic crew builder
│   └── utils/           # Helpers, logger, file utils
├── data/sample_documents/
└── output/              # Generated JSON + Python artefacts
```

---

## ⚡ Installation

### 1. Clone the repository

```bash
git clone https://github.com/dhirajkiran007/crewai-dynamic-agents.git
cd crewai-dynamic-agents
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate    # (Linux/Mac)
venv\Scripts\activate       # (Windows PowerShell)
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Copy `.env.example` to `.env` and update with your keys:

```env
OPENAI_API_KEY=your_openai_key_here
```

---

## ▶️ Usage

### Example: Run dynamic agent creation

```bash
python agent2agent.py
```

### What happens:

1. **Principal Agent** breaks down your query into subtasks.
2. **Builder Agent** generates agent + task code dynamically.
3. The system executes a custom Crew for your query.
4. Outputs are saved to `output/json/` and `output/python/`.

---

## 📊 Example Workflow

```python
from agent2agent import agent_task_crew_code

query = "Summarize research on renewable energy trends"
agent_task_crew_code(query)
```

* Generates new agents & tasks on-the-fly
* Runs the Crew with your query
* Exports:

  * `output/json/summary.json` → Subtask breakdown
  * `output/python/all_agents_tasks.py` → Standalone crew code

---

## ✅ Tests

Run unit tests:

```bash
python tests/test_all_components.py
```

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **[CrewAI](https://github.com/crewAIInc/crewAI)** - Multi-agent framework
- **[LangChain](https://github.com/hwchase17/langchain)** - LLM application framework  
- **[OpenAI](https://openai.com/)** - Language model APIs
- **[Chroma](https://github.com/chroma-core/chroma)** - Vector database

## 📞 Support

- **Documentation**: Check the inline code documentation
- **Issues**: [GitHub Issues](https://github.com/dhirajkiran007/crewai-dynamic-agents/issues)
- **Discussions**: [GitHub Discussions](https://github.com/dhirajkiran007/crewai-dynamic-agents/discussions)

## 🗺️ Roadmap

- [ ] **GUI Interface** - Web-based dashboard for easier interaction
- [ ] **More AI Models** - Support for Anthropic Claude, Google Gemini, Ollama(local)
- [ ] **Advanced Analytics** - Performance metrics and agent success rates  
- [ ] **Plugin System** - Custom tool development framework
- [ ] **Cloud Deployment** - Docker containers and cloud platform support
- [ ] **Batch Processing** - Handle multiple queries simultaneously

---

**Made with using CrewAI and Python**

*Transform your ideas into intelligent AI agent workflows*


