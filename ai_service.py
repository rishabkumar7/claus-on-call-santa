from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from config import Config
import asyncio
import time
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AzureFoundryAgentService:
    """Service for interacting with Azure AI Foundry Agents"""
    
    def __init__(self):
        """Initialize the Azure AI Foundry Agent service"""
        try:
            # Initialize Azure credential
            self.credential = DefaultAzureCredential()
            
            # Initialize the AI Project Client
            if Config.AZURE_AI_PROJECT_CONNECTION_STRING:
                # Use connection string if available
                self.project_client = AIProjectClient.from_connection_string(
                    conn_str=Config.AZURE_AI_PROJECT_CONNECTION_STRING,
                    credential=self.credential
                )
            else:
                # Use individual components
                self.project_client = AIProjectClient(
                    endpoint=Config.AZURE_AI_PROJECT_ENDPOINT,
                    credential=self.credential,
                    subscription_id=Config.AZURE_AI_PROJECT_SUBSCRIPTION_ID,
                    resource_group_name=Config.AZURE_AI_PROJECT_RESOURCE_GROUP,
                    project_name=Config.AZURE_AI_PROJECT_NAME
                )
            
            self.agent_id = Config.AZURE_AI_AGENT_ID
            logger.info(f"Azure Foundry Agent service initialized with agent ID: {self.agent_id}")
            
        except Exception as e:
            logger.error(f"Failed to initialize Azure Foundry Agent service: {e}")
            raise
    
    def get_response(self, messages, call_sid: str = None, session_manager=None):
        """Get response from Azure Foundry Agent (synchronous)"""
        try:
            # Convert messages to the last user message for simplicity
            user_message = ""
            for msg in messages:
                if msg.get("role") == "user":
                    user_message = msg.get("content", "")
            
            if not user_message:
                return "I didn't receive your message clearly. Could you please try again?"
            
            # Get or create thread for this call
            thread_id = None
            if call_sid and session_manager:
                thread_id = session_manager.get_agent_thread(call_sid)
            
            if not thread_id:
                # Create a new thread for this conversation
                thread = self.project_client.agents.threads.create()
                thread_id = thread.id
                logger.info(f"Created new thread: {thread_id}")
                
                # Store the thread ID for this call
                if call_sid and session_manager:
                    session_manager.set_agent_thread(call_sid, thread_id)
            else:
                logger.info(f"Using existing thread: {thread_id}")
            
            # Add user message to thread
            message = self.project_client.agents.messages.create(
                thread_id=thread_id,
                role="user",
                content=user_message
            )
            
            # Run the agent using create_and_process (handles the wait automatically)
            run = self.project_client.agents.runs.create_and_process(
                thread_id=thread_id,
                agent_id=self.agent_id
            )
            
            if run.status == "failed":
                logger.error(f"Agent run failed: {run.last_error}")
                return "I'm having trouble processing your request right now. Please try again."
            elif run.status == "completed":
                # Retrieve the agent's response using the correct method
                messages_response = self.project_client.agents.messages.list(
                    thread_id=thread_id
                )
                
                # Get the last processed message ID to avoid duplicates
                last_message_id = None
                if call_sid and session_manager:
                    last_message_id = session_manager.get_last_message_id(call_sid)
                
                # Find the newest assistant message that we haven't processed yet
                assistant_content = ""
                newest_message_id = None
                
                for msg in messages_response:
                    if msg.role == "assistant" and msg.text_messages:
                        # If this message is newer than our last processed message
                        if not last_message_id or msg.id != last_message_id:
                            assistant_content = msg.text_messages[-1].text.value
                            newest_message_id = msg.id
                            logger.info(f"Found new assistant message: {msg.id}")
                            break
                        else:
                            logger.info(f"Skipping already processed message: {msg.id}")
                            break
                
                # Update the last processed message ID
                if newest_message_id and call_sid and session_manager:
                    session_manager.set_last_message_id(call_sid, newest_message_id)
                
                if assistant_content:
                    logger.info(f"Agent response: {assistant_content[:100]}...")
                    return assistant_content
                else:
                    logger.warning("No new assistant response found")
                    return "I processed your request, but couldn't generate a new response."
            
            else:
                logger.error(f"Agent run completed with unexpected status: {run.status}")
                return "I'm having trouble processing your request right now. Please try again."
                
        except Exception as e:
            logger.error(f"Error getting AI response: {e}")
            return "I'm sorry, I'm having trouble responding right now. Please try again."
    
    async def get_streaming_response(self, messages, call_sid: str = None, session_manager=None):
        """Get streaming response from Azure Foundry Agent (asynchronous)"""
        try:
            # Note: Azure AI Foundry Agents don't support true streaming yet
            # We'll simulate streaming by getting the full response and yielding it in chunks
            
            # Run the synchronous method in a thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            full_response = await loop.run_in_executor(
                None, 
                self.get_response, 
                messages, 
                call_sid, 
                session_manager
            )
            
            # Simulate streaming by breaking the response into words
            words = full_response.split()
            current_chunk = ""
            
            for i, word in enumerate(words):
                current_chunk += word + " "
                
                # Yield chunks of 3-5 words for natural streaming effect
                if (i + 1) % 4 == 0 or i == len(words) - 1:
                    yield current_chunk.strip() + " "
                    current_chunk = ""
                    # Small delay to simulate natural speech pace
                    await asyncio.sleep(0.1)
                    
        except Exception as e:
            logger.error(f"Error getting streaming AI response: {e}")
            yield "I'm sorry, I'm having trouble responding right now. Please try again."


# Legacy class for backward compatibility (fallback to Azure OpenAI if needed)
class AzureOpenAIService:
    """Legacy service for Azure OpenAI (kept as fallback)"""
    
    def __init__(self):
        # Import here to avoid dependency issues if not needed
        from openai import AzureOpenAI, AsyncAzureOpenAI
        
        # Synchronous client for non-streaming responses
        self.client = AzureOpenAI(
            api_version=Config.AZURE_OPENAI_API_VERSION,
            azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,
            api_key=Config.AZURE_OPENAI_KEY
        )
        # Async client for streaming responses
        self.async_client = AsyncAzureOpenAI(
            api_version=Config.AZURE_OPENAI_API_VERSION,
            azure_endpoint=Config.AZURE_OPENAI_ENDPOINT,
            api_key=Config.AZURE_OPENAI_KEY
        )
        self.model_name = Config.AZURE_OPENAI_DEPLOYMENT
    
    def get_response(self, messages):
        """Get response from Azure OpenAI"""
        try:
            completion = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_completion_tokens=Config.MAX_COMPLETION_TOKENS,
                temperature=Config.TEMPERATURE
            )
            return completion.choices[0].message.content
        except Exception as e:
            print(f"Error getting AI response: {e}")
            return "I'm sorry, I'm having trouble responding right now. Please try again."
    
    async def get_streaming_response(self, messages):
        """Get streaming response from Azure OpenAI using async client"""
        try:
            # Use the async client for true streaming
            stream = await self.async_client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                max_completion_tokens=Config.MAX_COMPLETION_TOKENS,
                temperature=Config.TEMPERATURE,
                stream=True
            )
            
            # Process async stream
            async for chunk in stream:
                # Check if chunk has choices and content
                if (hasattr(chunk, 'choices') and 
                    len(chunk.choices) > 0 and 
                    hasattr(chunk.choices[0], 'delta') and 
                    hasattr(chunk.choices[0].delta, 'content') and 
                    chunk.choices[0].delta.content):
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            print(f"Error getting streaming AI response: {e}")
            yield "I'm sorry, I'm having trouble responding right now. Please try again."