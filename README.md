# TBO-B2B-Copilot

A multi-agent AI system that automates B2B travel deal workflows for travel agents. It orchestrates specialized agents to search inventory, calculate pricing, verify compliance, and generate quotes.

## What It Does

The system uses a supervisor-worker architecture to handle travel agent requests:

- **Inventory Scout**: Searches hotel and flight inventory based on traveler profiles
- **Revenue Manager**: Calculates pricing and markups to maximize profit margins
- **Policy Guardian**: Verifies cancellation policies and compliance rules
- **Docu Bot**: Generates commercial quotes and booking documents

## How It Works

1. Supervisor analyzes the user request
2. Routes to the appropriate worker agent
3. Worker executes the task and updates shared state
4. Supervisor decides next step (continue or finish)
5. Loop repeats until workflow is complete

## Setup

```bash
# Install dependencies
pip install langraph langchain langchain-google-genai python-dotenv pydantic

# Create .env file with your API key
echo "GOOGLE_API_KEY=your_gemini_api_key" > .env

# Run the agent
python3 graph.py
```

## Project Structure

- `graph.py`: Main workflow orchestrator
- `superviser_node.py`: Routing and decision logic
- `workers.py`: Individual agent implementations
- `tools.py`: TBO API client and utilities
- `Models/`: Data models for state, profiles, and inventory
- `notebook/`: Test notebooks for exploration

## Key Features

- Built with LangGraph for reliable agentic workflows
- Structured output using Pydantic models
- Maintains conversation history and traveler profiles
- Handles complex multi-step workflows automatically
