#!/usr/bin/env python3
"""
Test script to verify Azure AI Foundry Agent connectivity
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_foundry_agent():
    """Test Azure AI Foundry Agent connection"""
    print("🧪 Testing Azure AI Foundry Agent connection...")
    
    try:
        from azure.ai.projects import AIProjectClient
        from azure.identity import DefaultAzureCredential
        
        # Check required environment variables
        required_vars = ['AZURE_AI_AGENT_ID']
        missing_vars = []
        
        for var in required_vars:
            if not os.getenv(var):
                missing_vars.append(var)
        
        if missing_vars:
            print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
            return False
        
        # Check connection method
        connection_string = os.getenv('AZURE_AI_PROJECT_CONNECTION_STRING')
        if connection_string:
            print("📡 Using connection string for authentication")
        else:
            required_individual_vars = [
                'AZURE_AI_PROJECT_ENDPOINT',
                'AZURE_AI_PROJECT_SUBSCRIPTION_ID',
                'AZURE_AI_PROJECT_RESOURCE_GROUP',
                'AZURE_AI_PROJECT_NAME'
            ]
            missing_individual = [var for var in required_individual_vars if not os.getenv(var)]
            if missing_individual:
                print(f"❌ Missing individual configuration variables: {', '.join(missing_individual)}")
                return False
            print("🔧 Using individual configuration parameters")
        
        # Initialize credential
        print("🔐 Initializing Azure credentials...")
        credential = DefaultAzureCredential()
        
        # Initialize client
        print("🚀 Initializing AI Project Client...")
        if connection_string:
            project_client = AIProjectClient.from_connection_string(
                conn_str=connection_string,
                credential=credential
            )
        else:
            project_client = AIProjectClient(
                endpoint=os.getenv('AZURE_AI_PROJECT_ENDPOINT'),
                credential=credential,
                subscription_id=os.getenv('AZURE_AI_PROJECT_SUBSCRIPTION_ID'),
                resource_group_name=os.getenv('AZURE_AI_PROJECT_RESOURCE_GROUP'),
                project_name=os.getenv('AZURE_AI_PROJECT_NAME')
            )
        
        # Test creating a thread
        print("🧵 Testing thread creation...")
        thread = project_client.agents.threads.create()
        print(f"✅ Thread created successfully: {thread.id}")
        
        # Test message creation
        print("💬 Testing message creation...")
        message = project_client.agents.messages.create(
            thread_id=thread.id,
            role="user",
            content="Hello, this is a test message."
        )
        print(f"✅ Message created successfully: {message.id}")
        
        # Test agent run
        agent_id = os.getenv('AZURE_AI_AGENT_ID')
        print(f"🤖 Testing agent run with agent ID: {agent_id}")
        
        try:
            # Use create_and_process instead of create + retrieve
            run = project_client.agents.runs.create_and_process(
                thread_id=thread.id,
                agent_id=agent_id
            )
            print(f"✅ Agent run completed with status: {run.status}")
            
            if run.status == "failed":
                print(f"❌ Run failed: {run.last_error}")
            elif run.status == "completed":
                print("✅ Agent run completed successfully")
                
                # Test message retrieval
                messages = project_client.agents.messages.list(
                    thread_id=thread.id
                )
                
                for message in messages:
                    if message.role == "assistant" and message.text_messages:
                        response_text = message.text_messages[-1].text.value
                        print(f"✅ Agent response received: {response_text[:50]}...")
                        break
            
        except Exception as run_error:
            print(f"❌ Agent run test failed: {run_error}")
            return False
        
        print("🎉 All tests passed! Azure AI Foundry Agent is properly configured.")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Try running: pip install azure-ai-projects azure-identity")
        return False
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        print("💡 Check your Azure credentials and configuration")
        return False

def test_fallback_openai():
    """Test Azure OpenAI fallback connection"""
    print("\n🔄 Testing Azure OpenAI fallback...")
    
    try:
        from openai import AzureOpenAI
        
        required_vars = [
            'AZURE_OPENAI_ENDPOINT',
            'AZURE_OPENAI_KEY',
            'AZURE_OPENAI_DEPLOYMENT'
        ]
        
        missing_vars = [var for var in required_vars if not os.getenv(var)]
        if missing_vars:
            print(f"❌ Missing Azure OpenAI variables: {', '.join(missing_vars)}")
            return False
        
        client = AzureOpenAI(
            api_version=os.getenv('AZURE_OPENAI_API_VERSION', '2024-02-15-preview'),
            azure_endpoint=os.getenv('AZURE_OPENAI_ENDPOINT'),
            api_key=os.getenv('AZURE_OPENAI_KEY')
        )
        
        # Test a simple completion
        response = client.chat.completions.create(
            model=os.getenv('AZURE_OPENAI_DEPLOYMENT'),
            messages=[{"role": "user", "content": "Say hello"}],
            max_tokens=10
        )
        
        print("✅ Azure OpenAI fallback is working")
        return True
        
    except ImportError:
        print("❌ OpenAI package not installed")
        return False
    except Exception as e:
        print(f"❌ Azure OpenAI test failed: {e}")
        return False

if __name__ == "__main__":
    print("🔍 Azure AI Service Connection Test\n")
    
    foundry_success = test_foundry_agent()
    openai_success = test_fallback_openai()
    
    print(f"\n📊 Test Results:")
    print(f"  Azure AI Foundry Agent: {'✅ PASS' if foundry_success else '❌ FAIL'}")
    print(f"  Azure OpenAI Fallback:  {'✅ PASS' if openai_success else '❌ FAIL'}")
    
    if not foundry_success and not openai_success:
        print("\n❌ Both services failed. Please check your configuration.")
        sys.exit(1)
    elif not foundry_success:
        print("\n⚠️  Azure AI Foundry Agent failed, but OpenAI fallback is available.")
    else:
        print("\n🎉 Ready to use Azure AI Foundry Agent!")