# Viraasat
An AI-powered application that identifies monuments from images and geographic location, featuring a built-in conversational chatbot — all running locally using Ollama with LLaVA (vision) and Mistral (language) models, served through a Streamlit web interface.
✨ Features

🖼️ Image-based monument recognition using LLaVA (multimodal vision model)
📍 Location-aware identification using GPS coordinates or manual city/country input
💬 Built-in conversational chatbot powered by Mistral for follow-up Q&A
📊 Monument database backed by CSV data (monuments.csv, monuments2.csv)
🔒 100% local inference — no API keys, no cloud, no data leaves your machine
🌐 Streamlit web UI — clean, interactive browser-based interface


🧠 Models Used
ModelRoleSizellavaVisual recognition — analyzes the uploaded image to identify the monument~4.5 GBmistralLanguage chatbot — answers follow-up questions about the monument~4.1 GB
Both models are served locally via Ollama.

📁 Project Structure
TC MONUMENT RECOGNITION/
│
├── data/
│   ├── monuments.csv          # Primary monument dataset (names, locations, metadata)
│   └── monuments2.csv         # Extended/supplementary monument data
│
├── venv/                      # Python virtual environment (not committed to git)
│
├── app.py                     # Streamlit frontend — main entry point
├── chatbot.py                 # Mistral chatbot logic and conversation manager
├── pipeline.py                # Core recognition pipeline (LLaVA + location context)
├── requirements.txt           # Python dependencies
└── test_cli.py                # CLI-based test runner for pipeline and chatbot

🛠️ Prerequisites
DependencyVersionNotesOllama≥ 0.1.30Local model serverPython≥ 3.9python.orgRAM≥ 8 GB16 GB recommendedStorage≥ 10 GB freeFor LLaVA + Mistral weights

🚀 Installation
1. Install Ollama
macOS / Linux:
bashcurl -fsSL https://ollama.com/install.sh | sh
Windows:
Download the installer from https://ollama.com/download
2. Pull the Required Models
bashollama pull llava
ollama pull mistral
Verify models are ready:
bashollama list
3. Clone the Repository
bashgit clone https://github.com/your-username/tc-monument-recognition.git
cd tc-monument-recognition
4. Create and Activate Virtual Environment
bashpython -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
5. Install Dependencies
bashpip install -r requirements.txt

▶️ Running the App
Step 1 — Start the Ollama Server
bashollama serve

Runs at http://localhost:11434 by default. Keep this terminal open.

Step 2 — Launch the Streamlit App
bashstreamlit run app.py
The app opens automatically at http://localhost:8501 in your browser.

🖥️ Using the App

Upload an image of a monument or landmark via the Streamlit file uploader
Enter your location (optional) — city name or country to improve recognition accuracy
Click Recognize — LLaVA analyzes the image and identifies the monument
Chat with the bot — ask follow-up questions using the chatbot panel, such as:

"When was it built?"
"Who was the architect?"
"What is the historical significance?"
"How many visitors does it receive per year?"




🧩 Module Overview
app.py — Streamlit Frontend
The main entry point. Handles the web UI: image upload widget, location input, recognition results display, and the chat interface. Calls pipeline.py for recognition and chatbot.py for conversation.
pipeline.py — Recognition Pipeline
Encodes the uploaded image to base64 and sends it to LLaVA via the Ollama API. Combines visual analysis with optional location context to produce an accurate monument identification. Returns structured results (name, description, confidence) to the frontend.
chatbot.py — Mistral Chatbot
Receives the monument context (from pipeline.py) as a system prompt and manages multi-turn conversation with Mistral. Maintains session history so the chatbot can answer follow-up questions coherently.
data/monuments.csv & data/monuments2.csv
Structured datasets used for context enrichment — containing monument names, locations, historical facts, and metadata. The pipeline cross-references these after LLaVA identification to provide richer responses.
test_cli.py — CLI Test Runner
A command-line script to test the recognition pipeline and chatbot without the Streamlit UI. Useful for development and debugging.
bashpython test_cli.py --image data/sample.jpg --location "Paris, France"

⚙️ How It Works
┌──────────────────────────────────────────────────┐
│              Streamlit Web UI (app.py)            │
│    [ Image Upload ]  [ Location Input ]  [ Chat ] │
└───────────┬───────────────────────┬──────────────┘
            │                       │
     Image + Location          User question
            │                       │
            ▼                       ▼
   ┌─────────────────┐    ┌──────────────────────┐
   │  pipeline.py    │    │     chatbot.py        │
   │  LLaVA model    │───▶│   Mistral model       │
   │  (vision)       │    │   (conversation)      │
   └────────┬────────┘    └──────────┬────────────┘
            │                        │
            ▼                        ▼
   ┌──────────────────────────────────────────────┐
   │           data/monuments.csv                 │
   │           data/monuments2.csv                │
   │      (context enrichment & validation)       │
   └──────────────────────────────────────────────┘

📦 requirements.txt
streamlit>=1.32.0
ollama>=0.1.8
Pillow>=10.0.0
requests>=2.31.0
pandas>=2.0.0
python-dotenv>=1.0.0

🧪 Testing
Run the CLI test suite:
bashpython test_cli.py
Test a specific image with location context:
bashpython test_cli.py --image path/to/image.jpg --location "Rome, Italy"

🐛 Troubleshooting
IssueSolutionConnection refused on port 11434Run ollama serve in a separate terminalmodel not found: llavaRun ollama pull llavamodel not found: mistralRun ollama pull mistralStreamlit page not loadingEnsure venv is activated and you're in the project rootSlow image recognitionClose background apps; ensure ≥ 8 GB RAM is freeWrong monument identifiedAdd location context — significantly improves accuracyChatbot gives generic answersVerify pipeline.py returned a valid recognition resultCSV not found errorConfirm data/monuments.csv and data/monuments2.csv exist

🛡️ Privacy

All inference runs entirely on your local machine
No images, queries, or location data are sent to external servers
No API keys or internet connection required after initial model download


🗺️ Roadmap

 Multi-language chatbot responses
 Nearby monument suggestions using map integration
 Confidence score display in the Streamlit UI
 Support for video / frame extraction
 Export recognition results as PDF report
 Docker container for one-click deployment


🤝 Contributing

Fork the repository
Create a feature branch: git checkout -b feature/your-feature
Make changes and test with test_cli.py
Submit a pull request


📄 License
This project is licensed under the MIT License — see LICENSE for details.

🙏 Acknowledgements

Ollama — local LLM inference runtime
LLaVA — Large Language and Vision Assistant
Mistral AI — Mistral 7B language model
Streamlit — web UI framework


<p align="center">Built with ❤️ using open-source AI — no cloud required.</p>
