# API Key Setup Instructions

This project requires an Anthropic API key to function. **IMPORTANT: The API key has been removed from all source files for security.**

## Quick Setup

### Option 1: Environment Variable (Recommended)

**Windows (Command Prompt):**
```bash
set ANTHROPIC_API_KEY=your-actual-api-key-here
```

**Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY="your-actual-api-key-here"
```

**Linux/Mac:**
```bash
export ANTHROPIC_API_KEY=your-actual-api-key-here
```

### Option 2: .env File

1. Copy the template:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` file and replace `your-api-key-here` with your actual API key:
   ```
   ANTHROPIC_API_KEY=sk-ant-api03-your-actual-key-here
   ```

## Getting Your API Key

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in to your account
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key (starts with `sk-ant-api03-`)

## Security Notes

- **Never commit API keys to version control**
- **Use environment variables for production**
- **Keep your API key secure and private**
- **Regenerate keys if compromised**

## Running the Application

After setting up your API key:

```bash
# Main application
python main.py

# Streamlit web interface
streamlit run streamlit_app.py

# Run tests
python extra code/test_agentic_system.py
```

## Troubleshooting

If you see this error:
```
⚠️ ANTHROPIC_API_KEY environment variable is not set!
```

Make sure you've set the environment variable or created the `.env` file with your API key.
