import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration settings for the Twilio Voice Assistant application"""
    
    # Server Configuration
    PORT = int(os.getenv("PORT", "8000"))
    DOMAIN = os.getenv("DOMAIN")
    
    # Azure OpenAI Configuration (legacy - kept for fallback)
    AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION")
    AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
    AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY")
    AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT")
    
    # Azure Foundry Agent Configuration
    AZURE_AI_PROJECT_CONNECTION_STRING = os.getenv("AZURE_AI_PROJECT_CONNECTION_STRING")
    AZURE_AI_AGENT_ID = os.getenv("AZURE_AI_AGENT_ID")
    # Alternative configuration if connection string is not available
    AZURE_AI_PROJECT_ENDPOINT = os.getenv("AZURE_AI_PROJECT_ENDPOINT")
    AZURE_AI_PROJECT_SUBSCRIPTION_ID = os.getenv("AZURE_AI_PROJECT_SUBSCRIPTION_ID")
    AZURE_AI_PROJECT_RESOURCE_GROUP = os.getenv("AZURE_AI_PROJECT_RESOURCE_GROUP")
    AZURE_AI_PROJECT_NAME = os.getenv("AZURE_AI_PROJECT_NAME")
    
    # Derived configurations
    @property
    def ws_url(self):
        return f"wss://{self.DOMAIN}/ws"
    
    # Application settings
    WELCOME_GREETING = "Hi! I am a voice assistant powered by Twilio and Azure Open A I . Ask me anything!"
    SYSTEM_PROMPT = ("You are a helpful voice assistant. Keep responses short and conversational - under 30 words when possible. "
                     "Speak naturally like a human. Spell out numbers as words (twenty not 20). "
                     "No emojis, bullet points, or special symbols. Be direct and friendly.")
    
    # AI Response settings - Optimized for speed
    MAX_COMPLETION_TOKENS = 150  # Reduced from 5000 for faster responses
    TEMPERATURE = 1  # Higher for more natural, quicker responses