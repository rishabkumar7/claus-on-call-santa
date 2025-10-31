# Twilio Voice Assistant with Azure AI Foundry Agent

A real-time voice assistant that bridges Twilio's voice services with Azure AI Foundry Agents through WebSocket connections, featuring live transcription monitoring.

## 🏗️ Project Structure

```
claus-on-call-santa/
├── main.py                 # FastAPI application and endpoints
├── config.py               # Configuration and environment variables
├── ai_service.py           # Azure AI Foundry Agent service integration
├── session_manager.py      # Call session and transcription management
├── templates/
│   └── live_monitor.html   # Live transcription monitoring interface
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
└── README.md              # This file
```

## 🚀 Features

- **Real-time Voice Assistant**: Powered by Azure AI Foundry Agents for intelligent conversations
- **Live Transcription**: Real-time transcription of all calls with timestamps
- **Web Dashboard**: Beautiful live monitoring interface with Twilio branding
- **Session Management**: Automatic handling of multiple concurrent calls
- **Clean Architecture**: Modular code structure for easy maintenance
- **Fallback Support**: Automatically falls back to Azure OpenAI if Foundry Agent is unavailable

## 📋 Prerequisites

- Python 3.10+
- Azure AI Foundry project with a deployed agent
- Azure subscription with appropriate permissions
- Twilio account with phone number
- ngrok for local development tunneling

## ⚙️ Setup

### 1. Azure AI Foundry Agent Setup

First, ensure you have an Azure AI Foundry agent created:

1. Go to [Azure AI Foundry](https://ai.azure.com)
2. Create or select an AI project
3. Create an agent with your desired configuration
4. Note down your agent ID and project connection string

### 2. Local Environment Setup

1. **Clone and setup environment**:

   ```bash
   git clone <your-repo-url>
   cd claus-on-call-santa
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure environment variables**:

   ```bash
   cp .env.example .env
   # Edit .env with your Azure OpenAI and Twilio credentials
   ```

3. **Required environment variables**:

   ```env
   # Server
   PORT=8000
   DOMAIN=your-ngrok-domain.ngrok.io

   # Azure OpenAI
   AZURE_OPENAI_API_VERSION=2024-12-01-preview
   AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
   AZURE_OPENAI_KEY=your-api-key
   AZURE_OPENAI_DEPLOYMENT=your-model-deployment-name
   ```

4. **Start the server**:

   ```bash
   python main.py
   ```

5. **Setup ngrok tunnel**:

   ```bash
   ngrok http 8000
   ```

6. **Configure Twilio webhook**:
   - Point your Twilio phone number webhook to: `https://your-ngrok-domain.ngrok.io/twiml`

## 🎯 Usage

### Making Calls

1. Call your Twilio phone number
2. Start speaking with the AI assistant
3. The conversation will be transcribed in real-time

### Live Monitoring

1. Open `https://your-ngrok-domain.ngrok.io/live` in your browser
2. Active calls appear automatically in the sidebar
3. Click on any call to view its live transcription
4. Toggle auto-scroll for better viewing experience

### API Endpoints

- `POST /twiml` - Returns TwiML for Twilio webhooks
- `GET /live` - Live monitoring dashboard
- `GET /transcription/{call_sid}` - Get transcription for specific call
- `GET /active-calls` - List all active and recent calls
- `WebSocket /ws` - Real-time communication with Twilio

## 🏛️ Architecture

### Core Components

1. **Config (`config.py`)**
   - Centralized configuration management
   - Environment variable loading
   - Application settings

2. **AI Service (`ai_service.py`)**
   - Azure OpenAI integration
   - Message processing and response generation
   - Error handling for AI interactions

3. **Session Manager (`session_manager.py`)**
   - Call session lifecycle management
   - Real-time transcription storage
   - Conversation history tracking

4. **Main Application (`main.py`)**
   - FastAPI routes and WebSocket handling
   - Twilio integration
   - API endpoints

5. **Templates (`templates/`)**
   - HTML templates for web interfaces
   - Live monitoring dashboard
   - Twilio-branded styling

### Data Flow

1. **Call Initiation**: Twilio → `/twiml` → WebSocket connection
2. **Voice Processing**: User speech → Azure OpenAI → Response
3. **Transcription**: Real-time storage of all conversation
4. **Live Monitoring**: Web dashboard polls for updates

## 🎨 Customization

### Styling

- Edit `templates/live_monitor.html` for UI customization
- Twilio brand colors: Blue (#121C2D), Red (#DB132A)

### AI Behavior

- Modify `Config.SYSTEM_PROMPT` in `config.py`
- Adjust `MAX_COMPLETION_TOKENS` for response length

### Monitoring

- Change polling intervals in live monitoring JavaScript
- Add new API endpoints for additional functionality

## 🔧 Development

### Adding New Features

1. Create new modules in the root directory
2. Import and initialize in `main.py`
3. Add configuration in `config.py` if needed

### Testing
```bash
# Check for errors
python -c "import main, config, ai_service, session_manager"

# Run the application
python main.py
```

## 🚨 Troubleshooting

### Common Issues
1. **WebSocket connection fails**: Check ngrok domain in environment variables
2. **Azure OpenAI errors**: Verify API key and deployment name
3. **Template not found**: Ensure `templates/` directory exists

### Debugging
- Check console output for detailed error messages
- Verify all environment variables are set correctly
- Test Azure OpenAI connection independently

## 📝 License

MIT License - See LICENSE file for details