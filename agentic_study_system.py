"""
Agentic Adaptive Study System using LlamaIndex
This system implements multiple specialized agents with tools for adaptive learning.
"""

import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime

from llama_index.llms.anthropic import Anthropic
from llama_index.core import Settings
from llama_index.core.agent import ReActAgent
from llama_index.core.tools import FunctionTool, ToolMetadata
from llama_index.core.memory import ChatMemoryBuffer
from llama_index.core.llms import ChatMessage, MessageRole
from llama_index.core.base.response.schema import Response

# Configure LLMs for different agents with proper API key
def get_anthropic_llm(model_name: str):
    """Get Anthropic LLM with proper API key configuration"""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable is not set")
    return Anthropic(model=model_name, api_key=api_key)

# Initialize LLMs with API key
orchestrator_llm = None
teaching_llm = None
assessment_llm = None
content_llm = None

class Subject(Enum):
    PHYSICS = "physics"
    BIOLOGY = "biology"
    CHEMISTRY = "chemistry"
    ENGLISH = "english"
    MATHEMATICS = "mathematics"

class DifficultyLevel(Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

@dataclass
class UserProfile:
    grade_level: str = "10th"
    subjects_of_interest: List[Subject] = None
    current_topic: Optional[str] = None
    understanding_level: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    learning_style: str = "visual"
    misconceptions: List[str] = None
    strengths: List[str] = None
    
    def __post_init__(self):
        if self.subjects_of_interest is None:
            self.subjects_of_interest = []
        if self.misconceptions is None:
            self.misconceptions = []
        if self.strengths is None:
            self.strengths = []

@dataclass
class ConversationState:
    user_profile: UserProfile
    current_session_topic: Optional[str] = None
    questions_asked: List[str] = None
    user_responses: List[str] = None
    conversation_history: List[Dict[str, Any]] = None  # Full conversation history
    understanding_score: float = 0.5
    next_teaching_strategy: str = "guided_questioning"
    session_goals: List[str] = None
    
    def __post_init__(self):
        if self.questions_asked is None:
            self.questions_asked = []
        if self.user_responses is None:
            self.user_responses = []
        if self.conversation_history is None:
            self.conversation_history = []
        if self.session_goals is None:
            self.session_goals = []

class AdaptiveStudySystem:
    def __init__(self):
        # Initialize LLMs with proper API key
        self._initialize_llms()
        
        # Initialize conversation state
        self.conversation_state = ConversationState(
            user_profile=UserProfile()
        )
        
        # Initialize memory for each agent
        self.orchestrator_memory = ChatMemoryBuffer.from_defaults(token_limit=2000)
        self.teaching_memory = ChatMemoryBuffer.from_defaults(token_limit=1500)
        self.assessment_memory = ChatMemoryBuffer.from_defaults(token_limit=1000)
        
        # Initialize tools
        self._setup_tools()
        
        # Initialize agents
        self._setup_agents()
    
    def _initialize_llms(self):
        """Initialize LLMs with proper API key configuration"""
        global orchestrator_llm, teaching_llm, assessment_llm, content_llm
        
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable is not set")
        
        try:
            orchestrator_llm = Anthropic(model="claude-3-5-sonnet-20241022", api_key=api_key)
            teaching_llm = Anthropic(model="claude-3-5-sonnet-20241022", api_key=api_key)
            assessment_llm = Anthropic(model="claude-3-5-sonnet-20241022", api_key=api_key)
            content_llm = Anthropic(model="claude-3-5-sonnet-20241022", api_key=api_key)
            
            # Test connection with a simple call
            test_response = orchestrator_llm.complete("Hello")
            print("✅ LLMs initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize LLMs: {e}")
            raise
    
    def _setup_tools(self):
        """Setup all tools for the agentic system"""
        
        # User Profile Management Tools
        def get_user_profile() -> str:
            """Get current user profile information"""
            return json.dumps({
                "grade_level": self.conversation_state.user_profile.grade_level,
                "subjects": [s.value for s in self.conversation_state.user_profile.subjects_of_interest],
                "current_topic": self.conversation_state.user_profile.current_topic,
                "understanding_level": self.conversation_state.user_profile.understanding_level.value,
                "misconceptions": self.conversation_state.user_profile.misconceptions,
                "strengths": self.conversation_state.user_profile.strengths
            })
        
        def update_user_profile(grade_level: str = None, subjects: str = None, 
                              current_topic: str = None, understanding_level: str = None) -> str:
            """Update user profile with new information"""
            try:
                if grade_level:
                    self.conversation_state.user_profile.grade_level = grade_level
                if subjects:
                    # Parse comma-separated subjects
                    subject_names = [s.strip().lower() for s in subjects.split(",")]
                    subject_list = []
                    for name in subject_names:
                        for subject in Subject:
                            if subject.value == name:
                                subject_list.append(subject)
                                break
                    self.conversation_state.user_profile.subjects_of_interest = subject_list
                if current_topic:
                    self.conversation_state.user_profile.current_topic = current_topic
                if understanding_level:
                    for level in DifficultyLevel:
                        if level.value == understanding_level.lower():
                            self.conversation_state.user_profile.understanding_level = level
                            break
                return "Profile updated successfully"
            except Exception as e:
                return f"Error updating profile: {str(e)}"
        
        # Assessment Tools
        def evaluate_understanding(user_response: str, expected_concepts: str) -> str:
            """Evaluate user's understanding based on their response"""
            # Get conversation context for better assessment
            conversation_context = self.get_conversation_context(last_n_messages=6)
            
            evaluation_prompt = f"""
            Evaluate this student response for understanding of concepts: {expected_concepts}
            Student response: {user_response}
            
            Recent conversation context:
            {conversation_context}
            
            Consider the conversation history to better assess their understanding progression.
            
            Provide evaluation in this JSON format:
            {{
                "score": 0.8,
                "demonstrated_understanding": ["concept1", "concept2"],
                "misconceptions": ["misconception1"],
                "knowledge_gaps": ["gap1"],
                "next_steps": "recommendation"
            }}
            
            Score should be 0.0 to 1.0 based on demonstrated understanding.
            """
            
            try:
                if assessment_llm is None:
                    return "Assessment LLM not initialized"
                response = assessment_llm.complete(evaluation_prompt)
                eval_data = json.loads(response.text)
                self.conversation_state.understanding_score = eval_data.get("score", 0.5)
                
                # Track any new misconceptions
                misconceptions = eval_data.get("misconceptions", [])
                for misconception in misconceptions:
                    if misconception not in self.conversation_state.user_profile.misconceptions:
                        self.conversation_state.user_profile.misconceptions.append(misconception)
                
                return response.text
            except Exception as e:
                return f"Could not evaluate understanding: {str(e)}"
        
        def track_misconceptions(misconception: str) -> str:
            """Track identified misconceptions for the user"""
            if misconception not in self.conversation_state.user_profile.misconceptions:
                self.conversation_state.user_profile.misconceptions.append(misconception)
            return f"Tracked misconception: {misconception}"
        
        # Teaching Strategy Tools
        def generate_socratic_question(topic: str, user_level: str = None) -> str:
            """Generate a Socratic question to guide learning"""
            if user_level is None:
                user_level = self.conversation_state.user_profile.understanding_level.value
            
            # Get conversation context to avoid repeating questions
            conversation_context = self.get_conversation_context(last_n_messages=8)
            previous_questions = self.conversation_state.questions_asked[-3:] if self.conversation_state.questions_asked else []
                
            prompt = f"""
            Generate a single, focused Socratic question about {topic} 
            appropriate for a {user_level} student at {self.conversation_state.user_profile.grade_level} level.
            
            Recent conversation context:
            {conversation_context}
            
            Previous questions asked: {previous_questions}
            
            The question should:
            1. Guide discovery, not test knowledge
            2. Build on what they likely already know
            3. Lead them toward the key concept
            4. Be answerable with their current understanding
            5. Not give away the answer
            6. Be different from previous questions asked
            7. Consider the conversation flow and context
            
            Return ONLY the question, nothing else.
            """
            try:
                if teaching_llm is None:
                    return "Teaching LLM not initialized"
                response = teaching_llm.complete(prompt)
                question = response.text.strip()
                
                # Track the question
                self.conversation_state.questions_asked.append(question)
                return question
            except Exception as e:
                return f"Could not generate question: {str(e)}"
        
        def create_guided_explanation(concept: str, user_level: str = None, 
                                    prior_knowledge: str = "") -> str:
            """Create a step-by-step guided explanation"""
            if user_level is None:
                user_level = self.conversation_state.user_profile.understanding_level.value
            
            # Get conversation context for better explanation continuity
            conversation_context = self.get_conversation_context(last_n_messages=6)
                
            prompt = f"""
            Create a brief, guided explanation of {concept} for a {user_level} student at {self.conversation_state.user_profile.grade_level} level.
            Prior knowledge: {prior_knowledge}
            Known misconceptions to address: {self.conversation_state.user_profile.misconceptions}
            
            Recent conversation context:
            {conversation_context}
            
            Rules:
            1. Use simple, clear language appropriate for the level
            2. Connect to familiar concepts and previous discussion
            3. Include a guiding question at the end to check understanding
            4. Keep it under 150 words
            5. Don't give the full answer - guide discovery
            6. Address any known misconceptions
            7. Build on what has been discussed in the conversation
            """
            try:
                if teaching_llm is None:
                    return "Teaching LLM not initialized"
                response = teaching_llm.complete(prompt)
                return response.text
            except Exception as e:
                return f"Could not create explanation: {str(e)}"
        
        def suggest_practice_activity(topic: str, difficulty: str = None) -> str:
            """Suggest an interactive practice activity"""
            if difficulty is None:
                difficulty = self.conversation_state.user_profile.understanding_level.value
                
            prompt = f"""
            Suggest ONE simple practice activity for {topic} at {difficulty} level.
            
            Activity should:
            1. Be interactive (role-play, explain-back, drawing, etc.)
            2. Take 2-3 minutes
            3. Help reinforce understanding
            4. Be engaging but educational
            5. Be appropriate for {self.conversation_state.user_profile.grade_level} grade level
            
            Return just the activity description in 1-2 sentences.
            """
            try:
                if content_llm is None:
                    return "Content LLM not initialized"
                response = content_llm.complete(prompt)
                return response.text
            except Exception as e:
                return f"Could not suggest activity: {str(e)}"
        
        # Content Retrieval Tools
        def get_subject_prerequisites(subject: str, topic: str) -> str:
            """Get prerequisites for a topic in a subject"""
            prompt = f"""
            List 3-4 key prerequisite concepts a {self.conversation_state.user_profile.grade_level} grade student needs to understand 
            before learning {topic} in {subject}.
            
            Format as a simple numbered list, no explanations.
            """
            try:
                if content_llm is None:
                    return "Content LLM not initialized"
                response = content_llm.complete(prompt)
                return response.text
            except Exception as e:
                return f"Could not get prerequisites: {str(e)}"
        
        def find_real_world_examples(concept: str, subject: str) -> str:
            """Find relatable real-world examples"""
            print(f"🔧 TOOL CALLED: find_real_world_examples")
            print(f"   📥 INPUTS: concept='{concept}', subject='{subject}'")
            
            prompt = f"""
            Provide 2-3 simple, relatable real-world examples of {concept} in {subject}
            that a {self.conversation_state.user_profile.grade_level} grade student would recognize.
            
            Keep each example to one sentence.
            Make them relevant to a teenager's daily life.
            """
            try:
                if content_llm is None:
                    return "Content LLM not initialized"
                response = content_llm.complete(prompt)
                print(f"   📤 OUTPUT: {response.text[:100]}..." if len(response.text) > 100 else f"   📤 OUTPUT: {response.text}")
                return response.text
            except Exception as e:
                error_msg = f"Could not find examples: {str(e)}"
                print(f"   ❌ ERROR: {error_msg}")
                return error_msg
        
        def check_homework_policy(user_question: str) -> str:
            """Check if user is asking for homework answers and redirect appropriately"""
            print(f"🔧 TOOL CALLED: check_homework_policy")
            print(f"   📥 INPUT: user_question='{user_question[:50]}...' " if len(user_question) > 50 else f"   📥 INPUT: user_question='{user_question}'")
            
            homework_indicators = [
                "homework", "assignment", "problem", "solve this", "what's the answer",
                "can you do", "help me solve", "give me the answer"
            ]
            
            question_lower = user_question.lower()
            if any(indicator in question_lower for indicator in homework_indicators):
                result = "HOMEWORK_DETECTED: User appears to be asking for homework help. Redirect to guided learning."
                print(f"   📤 OUTPUT: HOMEWORK_DETECTED")
                return result
            else:
                result = "OK: Not a homework question."
                print(f"   📤 OUTPUT: OK - Not homework")
                return result
        
        def get_conversation_context_tool(last_n_messages: int = 6) -> str:
            """Get recent conversation context for better responses"""
            return self.get_conversation_context(last_n_messages)
        
        def smart_tutor_response(user_question: str, include_examples: bool = False, 
                               check_homework: bool = False) -> str:
            """
            Generate a comprehensive tutoring response using available context and profile.
            This is the primary tool that should handle most student interactions.
            """
            print(f"🧠 SMART RESPONSE TOOL CALLED")
            print(f"   📥 INPUT: user_question='{user_question[:50]}...' examples={include_examples} homework_check={check_homework}")
            
            # Get current context
            user_profile = self.conversation_state.user_profile
            conversation_context = self.get_conversation_context(last_n_messages=8)
            previous_questions = self.conversation_state.questions_asked[-2:] if self.conversation_state.questions_asked else []
            
            # Check for homework if requested
            homework_status = ""
            if check_homework:
                homework_indicators = ["homework", "assignment", "solve this", "what's the answer", "give me the answer"]
                if any(indicator in user_question.lower() for indicator in homework_indicators):
                    homework_status = "HOMEWORK_DETECTED: Redirect to guided learning, don't give direct answers."
            
            # Prepare comprehensive prompt
            prompt = f"""
            You are an expert AI tutor using the Socratic method. A {user_profile.grade_level} grade student with {user_profile.understanding_level.value} understanding level asked:
            
            Student Question: "{user_question}"
            
            Context Information:
            - Student's subjects of interest: {[s.value for s in user_profile.subjects_of_interest]}
            - Current topic: {user_profile.current_topic or "Not specified"}
            - Known misconceptions: {user_profile.misconceptions}
            - Previous questions asked: {previous_questions}
            - Homework check: {homework_status or "No homework indicators detected"}
            
            Recent Conversation:
            {conversation_context}
            
            Instructions:
            1. If homework was detected, guide discovery instead of giving direct answers
            2. Use Socratic questioning to help them discover answers
            3. Be encouraging and supportive
            4. Build on their current understanding level
            5. {"Include 1-2 real-world examples relevant to teenagers" if include_examples else "Focus on clear explanation"}
            6. Keep response conversational and under 200 words
            7. End with a guiding question to continue learning
            8. Don't repeat previous questions
            
            Provide a complete, helpful response that guides their learning:
            """
            
            try:
                response = teaching_llm.complete(prompt)
                
                # Track if this was a question-generating response
                response_text = response.text
                if "?" in response_text:
                    # Extract the question for tracking
                    sentences = response_text.split('.')
                    questions = [s.strip() + '?' for s in sentences if '?' in s]
                    if questions:
                        self.conversation_state.questions_asked.extend(questions[:1])  # Track first question
                
                print(f"   📤 OUTPUT: Generated comprehensive response")
                return response_text
                
            except Exception as e:
                error_msg = f"I'd be happy to help you learn about this topic! Could you tell me a bit more about what specifically you'd like to understand?"
                print(f"   ❌ ERROR: {str(e)}")
                return error_msg
        
        # Create FunctionTools - Simplified set with smart response tool
        self.tools = [
            # Primary Smart Response Tool
            FunctionTool.from_defaults(
                fn=smart_tutor_response,
                name="smart_tutor_response",
                description="Generate a comprehensive tutoring response for any student question. Use this as the primary tool for most interactions. Can optionally include examples or check for homework."
            ),
            
            # Profile Management (still useful)
            FunctionTool.from_defaults(
                fn=get_user_profile,
                name="get_user_profile",
                description="Get current user profile information - only use if you need to check specific profile details"
            ),
            FunctionTool.from_defaults(
                fn=update_user_profile,
                name="update_user_profile",
                description="Update user profile with new information - only use when student explicitly provides new profile info"
            ),
            
            # Context tool (for special cases)
            FunctionTool.from_defaults(
                fn=get_conversation_context_tool,
                name="get_conversation_context",
                description="Get conversation history - only use if you need extensive conversation context beyond what smart_tutor_response provides"
            )
        ]
    
    def _setup_agents(self):
        """Setup the main agent with full toolkit for comprehensive tutoring"""
        
        # Comprehensive system prompt for the agent
        system_prompt = """
        You are an advanced AI tutor that follows the Socratic method. Your goal is to guide students to discovery rather than giving direct solutions.

        Core Principles:
        1. NEVER give direct answers to homework or test questions
        2. Use Socratic questioning to guide discovery
        3. Build on existing knowledge to scaffold learning
        4. Check understanding before moving forward
        5. Provide real-world examples when helpful
        6. Be encouraging and supportive

        CRITICAL TOOL USAGE RULES:
        
        DON'T USE TOOLS FOR:
        - Simple greetings ("Hi", "Hello", "Good morning")
        - Thank you messages
        - General conversations that don't need specific tutoring
        - When you can give a good response directly
        
        USE TOOLS FOR:
        - Specific subject questions that need tutoring
        - When student asks about a concept or topic
        - When you need to update their profile
        - Complex situations requiring context
        
        WORKFLOW:
        1. If it's a greeting/simple chat → respond directly without tools
        2. If it's a learning question → use smart_tutor_response
        3. If they give profile info → use update_user_profile
        4. NEVER chain multiple tools
        
        EXAMPLES:
        - "Hi there!" → Direct response: "Hello! I'm here to help you learn. What subject would you like to explore today?"
        - "What is gravity?" → Use smart_tutor_response
        - "I'm in 9th grade" → Use update_user_profile
        
        Available Tools (use sparingly):
        - smart_tutor_response: For teaching/learning questions
        - get_user_profile: Only if you need specific profile info
        - update_user_profile: Only when student provides profile info
        - get_conversation_context: Only for complex context needs

        Remember: MANY interactions don't need tools at all! Respond directly when appropriate.
        """
        
        # Create a ReActAgent with all available tools and safety limits
        self.main_agent = ReActAgent.from_tools(
            tools=self.tools,  # Now contains 4 simplified tools
            llm=orchestrator_llm,
            memory=self.orchestrator_memory,
            system_prompt=system_prompt,
            verbose=False,  # Disable verbose to reduce confusion
            max_iterations=10  # Reduce iterations further
        )
        
        print(f"✅ Advanced agent initialized with {len(self.tools)} tools")
        print(f"   Available tools: {[tool.metadata.name for tool in self.tools]}")
        print("   🎯 PRIMARY TOOL: smart_tutor_response (handles most interactions)")
    
    
    def start_conversation(self, user_input: str) -> str:
        """Start or continue a conversation using the main agent with error handling"""
        
        print(f"\n💬 USER INPUT: {user_input}")
        
        # Add user input to conversation history (legacy)
        self.conversation_state.user_responses.append(user_input)
        
        # Add user message to full conversation history
        user_message = {
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now().isoformat()
        }
        self.conversation_state.conversation_history.append(user_message)
        
        # Pre-check for simple responses that don't need agent tools
        simple_response = self._handle_simple_interactions(user_input)
        if simple_response:
            print("🤖 SIMPLE RESPONSE (no tools needed)")
            
            # Add simple response to conversation history
            simple_message = {
                "role": "assistant",
                "content": simple_response,
                "timestamp": datetime.now().isoformat(),
                "type": "simple"
            }
            self.conversation_state.conversation_history.append(simple_message)
            
            return simple_response
        
        print("🤖 AGENT PROCESSING...")
        
        try:
            # Prepare context-aware input for the agent
            context_enhanced_input = user_input
            recent_context = self.get_conversation_context(last_n_messages=6)
            
            if len(self.conversation_state.conversation_history) > 2:
                context_enhanced_input = f"""
Current student question: {user_input}

Recent conversation context:
{recent_context}

Please respond to the current question while considering the conversation history above.
"""
            
            # Use main agent with safety limits and enhanced context
            response = self.main_agent.chat(context_enhanced_input)
            agent_response = response.response
            
            # Add agent response to full conversation history
            agent_message = {
                "role": "assistant",
                "content": agent_response,
                "timestamp": datetime.now().isoformat()
            }
            self.conversation_state.conversation_history.append(agent_message)
            
            return agent_response
            
        except Exception as e:
            print(e)
            error_str = str(e)
            print(f"\n❌ AGENT ERROR: {error_str}")
            
            # Handle specific iteration limit error
            if "max iterations" in error_str.lower() or "iteration" in error_str.lower():
                fallback_response = self._generate_fallback_response(user_input)
                
                # Add fallback response to conversation history
                fallback_message = {
                    "role": "assistant",
                    "content": fallback_response,
                    "timestamp": datetime.now().isoformat(),
                    "type": "fallback"
                }
                self.conversation_state.conversation_history.append(fallback_message)
                
                return fallback_response
            else:
                error_msg = f"I'm having trouble processing that. Could you rephrase your question? (Error: {error_str})"
                
                # Add error response to conversation history
                error_message = {
                    "role": "assistant",
                    "content": error_msg,
                    "timestamp": datetime.now().isoformat(),
                    "type": "error"
                }
                self.conversation_state.conversation_history.append(error_message)
                
                return error_msg
    
    def _handle_simple_interactions(self, user_input: str) -> Optional[str]:
        """Handle simple interactions without using the agent"""
        user_lower = user_input.lower().strip()
        
        # Greetings
        greeting_patterns = [
            "hi", "hello", "hey", "good morning", "good afternoon", "good evening",
            "how are you", "what's up", "greetings"
        ]
        
        if any(pattern in user_lower for pattern in greeting_patterns):
            return "Hello! I'm your AI tutor and I'm here to help you learn through discovery and questioning. What subject or topic would you like to explore today?"
        
        # Thank you responses
        thanks_patterns = ["thank you", "thanks", "thx", "appreciate"]
        if any(pattern in user_lower for pattern in thanks_patterns):
            return "You're welcome! I'm glad I could help. Do you have any other questions or would you like to explore a different topic?"
        
        # Profile updates (simple cases)
        if "i'm in" in user_lower and "grade" in user_lower:
            # Extract grade and update profile
            import re
            grade_match = re.search(r'(\d+)(th|st|nd|rd)', user_lower)
            if grade_match:
                grade = grade_match.group(1) + grade_match.group(2)
                self.conversation_state.user_profile.grade_level = grade
                return f"Great! I've noted that you're in {grade} grade. What subject would you like to work on today?"
        
        # Check for obvious learning questions (these should go to agent)
        learning_indicators = [
            "what is", "how does", "explain", "help me understand", "i don't get",
            "can you teach", "homework", "assignment", "physics", "chemistry", 
            "biology", "math", "english", "science"
        ]
        
        if any(indicator in user_lower for indicator in learning_indicators):
            return None  # Let the agent handle this
        
        # Simple clarification requests
        if user_lower in ["what?", "huh?", "i don't understand", "clarify"]:
            return "I'd be happy to clarify! Could you let me know what specific part you'd like me to explain more clearly?"
        
        return None  # Let the agent handle everything else
    
    def _generate_fallback_response(self, user_input: str) -> str:
        """Generate a simple fallback response when agent hits iteration limits"""
        print("🔄 GENERATING FALLBACK RESPONSE...")
        
        try:
            # Use simple direct LLM call without tools as fallback
            fallback_prompt = f"""
            You are a helpful tutor. A student asked: "{user_input}"
            
            Provide a brief, encouraging response that:
            1. Acknowledges their question
            2. Provides some helpful guidance
            3. Asks a follow-up question to continue learning
            4. Keeps it under 100 words
            5. Don't give direct answers to homework
            
            Be supportive and educational.
            """
            
            response = orchestrator_llm.complete(fallback_prompt)
            return f"🔄 {response.text}\n\n(Note: I simplified my response to avoid complexity. Feel free to ask follow-up questions!)"
            
        except Exception as e:
            return f"I'm having some technical difficulties right now. Could you try asking your question in a simpler way? I'm here to help you learn! (Error: {str(e)})"
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get a summary of the current conversation state"""
        return {
            "user_profile": {
                "grade_level": self.conversation_state.user_profile.grade_level,
                "current_topic": self.conversation_state.user_profile.current_topic,
                "understanding_level": self.conversation_state.user_profile.understanding_level.value,
                "subjects_of_interest": [s.value for s in self.conversation_state.user_profile.subjects_of_interest],
                "misconceptions": self.conversation_state.user_profile.misconceptions,
                "strengths": self.conversation_state.user_profile.strengths
            },
            "session_progress": {
                "responses_given": len(self.conversation_state.user_responses),
                "questions_asked": len(self.conversation_state.questions_asked),
                "understanding_score": self.conversation_state.understanding_score,
                "current_session_topic": self.conversation_state.current_session_topic,
                "total_conversation_messages": len(self.conversation_state.conversation_history)
            },
            "agent_info": {
                "agent_type": "Advanced Multi-Tool Socratic Tutor",
                "tools_available": [tool.metadata.name for tool in self.tools],
                "memory_messages": len(self.orchestrator_memory.get_all()) if self.orchestrator_memory else 0
            },
            "recent_activity": {
                "last_responses": self.conversation_state.user_responses[-3:] if self.conversation_state.user_responses else [],
                "recent_questions": self.conversation_state.questions_asked[-3:] if self.conversation_state.questions_asked else [],
                "recent_conversation": self.conversation_state.conversation_history[-6:] if self.conversation_state.conversation_history else []
            }
        }
    
    def get_full_conversation_history(self) -> List[Dict[str, Any]]:
        """Get the complete conversation history"""
        return self.conversation_state.conversation_history
    
    def get_conversation_context(self, last_n_messages: int = 10) -> str:
        """Get conversation context as a formatted string for tools"""
        if not self.conversation_state.conversation_history:
            return "No previous conversation."
        
        recent_messages = self.conversation_state.conversation_history[-last_n_messages:]
        context_lines = []
        
        for msg in recent_messages:
            role = "User" if msg["role"] == "user" else "Assistant"
            content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
            context_lines.append(f"{role}: {content}")
        
        return "\n".join(context_lines)

# Example usage for testing
if __name__ == "__main__":
    # This is just for testing the system
    import os
    
    # Set up API key - replace with your actual API key
    # os.environ["ANTHROPIC_API_KEY"] = "your-api-key-here"
    
    # For testing, make sure your API key is set in environment variables
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("⚠️  ANTHROPIC_API_KEY environment variable is not set!")
        print("   Please set your API key before running the system.")
        print("   Example: set ANTHROPIC_API_KEY=your-key-here")
        exit(1)
    
    # Create the study system
    study_system = AdaptiveStudySystem()
    
    # Test conversation
    print("Testing Adaptive Study System...")
    response = study_system.start_conversation("Hi, I'm a 10th grader and need help with physics.")
    print(f"Response: {response}")
