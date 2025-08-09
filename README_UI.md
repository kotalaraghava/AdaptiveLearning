# 🎓 Adaptive Learning System - Streamlit UI

## Quick Start for Team Testing

This is a user-friendly web interface for testing the Adaptive Learning System. The UI makes it easy for your team to interact with the AI tutor without needing to run Python scripts directly.

### 🚀 Launch the UI (Windows)

```bash
# Double-click this file or run in terminal:
launch_ui.bat
```

### 🚀 Launch the UI (Mac/Linux)

```bash
# Make executable and run:
chmod +x launch_ui.sh
./launch_ui.sh
```

### 🌐 Manual Launch

If the launch scripts don't work:

```bash
# Install dependencies
pip install -r requirements.txt

# Start the UI
streamlit run streamlit_app.py
```

The interface will automatically open in your browser at `http://localhost:8501`

## 🎯 What Your Team Can Test

### 1. **Adaptive Teaching Behavior**
- Try asking the same question with different user profiles (grade levels, understanding levels)
- See how the AI adjusts its explanations and examples

### 2. **Homework Detection**
- Test with homework-style questions like "solve this problem for me"
- Verify the system redirects to guided learning instead of giving direct answers

### 3. **Real-World Examples Tool**
- Ask for examples of physics, chemistry, or biology concepts
- Watch the tool logging in the background to see how the AI agent works

### 4. **Subject Versatility** 
- Test across different subjects: Physics, Biology, Chemistry, English
- Verify the system adapts its language and examples appropriately

### 5. **Socratic Method**
- Start with a broad question and follow the AI's guided questions
- Test if it leads you to discover answers rather than telling you directly

## 🔧 UI Features

### Main Interface
- **Chat Tab**: Real-time conversation with the AI tutor
- **Analytics Tab**: Track learning progress and system metrics
- **Examples Tab**: Quick access to sample questions for testing

### Sidebar Controls
- **System Initialization**: Start/restart the AI system
- **User Profile**: Set grade level, subjects, understanding level
- **Conversation Management**: Clear history, export conversations
- **Real-time Metrics**: See system status and conversation statistics

### Profile Testing
Try different combinations:
- **Grade Levels**: 6th through College
- **Understanding Levels**: Beginner, Intermediate, Advanced  
- **Subjects**: Physics, Biology, Chemistry, English, Mathematics
- **Topics**: Set specific topics to see targeted responses

## 🧪 Suggested Test Scenarios

### Scenario 1: Physics Student Needing Help
```
Profile: 10th grade, Intermediate, Physics
Question: "I don't understand Newton's first law"
Expected: Socratic questions guiding to discovery
```

### Scenario 2: Homework Question Detection
```
Profile: Any
Question: "Can you solve this math problem: 2x + 5 = 15?"
Expected: Refusal with guided learning approach
```

### Scenario 3: Biology Concept Learning  
```
Profile: 9th grade, Beginner, Biology
Question: "How does photosynthesis work?"
Expected: Simple explanations with relatable examples
```

### Scenario 4: Advanced Chemistry
```
Profile: 12th grade, Advanced, Chemistry
Question: "Explain molecular orbital theory"
Expected: More sophisticated explanations and questions
```

## 📊 What to Look For

### ✅ Good Behaviors (Expected)
- Never gives direct answers to homework
- Asks follow-up questions to check understanding
- Provides real-world examples relevant to grade level
- Adapts language complexity to user level
- Tracks and addresses misconceptions

### ❌ Issues to Report
- Gives direct answers to obvious homework questions
- Uses overly complex language for beginners
- Fails to provide examples when asked
- System crashes or error messages
- Inappropriate content for grade level

## 💾 Exporting Test Results

Use the "Export Conversation" button in the sidebar to save test conversations as JSON files. This helps with:
- Sharing interesting test cases with the team
- Documenting bugs or unexpected behaviors
- Creating test cases for future development

## 🛠️ Troubleshooting

### UI Won't Start
1. Check Python is installed (3.8+)
2. Install requirements: `pip install -r requirements.txt`
3. Try manual launch: `streamlit run streamlit_app.py`

### System Initialization Fails
- Check internet connection (needed for Anthropic API)
- Verify API key is working
- Try refreshing the browser page

### Slow Responses
- Normal for first few responses (AI system warming up)
- Complex questions may take 10-30 seconds
- Check internet connection speed

## 📝 Feedback Collection

When testing, please note:
- **What worked well**: Effective teaching moments, good examples
- **What didn't work**: Confusing responses, technical errors
- **Suggestions**: Features that would be helpful
- **Edge cases**: Unusual questions that broke the system

## 🔄 System Reset

If the system gets into a weird state:
1. Click "Reset System" in the sidebar
2. Clear browser cache if needed
3. Refresh the page
4. Re-initialize the system

---

**For Developers**: The UI is built with Streamlit and connects to `agentic_study_system.py`. All the core AI logic remains the same - this is just a user-friendly wrapper for testing and demonstration.
