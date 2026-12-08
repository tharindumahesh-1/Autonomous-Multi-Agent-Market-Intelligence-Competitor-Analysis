# CompetiScout - Setup Guide

## Prerequisites

- Python 3.10 or higher
- pip package manager
- Internet connection
- API keys for Google Gemini and Tavily

---

## Step-by-Step Installation

### 1. Install Python Dependencies

```bash
# Navigate to project directory
cd d:\pythonP\AIProject1

# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Upgrade pip
python -m pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt
```

### 2. Obtain API Keys

#### Google Gemini API Key
1. Visit: https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key

#### Tavily API Key
1. Visit: https://tavily.com
2. Sign up for an account
3. Navigate to API section
4. Copy your API key

### 3. Configure Environment

```bash
# Copy the example environment file
copy .env.example .env

# Edit .env file and add your API keys:
# GOOGLE_API_KEY=your_actual_key_here
# TAVILY_API_KEY=your_actual_key_here
```

### 4. Verify Installation

```bash
# Test configuration
python -c "from config import Config; Config.validate(); print('✅ Configuration valid!')"
```

---

## Running the Application

### Option 1: Streamlit UI (Recommended)

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Option 2: Python Script

```bash
python examples.py
```

### Option 3: Programmatic Usage

```python
from workflow import CompetiScoutWorkflow

workflow = CompetiScoutWorkflow()
result = workflow.run("Your industry query here")
print(result["final_report"]["content"])
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError"
**Solution:** Ensure virtual environment is activated and all packages are installed:
```bash
pip install -r requirements.txt
```

### Issue: "API Key not found"
**Solution:** Check that `.env` file exists and contains valid keys:
```bash
type .env  # Windows
cat .env   # macOS/Linux
```

### Issue: "FAISS installation failed"
**Solution:** Install FAISS separately:
```bash
pip install faiss-cpu
```

### Issue: "Streamlit not opening"
**Solution:** Manually open the URL:
```bash
# Look for this in terminal output:
# Local URL: http://localhost:8501
# Network URL: http://192.168.x.x:8501
```

---

## Running Tests

```bash
# Run all tests
pytest test_agents.py -v

# Run specific test
pytest test_agents.py::TestStrategistAgent -v
```

---

## Project Structure After Setup

```
AIProject1/
├── venv/                    # Virtual environment (not committed)
├── faiss_index/            # Vector database storage (created on first run)
├── reports/                # Exported reports (created on first run)
├── agents/                 # Agent implementations
├── .env                    # Your API keys (not committed)
├── config.py              # Configuration
├── workflow.py            # Orchestration
├── vector_store.py        # FAISS management
├── app.py                 # Streamlit UI
├── examples.py            # Usage examples
├── test_agents.py         # Unit tests
└── README.md              # Documentation
```

---

## Next Steps

1. ✅ Run the Streamlit app: `streamlit run app.py`
2. ✅ Try an example query: "AI writing tools for marketers"
3. ✅ Explore the Q&A feature
4. ✅ Export your first report

---

## Performance Optimization

### Speed Up Analysis
- Reduce number of competitors scraped (default: 5)
- Use "basic" search depth instead of "advanced"
- Limit search queries per step

### Reduce API Costs
- Tavily: Free tier has 1000 searches/month
- Gemini: Free tier has generous limits
- Consider caching frequent queries

---

## Advanced Configuration

Edit `config.py` to customize:

```python
# Model Settings
GEMINI_MODEL = "gemini-1.5-pro"  # or "gemini-1.5-flash" for faster responses
TEMPERATURE = 0.3  # Lower = more deterministic

# Search Settings
TAVILY_MAX_RESULTS = 10  # Results per search
TAVILY_SEARCH_DEPTH = "advanced"  # or "basic"

# Scraping Settings
REQUEST_TIMEOUT = 10  # Seconds
MAX_CONTENT_LENGTH = 50000  # Characters per page
```

---

## Support & Resources

- **Documentation**: See README.md
- **Examples**: Run `python examples.py`
- **Issues**: Check troubleshooting section above
- **Code**: Review inline comments in source files

---

**You're all set! 🚀 Start analyzing your competition now.**
