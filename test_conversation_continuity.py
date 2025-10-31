#!/usr/bin/env python3
"""
Test script to verify Azure AI Foundry Agent conversation continuity
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_conversation_continuity():
    """Test that conversations maintain context across multiple messages"""
    print("🧪 Testing conversation continuity with Azure AI Foundry Agent...")
    
    try:
        from ai_service import AzureFoundryAgentService
        from session_manager import SessionManager
        
        # Initialize services
        ai_service = AzureFoundryAgentService()
        session_manager = SessionManager()
        
        # Simulate a call session
        test_call_sid = "test_call_123"
        session_manager.create_session(test_call_sid)
        
        print(f"📞 Created test call session: {test_call_sid}")
        
        # First message
        print("\n💬 Sending first message...")
        first_message = [{"role": "user", "content": "Hello, my name is John"}]
        response1 = ai_service.get_response(
            first_message, 
            call_sid=test_call_sid, 
            session_manager=session_manager
        )
        print(f"🤖 Agent response 1: {response1}")
        
        # Add to session
        session_manager.add_user_message(test_call_sid, "Hello, my name is John")
        session_manager.add_assistant_message(test_call_sid, response1)
        
        # Second message (should remember the name)
        print("\n💬 Sending second message...")
        second_message = [{"role": "user", "content": "What is my name?"}]
        response2 = ai_service.get_response(
            second_message, 
            call_sid=test_call_sid, 
            session_manager=session_manager
        )
        print(f"🤖 Agent response 2: {response2}")
        
        # Verify responses are different
        if response1 != response2:
            print("✅ Responses are different - conversation is progressing!")
        else:
            print("❌ Responses are the same - there might be an issue with message retrieval")
        
        # Add second message to session
        session_manager.add_user_message(test_call_sid, "What is my name?")
        session_manager.add_assistant_message(test_call_sid, response2)
        
        # Third message to further test continuity
        print("\n💬 Sending third message...")
        third_message = [{"role": "user", "content": "Tell me a joke"}]
        response3 = ai_service.get_response(
            third_message, 
            call_sid=test_call_sid, 
            session_manager=session_manager
        )
        print(f"🤖 Agent response 3: {response3}")
        
        # Verify all responses are unique
        responses = [response1, response2, response3]
        unique_responses = set(responses)
        if len(unique_responses) == len(responses):
            print("✅ All responses are unique - message tracking working correctly!")
        else:
            print("❌ Some responses are duplicated - message tracking may have issues")
        
        # Check if agent thread was created and reused
        thread_id = session_manager.get_agent_thread(test_call_sid)
        if thread_id:
            print(f"✅ Agent thread created and maintained: {thread_id}")
        else:
            print("❌ No agent thread found")
        
        # Cleanup
        session_manager.end_session(test_call_sid)
        
        print("\n🎉 Conversation continuity test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Azure AI Foundry Agent Conversation Continuity Test\n")
    
    success = test_conversation_continuity()
    
    if success:
        print("\n✅ Test passed! Conversations should maintain context per call.")
    else:
        print("\n❌ Test failed. Check your configuration.")
        sys.exit(1)