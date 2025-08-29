# 🤖 CrewAI Dynamic Agents

## CrewAI Dynamic Agent Creation System with MCP Integration

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![CrewAI](https://img.shields.io/badge/CrewAI-0.28.8+-green.svg)](https://github.com/crewAIInc/crewAI)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-orange.svg)](https://modelcontextprotocol.io/)

> **Intelligent AI agent orchestration system with flexible tool architecture - choose between embedded tools or powerful MCP-hosted microservices for dynamic agent creation.**

## 🚀 Overview

CrewAI Dynamic Agent Creation System is an advanced AI orchestration platform that analyzes user queries, decomposes them into specialized subtasks, and dynamically generates purpose-built AI agents. The system offers **dual tool architectures**: traditional embedded tools for simplicity, or scalable MCP (Model Context Protocol) servers for enterprise-grade performance.

### ✨ Key Features

* **🧠 Intelligent Query Analysis**: Principal agent breaks down complex queries into optimal subtasks
* **🏗️ Dynamic Agent Generation**: Auto-creates specialized agents with appropriate tools and expertise
* **🎛️ Flexible Tool Architecture**: Choose between embedded tools or MCP server-hosted tools
* **📚 RAG-Powered Knowledge Base**: Advanced document processing with reranking and entity extraction
* **🔧 Smart Tool Assignment**: Intelligently assigns tools based on task requirements
* **🌐 MCP Server Integration**: Scalable microservice architecture for tools
* **📊 Comprehensive Output**: Generates both JSON artifacts and standalone Python code
* **⚡ Interactive Interface**: User-friendly CLI with real-time feedback
* **🔄 Auto-Fallback**: Seamlessly falls back from MCP to embedded tools when needed

## 🏗️ Architecture

### **Hybrid Tool Architecture**

```mermaid
graph TD
A[User Query] --> B{Tool Mode Selection}
B -->|Embedded| C[Local Tools]
B -->|MCP| D[MCP Server]
B -->|Auto| E[Try MCP → Fallback to Embedded]
C --> F[Principal Agent]
D --> F
E --> F

F --> G[Query Analysis & Task Breakdown]
G --> H[Builder Agent]
H --> I[Generate Agent & Task Code]
I --> J[Dynamic Crew Creation]
J --> K[Execute Specialized Agents]
K --> L[Collect & Synthesize Results]
```

### **MCP Server Architecture**

```mermaid
graph TD
A[CrewAI Agents] --> B[MCP Client]
B --> C[Unified MCP Server]
C --> D[Web Search Tool]
C --> E[RAG Reranker Tool]
C --> F[Entity Extraction Tool]
C --> G[Code Docs Tool]

H[Your VectorDBSystem] --> E
I[DuckDuckGo API] --> D
J[CrewAI Docs] --> G
```

## 📂 Project Structure

```
crewai-dynamic-agents/
├── README.md
├── requirements.txt
├── setup.py
├── docker-compose.yml # MCP server deployment
├── .env.example # Environment configuration
├── main.py # Main app with tool selection
├── mcp_server/ # 🌐 MCP Server
│   ├── server.py # Unified tool server
│   ├── config.json # Server configuration
│   ├── Dockerfile # Container setup
│   └── requirements.txt # Server dependencies
├── mcp_client/ # 🔗 MCP Client
│   ├── client.py # Core MCP client
│   ├── tool_wrappers.py # CrewAI tool wrappers
│   ├── manager.py # Client manager
│   └── examples/ # Usage examples
├── src/
│   ├── agents/ # 🤖 Agent definitions
│   │   ├── principal_agent.py # Query analysis agent
│   │   └── builder_agent.py # Code generation agent
│   ├── tools/ # 🛠️ Embedded tools
│   │   ├── search_tool.py # Web search
│   │   ├── rag_reranker_tool.py # Document reranking
│   │   ├── entity_extraction_tool.py # NER
│   │   └── code_docs_tool.py # Documentation search
│   ├── core/ # ⚙️ Core system
│   │   ├── vector_db.py # Your VectorDBSystem
│   │   ├── dynamic_crew.py # Crew orchestration
│   │   └── crew_builder.py # Utility builders
│   ├── models/ # 📋 Data models
│   │   ├── agent_models.py # Agent specifications
│   │   └── task_models.py # Task outputs
│   └── utils/ # 🔧 Utilities
│       ├── file_utils.py # File operations
│       ├── logger.py # Logging setup
│       ├── string_utils.py # String processing
│       └── validation_utils.py # Data validation
├── config/
│   └── settings.py # System configuration
├── tests/
│   └── test_all_components.py # Comprehensive test suite
└── output/ # 📊 Generated artifacts
    ├── json/ # JSON outputs
    └── python/ # Generated Python code
```

---

## ⚙️ Installation

### **Quick Start**

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/crewai-dynamic-agents.git
cd crewai-dynamic-agents
```

2. **Create virtual environment**

```bash
python -m venv crewai_env
source crewai_env/bin/activate # Linux/Mac
crewai_env\Scripts\activate # Windows
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Configure environment**

```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key

### **For MCP Server (Optional)**

5. **Install Docker (for MCP server)**
   Install Docker Desktop or Docker Engine

6. **Start MCP server**

```bash
export OPENAI_API_KEY="your-key"
docker-compose up -d
```

---

## ▶️ Usage

### **Interactive Mode**

```bash
python main.py
```

**Tool Selection Menu:**

```
🔧 Tool Selection Mode
🏠 Embedded Tools (Local, No MCP server needed)
🌐 MCP Tools (Requires MCP server running)
🔄 Auto (Try MCP, fallback to embedded)
Select tool mode (1-3): 3
```

### **Command Line Options**

```bash
# Force embedded tools
python main.py --tool-mode embedded --no-interactive

# Force MCP tools
python main.py --tool-mode mcp --mcp-endpoint http://localhost:8000

# Auto mode (recommended)
python main.py --tool-mode auto
```

### **Environment Variables**

```bash
export TOOL_MODE=auto # embedded, mcp, or auto
export MCP_SERVER_ENDPOINT=http://localhost:8000
export OPENAI_API_KEY=your_key_here
python main.py
```

---

## 🚀 Deployment Options

### **Local Development**

```bash
# Embedded tools only
python main.py --tool-mode embedded

# With MCP server
docker-compose up -d
python main.py --tool-mode mcp
```

### **Production (Docker)**

```bash
# Start all services
docker-compose up -d --scale crewai-unified-server=3

# Monitor
docker-compose logs -f

# Update
docker-compose pull && docker-compose up -d
```

### **Cloud Deployment**

```bash
# AWS ECS
aws ecs create-service --cli-input-json file://deployment/aws/ecs-service.json

# Kubernetes
kubectl apply -f deployment/kubernetes/

# Azure Container Instances
az container create --resource-group myRG --file deployment/azure/
```

---

## 💡 Example Workflows

### **1. Market Research Query**

```
🔍 [MCP-powered] Enter your query: Analyze cryptocurrency market trends for Q4 2024 and identify investment opportunities

🚀 Processing query with MCP-powered tools...
🔄 Principal Agent: Breaking down into 3 subtasks...
🏗️ Builder Agent: Generating specialized agents...
⚡ Executing: CryptoAnalystAgent, TrendResearcherAgent, InvestmentAdvisorAgent
✅ Query processed successfully!
```

### **2. Technical Analysis**

```
🔍 [embedded] Enter your query: Review latest Python web frameworks and create comparison report

🚀 Processing query with embedded tools...
🔄 Principal Agent: Creating 2 specialized subtasks...
🏗️ Builder Agent: Generating FrameworkAnalystAgent, ReportGeneratorAgent...
✅ Analysis complete! Check output/ folder.
```

### **3. Adding Documents**

```
🔍 Enter your query: add data/research_paper_2024.pdf

📄 Adding document: data/research_paper_2024.pdf
✅ Document added successfully to vector database!
```

---

## 📊 Output Examples

### **Generated JSON Analysis**

```json
{
  "topic": "Cryptocurrency Market Analysis Q4 2024",
  "summary": "Comprehensive analysis requiring market data, trend analysis, and investment recommendations",
  "subtasks": [
    {
      "task": "Research current cryptocurrency market data and trends",
      "assigned_to": "CryptoDataAnalystAgent",
      "assigned_tools": ["web_search", "rag_query"],
      "role_of_agent": "Cryptocurrency Data Analyst",
      "output_format": "Market data summary with key metrics"
    }
  ],
  "using": "MCP-powered tools"
}
```

### **Generated Python Code**

```python
# Auto-generated specialized agents
crypto_data_analyst_agent = Agent(
    role="Cryptocurrency Data Analyst",
    goal="Research and analyze current cryptocurrency market data",
    backstory="Expert in cryptocurrency markets and data analysis",
    tools=[web_search_tool, rag_query_tool],
    verbose=True
)

crypto_analysis_task = Task(
    description="Research current cryptocurrency market trends for Q4 2024",
    expected_output="Comprehensive market analysis with data and insights",
    agent=crypto_data_analyst_agent,
    output_pydantic=AgenticOutputModel
)
```

---

## 🧪 Testing

### **Run Test Suite**

```bash
# All tests
python tests/test_all_components.py

# Specific tests
python -m unittest tests.test_all_components.TestCrewAIComponents.test_principal_agent_creation

# With verbose output
python -m unittest -v tests.test_all_components
```

### **Test MCP Server**

```bash
# Test server endpoints
curl -X POST http://localhost:8000/tools/web_search \
-H "Content-Type: application/json" \
-d '{"query": "test search"}'

# Server status
curl -X POST http://localhost:8000/tools/get_server_status \
-H "Content-Type: application/json" \
-d '{}'
```

---

## 🎯 Performance Comparison

| Feature              | Embedded Tools | MCP Tools       |
| -------------------- | -------------- | --------------- |
| **Setup Complexity** | ✅ Simple       | 🔧 Moderate     |
| **Scalability**      | 📊 Limited     | 🚀 High         |
| **Resource Usage**   | 💡 Low         | ⚡ Efficient     |
| **Tool Sharing**     | ❌ No           | ✅ Yes           |
| **Cloud Ready**      | 🏠 Local only  | ☁️ Full support |
| **Monitoring**       | 📋 Basic       | 📊 Advanced     |
| **Auto-scaling**     | ❌ No           | ✅ Yes           |

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. **Fork the repository**
2. **Create a feature branch**

```bash
git checkout -b feature/amazing-feature
```

3. **Make changes and test**

```bash
python tests/test_all_components.py
```

4. **Commit your changes**

```bash
git commit -m "Add amazing feature"
```

5. **Push and create PR**

```bash
git push origin feature/amazing-feature
```

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

* **[CrewAI](https://github.com/crewAIInc/crewAI)** - Multi-agent framework
* **[LangChain](https://github.com/hwchase17/langchain)** - LLM application framework
* **[OpenAI](https://openai.com/)** - Language model APIs
* **[Chroma](https://github.com/chroma-core/chroma)** - Vector database
* **[Model Context Protocol](https://modelcontextprotocol.io/)** - Tool integration standard

## 📞 Support

* **Documentation**: Check the inline code documentation
* **Issues**: [GitHub Issues](https://github.com/yourusername/crewai-dynamic-agents/issues)
* **Discussions**: [GitHub Discussions](https://github.com/yourusername/crewai-dynamic-agents/discussions)

## 🗺️ Roadmap

* [ ] **Web Dashboard** - React-based GUI for easier interaction
* [ ] **More AI Models** - Support for Anthropic Claude, Google Gemini, Ollama (local)
* [ ] **Advanced Analytics** - Performance metrics and agent success rates
* [ ] **Plugin Ecosystem** - Custom tool development framework
* [ ] **Multi-Cloud Deployment** - AWS, Azure, GCP deployment templates
* [ ] **Batch Processing** - Handle multiple queries simultaneously
* [ ] **Agent Templates** - Pre-built agent configurations for common use cases
* [ ] **Real-time Collaboration** - Multi-user agent sharing and collaboration

---

**Made with ❤️ using CrewAI, MCP, and Python**

*Transform your ideas into intelligent AI agent workflows with flexible architecture*
