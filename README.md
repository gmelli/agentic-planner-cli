# Agentic Planner CLI

A demonstration of **AI-driven goal decomposition** using local language models. Shows how AI can autonomously break down natural language goals into executable action sequences, then orchestrate tools to achieve them - with no external AI API (the web search goes to DuckDuckGo).

## What This Demonstrates

- **Agentic Planning**: AI autonomously decides what steps to take and which tools to use
- **Goal Decomposition**: Converts "explain quantum computing to me" → search + summarize actions  
- **Local AI Pipeline**: Both models run on local hardware (Flan-T5 + DistilBART)
- **Transparent Reasoning**: `--explain` mode shows how AI breaks down goals into steps
- **Tool Orchestration**: AI coordinates multiple tools (search → summarization) with context flow

## Features

- **No External AI APIs**: The models run locally in Docker; the search calls DuckDuckGo
- **Conversational Input**: Natural language goals like "help me understand machine learning"  
- **Professional Output**: Clean formatting suitable for technical demonstrations
- **Multiple Modes**: Basic, verbose, and explain

## Quick Start

### Prerequisites

- Docker installed on your system
- **Memory**: not measured; if a run stops for lack of it, give Docker 4GB
- **Disk**: the two models alone are about 1.5 GB to download; the image with the Python packages is larger (not measured)

### Build and Run

1. **Clone the repository**:
   ```bash
   git clone https://github.com/gmelli/agentic-planner-cli
   cd agentic-planner-cli
   ```

2. **Build the Docker image**:
   ```bash
   docker build -t agentic-planner-cli .
   ```

3. **Run the tool**:
   ```bash
   docker run --rm agentic-planner-cli "explain quantum computing to me"
   ```

## Usage Examples

### Individual Commands

```bash
# Conversational research requests
docker run --rm agentic-planner-cli "explain quantum computing to me"
docker run --rm agentic-planner-cli "help me understand machine learning"
docker run --rm agentic-planner-cli "what should I know about blockchain"

# Show AI reasoning with explain mode
docker run --rm agentic-planner-cli "teach me about neural networks" --explain

# Name a model profile (both run the same models; --verbose prints the name)
docker run --rm agentic-planner-cli "give me an overview of artificial intelligence" --model-profile lite --verbose

# Verbose output shows all execution details
docker run --rm agentic-planner-cli "summarize edge computing for beginners" --verbose
```

### Interactive Demo Script

For a guided demonstration with clear separation between examples:

```bash
# Run interactive demo with explanations
./run-samples.sh
```

This script runs each example with:
- Clear headers and separators
- Pause between demonstrations  
- Explanations of what each sample showcases
- Professional output formatting
- A count of the samples that failed, and a non-zero exit code if any did

## Command Line Options

- `goal`: The goal you want to achieve (required)
- `--max-steps N`: Maximum number of steps to execute (default: 10)
- `--verbose, -v`: Enable verbose output showing planning and execution details
- `--explain`: Show how the AI decomposes the goal, and the timing (it does not turn on `--verbose`)
- `--model-profile {lite|full}`: A profile name (default: full). Both run the same models with the same settings; the choice changes only a line that `--verbose` prints

The exit code is 0 when no step failed (a search that finds nothing is not a failure); 1 when a search or a summary failed, the goal or a `--max-steps` below 1 was refused, or the program could not run; 2 when the command line could not be read.

## Available Tools

The planner can use these built-in tools:

- **search_web(query)**: Searches the web using DuckDuckGo API
- **summarize_text(text)**: Generates a concise summary using DistilBART

## Sample Outputs

### Planning Quality Comparison

**DistilGPT-2 (Previous)**:
```
Goal: "Research quantum computing trends"
Plan: "search_web(latest news) summarize_text(search results)"
Issues: Generic "latest news" regardless of goal, poor instruction following
```

**Flan-T5-Small (Current)**:
```
Goal: "Research quantum computing trends"
Plan: "Step 1: search_web(quantum computing trends research)
       Step 2: summarize_text(search results)"
Improvements: Goal-specific queries, structured step format, reliable parsing
```

### Execution Example

The lines the program prints for this command when planning works and the plan is a search and then a summary. What is in `<...>`, the clock times and the durations differ from run to run, and the libraries may print warnings above them.

```
$ docker run --rm agentic-planner-cli "explain quantum computing to me" --explain

[REASONING] AI Planning Process:
[GOAL] Original goal: 'explain quantum computing to me'
[EXTRACT] Search terms: 'quantum computing'
[GENERATE] Flan-T5 output: '<the planning model's text>'
[PARSE] Converted to executable steps
[<time>] [agentic_planner] [INFO] Step 1: search_web executed in <n>ms, output: <n> chars
[<time>] [agentic_planner] [INFO] Step 2: summarize_text executed in <n>ms, output: <n> chars

[PERFORMANCE] Execution Breakdown:
   Planning: <n>ms (<n>%)
   Execution: <n>ms (<n>%)
   Total: <n>ms

============================================================
GOAL: explain quantum computing to me
============================================================
Step 1 result:
<what the search returned: "Abstract: ..." and the like, or "No detailed results found for ...">

Step 2 result:
<the summary>
============================================================
AGENTIC PLANNING COMPLETE
============================================================
```

If a search or a summary fails, the last lines are `AGENTIC PLANNING FAILED` with the failed steps instead.

## Extending the CLI

### Adding New Tools

The tool system uses a simple plugin pattern. To add a new tool:

1. **Add the tool method** to `tools.py`:
```python
def my_new_tool(self, argument: str) -> str:
    """Your tool implementation."""
    return "tool result"
```

