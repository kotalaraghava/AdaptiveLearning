# Agentic Adaptive Learning System

## Overview

This is an advanced adaptive learning system built with LlamaIndex that implements the ChatGPT Study Mode principles through an agentic architecture. The system uses multiple specialized agents and tools to provide personalized, Socratic-method-based tutoring that guides students to discover answers rather than providing direct solutions.

## Key Features

### 🎯 Study Mode Compliance
- **Never gives direct answers** to homework or problems
- **Guides discovery** through Socratic questioning
- **Builds on existing knowledge** to scaffold learning
- **Checks understanding** before moving forward
- **Adapts difficulty** based on student responses

### 🤖 Multi-Agent Architecture
- **Orchestrator Agent**: Main decision-maker using Claude-3.5-Sonnet
- **Teaching Agent**: Specialized in pedagogical approaches  
- **Assessment Agent**: Evaluates understanding using Claude-3-Opus
- **Content Agent**: Retrieves subject-specific content using Claude-3-Haiku

### 🛠️ Comprehensive Tool Ecosystem
- **User Profile Management**: Tracks learning progress and preferences
- **Assessment Tools**: Real-time understanding evaluation
- **Teaching Tools**: Socratic question generation and guided explanations
- **Content Tools**: Subject-specific examples and prerequisites

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   ORCHESTRATOR AGENT                        │
│           (Claude-3.5-Sonnet for reasoning)                │
│  - Enforces study mode rules                               │
│  - Manages conversation flow                               │
│  - Coordinates other agents                                │
└─────────────────┬───────────────────────────────────────────┘
                  │
    ┌─────────────┼─────────────┐
    │             │             │
┌───▼────┐   ┌───▼────┐   ┌───▼────┐
│TEACHING│   │ASSESSMENT│  │CONTENT │
│ AGENT  │   │  AGENT   │  │ AGENT  │
│(Sonnet)│   │ (Opus)   │  │(Haiku) │
└────────┘   └─────────┘   └────────┘
     │            │            │
┌────▼────────────▼────────────▼────┐
│           TOOL ECOSYSTEM          │
│  - User Profiling                │
│  - Understanding Assessment       │
│  - Socratic Questioning          │
│  - Content Retrieval             │
└───────────────────────────────────┘
```

## Installation

### 1. Quick Setup
```bash
# Run the setup script
python setup.py
```

### 2. Manual Installation
```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variable (optional)
export ANTHROPIC_API_KEY="your-api-key-here"
```

### 3. Verify Installation
```bash
# Test the system
python test_agentic_system.py
```

## Usage

### Basic Usage
```bash
python main.py
```

### Available Commands
- `help` - Show available commands
- `summary` - View learning progress
- `profile` - Display user profile
- `quit` - Exit the system

### Example Interactions

#### ❌ What NOT to expect (violates study mode):
```
Student: "What's the answer to this physics problem?"
System: "The answer is 50 meters" ← WRONG
```

#### ✅ What to expect (follows study mode):
```
Student: "What's the answer to this physics problem?"
System: "I'd love to help you work through this! What do you think 
         the first step might be? What information are you given?"
```

## System Components

### 1. User Profile Management
```python
UserProfile:
- grade_level: Student's current grade
- subjects_of_interest: Preferred subjects
- understanding_level: Beginner/Intermediate/Advanced
- misconceptions: Tracked incorrect beliefs
- strengths: Identified strong areas
```

### 2. Conversation State
```python
ConversationState:
- current_session_topic: Active learning topic
- questions_asked: History of Socratic questions
- understanding_score: Real-time comprehension level
- next_teaching_strategy: Adaptive approach selection
```

### 3. Available Tools

#### User Management Tools
- `get_user_profile()`: Retrieve current learning state
- `update_user_profile()`: Update student information
- `track_misconceptions()`: Record incorrect beliefs

#### Teaching Tools
- `generate_socratic_question()`: Create guided discovery questions
- `create_guided_explanation()`: Build scaffolded explanations
- `suggest_practice_activity()`: Recommend interactive exercises

#### Assessment Tools
- `evaluate_understanding()`: Analyze student responses
- `check_homework_policy()`: Detect and redirect homework requests

#### Content Tools
- `get_subject_prerequisites()`: Find foundational concepts
- `find_real_world_examples()`: Locate relatable applications

## Supported Subjects

- **Physics**: Mechanics, thermodynamics, waves, etc.
- **Biology**: Cell biology, genetics, ecology, etc.
- **Chemistry**: Atomic structure, bonding, reactions, etc.
- **English**: Literature analysis, writing, grammar, etc.
- **Mathematics**: Algebra, geometry, calculus, etc.

## Study Mode Rules (Strictly Enforced)

### Core Principles
1. **Guide, don't solve**: Help students discover answers
2. **Build on knowledge**: Connect new concepts to existing understanding
3. **One question at a time**: Avoid overwhelming students
4. **Check understanding**: Verify comprehension before proceeding
5. **Vary approach**: Mix explanations, questions, and activities

### Homework Detection
The system automatically detects homework requests and redirects to guided learning:
- Monitors for keywords like "solve this", "what's the answer"
- Responds with scaffolding questions instead of solutions
- Helps students develop problem-solving skills

## Testing

### Automated Tests
```bash
python test_agentic_system.py
```

Tests include:
- Physics problem-solving (homework detection)
- Biology conceptual learning
- Tool functionality verification
- Adaptive behavior across difficulty levels
- Misconception tracking

### Interactive Demo
```bash
python test_agentic_system.py
# Choose 'y' for interactive demo
```

## Configuration

### Environment Variables
```bash
# Required
ANTHROPIC_API_KEY=your-api-key-here

# Optional
DEFAULT_MODEL=claude-3-5-sonnet-20241022
DEBUG=False
VERBOSE_AGENTS=False
```

### Model Selection
- **Orchestrator**: Claude-3.5-Sonnet (complex reasoning)
- **Assessment**: Claude-3-Opus (nuanced evaluation)
- **Content**: Claude-3-Haiku (fast retrieval)
- **Teaching**: Claude-3.5-Sonnet (pedagogical expertise)

## Troubleshooting

### Common Issues

#### Import Errors
```bash
# Upgrade LlamaIndex
pip install --upgrade llama-index llama-index-llms-anthropic

# Install missing dependencies
pip install anthropic pydantic typing-extensions
```

#### API Key Issues
```bash
# Check if key is set
echo $ANTHROPIC_API_KEY

# Set in current session
export ANTHROPIC_API_KEY="your-key-here"
```

#### Memory Issues
- Reduce token limits in `ChatMemoryBuffer.from_defaults()`
- Clear conversation history periodically
- Use shorter context windows for complex topics

## Development

### Adding New Tools
```python
def new_tool_function(param: str) -> str:
    """Tool description"""
    # Implementation
    return result

# Register as FunctionTool
tool = FunctionTool.from_defaults(
    fn=new_tool_function,
    name="new_tool",
    description="What this tool does"
)
```

### Extending Subjects
1. Add new subject to `Subject` enum
2. Update tool prompts for subject-specific content
3. Add subject-specific prerequisites and examples
4. Test with sample conversations

### Customizing Agents
- Modify system prompts in `_setup_agents()`
- Adjust model selection for different use cases
- Add specialized agents for specific domains

## Contributing

1. Follow the existing code structure
2. Maintain study mode compliance in all features
3. Add tests for new functionality
4. Update documentation for changes

## License

This project follows educational use guidelines and is designed for learning purposes.

---

**Remember**: This system is designed to help students learn, not to do their work for them. It strictly follows educational best practices to promote genuine understanding and skill development.
