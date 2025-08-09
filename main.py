import os
from agentic_study_system import AdaptiveStudySystem
import json

# Set up API key (move to environment variable for production)
# Use environment variable: set ANTHROPIC_API_KEY=your-key-here

def main():
    """Main entry point for the Adaptive Study System"""
    
    print("🎓 Welcome to the Adaptive Learning System!")
    print("I'm here to help you learn through guided discovery.")
    print("Type 'help' for commands, 'quit' to exit")
    print("-" * 50)
    
    # Initialize the study system
    study_system = AdaptiveStudySystem()
    
    # Start with a welcoming message
    initial_response = study_system.start_conversation(
        "Hello! I'm ready to start learning."
    )
    print(f"🤖 Tutor: {initial_response}")
    print()
    
    while True:
        try:
            user_input = input("👤 You: ").strip()
            
            if not user_input:
                continue
                
            if user_input.lower() == 'quit':
                print("👋 Happy studying! Come back anytime.")
                break
            elif user_input.lower() == 'help':
                print("""
📚 Available commands:
- 'summary' - See your learning progress
- 'profile' - View your learning profile  
- 'quit' - Exit the system
- Just ask questions naturally about any subject!
                """)
                continue
            elif user_input.lower() == 'summary':
                summary = study_system.get_conversation_summary()
                print(f"📊 Learning Progress:")
                print(json.dumps(summary, indent=2))
                continue
            elif user_input.lower() == 'profile':
                profile = study_system.conversation_state.user_profile
                print(f"""
👤 Your Learning Profile:
   Grade Level: {profile.grade_level}
   Current Topic: {profile.current_topic or 'Not set'}
   Understanding Level: {profile.understanding_level.value}
   Subjects: {[s.value for s in profile.subjects_of_interest]}
   Tracked Misconceptions: {len(profile.misconceptions)}
                """)
                continue
            
            # Get response from the study system
            response = study_system.start_conversation(user_input)
            print(f"🤖 Tutor: {response}")
            print()
            
        except KeyboardInterrupt:
            print("\n👋 Happy studying! Come back anytime.")
            break
        except Exception as e:
            print(f"❌ Sorry, something went wrong: {e}")
            print("Let's try again!")

if __name__ == "__main__":
    main()