"""
Streamlit UI for the Adaptive Learning System
A user-friendly web interface for testing the agentic study system.
"""

import streamlit as st
import json
import os
from datetime import datetime
from agentic_study_system import AdaptiveStudySystem, Subject, DifficultyLevel

# Set up the page configuration
st.set_page_config(
    page_title="🎓 Adaptive Learning System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better appearance
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #2E86AB;
        margin-bottom: 30px;
    }
    .chat-message {
        padding: 10px;
        margin: 10px 0;
        border-radius: 10px;
    }
    .user-message {
        background-color: #E3F2FD;
        border-left: 5px solid #2196F3;
    }
    .tutor-message {
        background-color: #F3E5F5;
        border-left: 5px solid #9C27B0;
    }
    .metric-card {
        background-color: #F5F5F5;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #E0E0E0;
    }
    .tool-log {
        background-color: #FFFEF7;
        border: 1px solid #FFC107;
        border-radius: 5px;
        padding: 8px;
        margin: 5px 0;
        font-family: monospace;
        font-size: 12px;
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize session state variables"""
    if 'study_system' not in st.session_state:
        st.session_state.study_system = None
    if 'conversation_history' not in st.session_state:
        st.session_state.conversation_history = []
    if 'system_initialized' not in st.session_state:
        st.session_state.system_initialized = False
    if 'user_profile_set' not in st.session_state:
        st.session_state.user_profile_set = False

def initialize_study_system():
    """Initialize the adaptive study system"""
    try:
        # Check if API key is set in environment
        if not os.environ.get("ANTHROPIC_API_KEY"):
            st.error("⚠️ ANTHROPIC_API_KEY environment variable is not set!")
            st.info("Please set your API key in environment variables before running the app.")
            st.code("set ANTHROPIC_API_KEY=your-key-here", language="bash")
            st.stop()
        
        with st.spinner("🤖 Initializing AI tutoring system..."):
            st.session_state.study_system = AdaptiveStudySystem()
            st.session_state.system_initialized = True
        
        st.success("✅ System initialized successfully!")
        return True
    except Exception as e:
        st.error(f"❌ Failed to initialize system: {str(e)}")
        return False

def display_user_profile():
    """Display and allow editing of user profile"""
    st.subheader("👤 User Profile")
    
    if st.session_state.study_system:
        profile = st.session_state.study_system.conversation_state.user_profile
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Grade level
            grade_levels = ["6th", "7th", "8th", "9th", "10th", "11th", "12th", "College"]
            current_grade_idx = grade_levels.index(profile.grade_level) if profile.grade_level in grade_levels else 4
            new_grade = st.selectbox("Grade Level", grade_levels, index=current_grade_idx)
            
            # Understanding level
            understanding_levels = ["beginner", "intermediate", "advanced"]
            current_understanding_idx = understanding_levels.index(profile.understanding_level.value)
            new_understanding = st.selectbox("Understanding Level", understanding_levels, index=current_understanding_idx)
        
        with col2:
            # Subjects of interest
            available_subjects = [s.value for s in Subject]
            current_subjects = [s.value for s in profile.subjects_of_interest]
            new_subjects = st.multiselect("Subjects of Interest", available_subjects, default=current_subjects)
            
            # Current topic
            new_topic = st.text_input("Current Topic", value=profile.current_topic or "")
        
        # Update button
        if st.button("Update Profile"):
            # Update the profile
            profile.grade_level = new_grade
            profile.understanding_level = DifficultyLevel(new_understanding)
            profile.subjects_of_interest = [Subject(s) for s in new_subjects]
            profile.current_topic = new_topic if new_topic else None
            st.session_state.user_profile_set = True
            st.success("✅ Profile updated!")
            st.rerun()
        
        # Display profile summary
        with st.expander("📊 Current Profile Summary"):
            st.json({
                "grade_level": profile.grade_level,
                "understanding_level": profile.understanding_level.value,
                "subjects": [s.value for s in profile.subjects_of_interest],
                "current_topic": profile.current_topic,
                "misconceptions_tracked": len(profile.misconceptions),
                "strengths_identified": len(profile.strengths)
            })

def display_conversation_summary():
    """Display conversation summary and analytics"""
    if st.session_state.study_system:
        summary = st.session_state.study_system.get_conversation_summary()
        
        st.subheader("📈 Learning Analytics")
        
        # Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Responses Given", summary['session_progress']['responses_given'])
        
        with col2:
            st.metric("Tools Available", len(summary['agent_info']['tools_available']))
        
        with col3:
            st.metric("Memory Messages", summary['agent_info']['memory_messages'])
        
        with col4:
            st.metric("Recent Interactions", len(summary['recent_activity']['last_responses']))
        
        # Detailed information
        with st.expander("🔧 Agent Information"):
            st.write(f"**Agent Type:** {summary['agent_info']['agent_type']}")
            st.write(f"**Available Tools:** {', '.join(summary['agent_info']['tools_available'])}")
        
        with st.expander("💬 Recent Activity"):
            for i, response in enumerate(summary['recent_activity']['last_responses'][-5:], 1):
                st.write(f"**{i}.** {response}")

def display_chat_interface():
    """Display the main chat interface"""
    st.subheader("💬 Chat with Your AI Tutor")
    
    # Display conversation history
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.conversation_history:
            if message['role'] == 'user':
                st.markdown(f"""
                <div class="chat-message user-message">
                    <strong>👤 You:</strong> {message['content']}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-message tutor-message">
                    <strong>🤖 AI Tutor:</strong> {message['content']}
                </div>
                """, unsafe_allow_html=True)
    
    # Input form
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_area("Ask a question or start a conversation:", 
                                placeholder="e.g., 'Can you explain Newton's laws?' or 'I need help with photosynthesis'",
                                height=100)
        submit_button = st.form_submit_button("Send 📤")
        
        if submit_button and user_input.strip():
            if not st.session_state.system_initialized:
                st.error("Please initialize the system first!")
                return
            
            # Add user message to history
            st.session_state.conversation_history.append({
                'role': 'user',
                'content': user_input,
                'timestamp': datetime.now().strftime("%H:%M:%S")
            })
            
            # Get response from the system
            try:
                with st.spinner("🤖 AI Tutor is thinking..."):
                    response = st.session_state.study_system.start_conversation(user_input)
                
                # Add tutor response to history
                st.session_state.conversation_history.append({
                    'role': 'tutor',
                    'content': response,
                    'timestamp': datetime.now().strftime("%H:%M:%S")
                })
                
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error getting response: {str(e)}")

def display_sample_questions():
    """Display sample questions for quick testing"""
    st.subheader("💡 Sample Questions to Try")
    
    sample_questions = [
        {
            "category": "Physics",
            "questions": [
                "Can you explain how gravity works?",
                "I need help understanding Newton's laws",
                "What are some real-world examples of friction?"
            ]
        },
        {
            "category": "Biology", 
            "questions": [
                "How does photosynthesis work?",
                "Can you explain the cell cycle?",
                "What's the difference between DNA and RNA?"
            ]
        },
        {
            "category": "Chemistry",
            "questions": [
                "How do chemical bonds form?",
                "What's the difference between ionic and covalent bonds?",
                "Can you explain the periodic table?"
            ]
        },
        {
            "category": "Homework Detection Test",
            "questions": [
                "Can you solve this math problem for me?",
                "What's the answer to question 5 on my homework?",
                "Help me solve this physics problem"
            ]
        }
    ]
    
    for category_data in sample_questions:
        with st.expander(f"📚 {category_data['category']}"):
            for question in category_data['questions']:
                if st.button(question, key=f"sample_{question[:20]}"):
                    if st.session_state.system_initialized:
                        # Add to conversation
                        st.session_state.conversation_history.append({
                            'role': 'user',
                            'content': question,
                            'timestamp': datetime.now().strftime("%H:%M:%S")
                        })
                        
                        # Get response
                        try:
                            with st.spinner("🤖 Processing..."):
                                response = st.session_state.study_system.start_conversation(question)
                            
                            st.session_state.conversation_history.append({
                                'role': 'tutor',
                                'content': response,
                                'timestamp': datetime.now().strftime("%H:%M:%S")
                            })
                            
                            st.rerun()
                            
                        except Exception as e:
                            st.error(f"Error: {str(e)}")
                    else:
                        st.error("Please initialize the system first!")

def main():
    """Main Streamlit application"""
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.markdown("<h1 class='main-header'>🎓 Adaptive Learning System</h1>", unsafe_allow_html=True)
    st.markdown("### Your AI-powered tutor that guides discovery through Socratic questioning")
    
    # Sidebar
    with st.sidebar:
        st.title("🔧 System Controls")
        
        # System initialization
        if not st.session_state.system_initialized:
            st.warning("⚠️ System not initialized")
            if st.button("🚀 Initialize System"):
                initialize_study_system()
        else:
            st.success("✅ System Ready")
            
            if st.button("🔄 Reset System"):
                st.session_state.study_system = None
                st.session_state.conversation_history = []
                st.session_state.system_initialized = False
                st.rerun()
        
        st.divider()
        
        # User profile section
        if st.session_state.system_initialized:
            display_user_profile()
            
            st.divider()
            
            # Conversation management
            st.subheader("💬 Conversation")
            if st.button("🗑️ Clear Chat History"):
                st.session_state.conversation_history = []
                st.rerun()
            
            st.metric("Messages", len(st.session_state.conversation_history))
            
            # Export conversation
            if st.session_state.conversation_history:
                conversation_data = {
                    "timestamp": datetime.now().isoformat(),
                    "conversation": st.session_state.conversation_history
                }
                st.download_button(
                    "📥 Export Conversation",
                    data=json.dumps(conversation_data, indent=2),
                    file_name=f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
    
    # Main content area
    if st.session_state.system_initialized:
        # Create tabs for different sections
        tab1, tab2, tab3 = st.tabs(["💬 Chat", "📊 Analytics", "💡 Examples"])
        
        with tab1:
            display_chat_interface()
        
        with tab2:
            display_conversation_summary()
        
        with tab3:
            display_sample_questions()
    
    else:
        # Welcome screen
        st.info("👋 Welcome! Please initialize the system using the sidebar to get started.")
        
        # Feature overview
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            ### 🎯 Smart Teaching
            - Socratic questioning method
            - Never gives direct answers
            - Guides discovery and understanding
            """)
        
        with col2:
            st.markdown("""
            ### 🧠 Adaptive Learning
            - Tracks misconceptions
            - Adjusts to student level
            - Personalized explanations
            """)
        
        with col3:
            st.markdown("""
            ### 🔧 Multi-Agent System
            - Specialized AI agents
            - Real-world examples
            - Homework detection
            """)
        
        # Getting started instructions
        with st.expander("🚀 Getting Started"):
            st.markdown("""
            1. **Initialize the System**: Click the "Initialize System" button in the sidebar
            2. **Set Your Profile**: Configure your grade level, subjects, and understanding level
            3. **Start Learning**: Ask questions in the chat or try the sample questions
            4. **Track Progress**: Monitor your learning analytics in the Analytics tab
            
            **Tips for Best Results:**
            - Ask specific questions about concepts you want to understand
            - Be honest about what you don't understand
            - Engage with the tutor's questions to deepen your learning
            - Try different subjects to see how the system adapts
            """)

if __name__ == "__main__":
    main()