2. **Register in execute_tool()** method:
```python
def execute_tool(self, tool_name: str, argument: str) -> str:
    if tool_name == "my_new_tool":
        return self.my_new_tool(argument)
    # ... existing tools
```

3. **Update the planner** to recognize your tool in `planner.py` `_parse_steps()`:
```python
if 'my_new_tool' in line.lower():
    steps.append({'tool': 'my_new_tool', 'argument': extracted_argument})
```

### Tool Requirements

- **Input**: Single string argument
- **Output**: String result (for chaining between steps)
- **Error handling**: Don't raise exceptions; return the message as `ToolError("...")`, a string that marks the step as failed
- **Context**: Access previous results via `self.context` in executor

### Available Tool Slots

The current architecture supports these tool categories:
- **Information retrieval**: search_web, search_local, fetch_data
- **Processing**: summarize_text, translate_text, analyze_sentiment  
- **Output**: save_file, send_notification, format_report

## Development

### Local Development

1. Install dependencies:
   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt pytest
   ```

2. Run tests (the integration tests need Docker and the internet):
   ```bash
   python -m pytest tests/ -v
   ```

3. Run locally:
   ```bash
   python main.py "your goal here" --verbose
   ```

### Testing

The project includes both unit tests (mocked) and integration tests (real APIs):

```bash
# Fast unit tests (offline, mocked dependencies)
python -m pytest tests/test_*.py -v -k "not integration"

# Integration tests (real API calls, Docker required)
python -m pytest tests/test_integration.py -v

# All tests
python -m pytest tests/ -v
```

#### Testing Strategy

**Unit Tests** (`test_planner.py`, `test_tools.py`, `test_main.py`, `test_failures.py`):
- **Model Mocking**: Mock `transformers.pipeline` to avoid model downloads during CI
- **Network Mocking**: Mock `requests.get` for predictable API responses
- **Coverage**: Test success/failure scenarios for all components
- **CI-Friendly**: Run offline, no external dependencies

**Integration Tests** (`test_integration.py`):
- **Real API calls**: Test actual DuckDuckGo API responses and field priority
- **Docker end-to-end**: Verify complete containerized workflow
- **README validation**: Ensure documented examples actually work
- **Performance**: Verify acceptable response times under real conditions

#### Why Both Are Needed

The DuckDuckGo API parsing bug demonstrated the gap between unit and integration testing:
- **Unit tests**: Caught logic errors but missed API field priority (`Answer` vs `Abstract`)
- **Integration tests**: Would have caught "No detailed results found" failures immediately

Example of real API testing in `test_integration.py`:
```python
def test_api_quantum_computing_response(self):
    # Makes real API call to verify field structure
    response = requests.get(self.api_url, params={'q': 'quantum computing'})
    data = response.json()
    self.assertTrue(data.get('Abstract'))  # Real API behavior
    self.assertFalse(data.get('Answer'))   # Catches field priority bugs
```

## Resource Requirements

### System Requirements
- **RAM**: not measured; give Docker 4GB if a run stops for lack of memory
- **CPU**: Any modern x86_64 or ARM64 processor
- **Disk**: about 1.5 GB of model downloads, plus the Python packages and the image (not measured)
- **Network**: Internet connection for initial model download and web search

### Model Details
Parameter counts and file sizes are from the models' public file lists.
- **Flan-T5-Small**: 77M parameters, 308 MB download (planning)
- **DistilBART-CNN**: 306M parameters, 1.2 GB download (summarization)  
- **Total**: 383M parameters, about 1.5 GB of model files

### Performance Expectations
- **First run**: 2-4 minutes (model downloads)
- **Subsequent runs**: 10-30 seconds per query
- **CPU**: Runs on the CPU (no GPU required)

## Troubleshooting

- **Model fails to load**: Check internet connection. Models download automatically on first run.
- **Docker build fails**: Ensure sufficient disk space (the model files alone are about 1.5 GB).
- **Out of memory**: Increase Docker memory allocation to 4GB.
- **Search returns no results**: DuckDuckGo API may be rate-limited. Try simpler queries or wait a few minutes.

## Architecture

- **planner.py**: Planner class that uses Flan-T5-Small to break goals into actionable steps
- **tools.py**: Implementation of search_web (DuckDuckGo) and summarize_text (DistilBART) tools
- **main.py**: CLI entry point and Executor class for running planned steps

## References

This implementation draws from research in agentic AI systems and command-line interface design:

1. **Agentic Planning CLI Tool** - Conceptual framework and design principles  
   https://www.gabormelli.com/RKB/Agentic_Planning_CLI_Tool

2. **Command-Line Interface** - Foundational CLI design concepts  
   https://www.gabormelli.com/RKB/CLI-based_Program

3. **Agentic CLI Tools Compared** - Contemporary analysis of AI-powered CLI tools  
   https://research.aimultiple.com/agentic-cli

## License

MIT

## Educational Purpose

This tool demonstrates **agentic AI concepts** for learning and experimentation:

**What it teaches:**
- How AI can plan and execute multi-step tasks autonomously
- The difference between simple Q&A and agentic behavior  
- Local AI deployment, with no cloud AI service
- Transparent AI reasoning and decision-making processes

**What it's NOT:**
- A production AI assistant (use ChatGPT, Claude, etc. for real work)
- A replacement for specialized tools (use proper search engines, research databases)
- Suitable for critical decisions (it's a demonstration, not a business tool)

**Perfect for:**
- Understanding agentic AI architecture
- Technical presentations and demos
- Educational workshops on local AI deployment
- Experimenting with AI planning concepts