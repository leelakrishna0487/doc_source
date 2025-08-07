# Document Sourcing Platform - VS Code Setup Guide

## Complete Step-by-Step Procedure to Run the Project in VS Code

### Prerequisites Check

Before starting, ensure you have:
- ✅ VS Code installed
- ✅ Python 3.11+ installed
- ✅ Node.js 18+ installed
- ✅ Git installed

---

## PART 1: VS Code Setup and Project Opening

### Step 1: Open VS Code
1. Launch **Visual Studio Code**
2. If this is your first time, VS Code will show the Welcome tab

### Step 2: Open the Project Folder
1. Click **File** → **Open Folder** (or press `Ctrl+K Ctrl+O`)
2. Navigate to your project directory: `C:\APPS\doc_source\Document-Sourcing-V2`
3. Click **Select Folder**
4. VS Code will open the project and show the file explorer on the left

### Step 3: Install Required VS Code Extensions
1. Click the **Extensions** icon in the left sidebar (or press `Ctrl+Shift+X`)
2. Install these extensions one by one:

**Python Extensions:**
- Search for "Python" → Install **Python** by Microsoft
- Search for "Pylance" → Install **Pylance** by Microsoft
- Search for "Python Debugger" → Install **Python Debugger** by Microsoft

**Frontend Extensions:**
- Search for "ES7+ React/Redux/React-Native snippets" → Install it
- Search for "TypeScript Importer" → Install it
- Search for "Tailwind CSS IntelliSense" → Install it
- Search for "Auto Rename Tag" → Install it

**General Extensions:**
- Search for "GitLens" → Install **GitLens** by GitKraken
- Search for "Thunder Client" → Install **Thunder Client** (for API testing)

### Step 4: Configure VS Code Settings
1. Press `Ctrl+Shift+P` to open Command Palette
2. Type "Preferences: Open Settings (JSON)" and select it
3. Add these settings to your `settings.json`:

```json
{
    "python.defaultInterpreterPath": "./venv/Scripts/python.exe",
    "python.terminal.activateEnvironment": true,
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "typescript.preferences.importModuleSpecifier": "relative",
    "emmet.includeLanguages": {
        "javascript": "javascriptreact",
        "typescript": "typescriptreact"
    }
}
```

---

## PART 2: Python Environment Setup

### Step 5: Open Integrated Terminal
1. Press `Ctrl+`` (backtick) or go to **Terminal** → **New Terminal**
2. The terminal will open at the bottom of VS Code
3. Ensure you're in the project root directory

### Step 6: Create and Activate Python Virtual Environment
In the VS Code terminal, run these commands **one by one**:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# You should see (venv) at the beginning of your terminal prompt
```

### Step 7: Install Python Dependencies
```bash
# Upgrade pip first
python -m pip install --upgrade pip

# Install all project dependencies
pip install -r requirements.txt
```

**Note:** This will take 3-5 minutes as it installs many AI/ML libraries.

### Step 8: Select Python Interpreter in VS Code
1. Press `Ctrl+Shift+P` to open Command Palette
2. Type "Python: Select Interpreter" and select it
3. Choose the interpreter from your venv: `./venv/Scripts/python.exe`
4. VS Code will show the selected interpreter in the bottom status bar

---

## PART 3: Frontend Setup

### Step 9: Open Second Terminal for Frontend
1. Click the **+** button in the terminal panel to create a new terminal
2. Or press `Ctrl+Shift+`` to create a new terminal
3. Navigate to frontend directory:

```bash
cd frontend
```

### Step 10: Install Frontend Dependencies
```bash
# Install all Node.js dependencies
npm install
```

**Note:** This will take 2-3 minutes to install all React/TypeScript packages.

### Step 11: Verify Frontend Setup
```bash
# Check if all dependencies are installed
npm list --depth=0
```

---

## PART 4: Environment Configuration

### Step 12: Configure Environment Variables
1. In VS Code file explorer, locate the `.env` file in the project root
2. Click on `.env` to open it
3. The file should already have basic configuration, but verify these key settings:

```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=true

# Database Configuration (using embedded mode for now)
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE=dociq_crawling_integration

# Feature Flags (disable heavy features for initial testing)
ENABLE_CRAWLING=true
ENABLE_DOCIQ=false
ENABLE_EMBEDDINGS=false
```

---

## PART 5: Running the Project

### Step 13: Start the Backend Server
1. Make sure you're in the **first terminal** (with venv activated)
2. Ensure you're in the project root directory
3. Run the simple backend:

```bash
python simple_backend.py
```

**Expected Output:**
```
🚀 Starting Simple Backend...
📍 API will be available at: http://localhost:8000
📖 API docs at: http://localhost:8000/docs
INFO:     Started server process [XXXX]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### Step 14: Start the Frontend Server
1. Switch to the **second terminal** (the one in the frontend directory)
2. Start the development server:

```bash
npm run dev
```

**Expected Output:**
```
  VITE v5.x.x  ready in XXX ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

### Step 15: Verify Everything is Running
1. **Backend Check:** Open browser and go to `http://localhost:8000`
   - You should see: `{"message": "Document Sourcing Platform - Simple Mode"}`
2. **API Docs Check:** Go to `http://localhost:8000/docs`
   - You should see the FastAPI interactive documentation
3. **Frontend Check:** Go to `http://localhost:5173`
   - You should see the React application interface

---

## PART 6: VS Code Workspace Configuration

### Step 16: Create VS Code Workspace
1. Go to **File** → **Save Workspace As...**
2. Save as `document-sourcing-platform.code-workspace` in the project root
3. This will save your current setup for future sessions

### Step 17: Configure Debug Settings
1. Click **Run and Debug** icon in left sidebar (or press `Ctrl+Shift+D`)
2. Click **"create a launch.json file"**
3. Select **Python**
4. Replace the content with:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: FastAPI",
            "type": "python",
            "request": "launch",
            "program": "simple_backend.py",
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}",
            "env": {
                "PYTHONPATH": "${workspaceFolder}"
            }
        },
        {
            "name": "Python: Main App",
            "type": "python",
            "request": "launch",
            "module": "uvicorn",
            "args": ["app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"],
            "console": "integratedTerminal",
            "cwd": "${workspaceFolder}"
        }
    ]
}
```

---

## PART 7: Testing the Setup

### Step 18: Test API Endpoints
1. Install **Thunder Client** extension if not already installed
2. Click **Thunder Client** icon in left sidebar
3. Create a new request:
   - Method: **GET**
   - URL: `http://localhost:8000/api/crawlmaster/jobs`
   - Click **Send**
4. You should see mock job data returned

### Step 19: Test Frontend-Backend Connection
1. In the frontend (http://localhost:5173), navigate through the interface
2. Check browser developer tools (F12) for any console errors
3. Verify that API calls are working by checking the Network tab

---

## PART 8: Daily Development Workflow

### Step 20: Starting Development Session
**Every time you want to work on the project:**

1. **Open VS Code**
2. **Open the workspace:** File → Open Workspace → `document-sourcing-platform.code-workspace`
3. **Open two terminals:**
   - Terminal 1: Activate venv and run backend
   - Terminal 2: Navigate to frontend and run frontend

**Terminal 1 (Backend):**
```bash
venv\Scripts\activate
python simple_backend.py
```

**Terminal 2 (Frontend):**
```bash
cd frontend
npm run dev
```

### Step 21: Stopping the Servers
- **Stop Backend:** Press `Ctrl+C` in the backend terminal
- **Stop Frontend:** Press `Ctrl+C` in the frontend terminal

---

## PART 9: Troubleshooting Common Issues

### Issue 1: Python Virtual Environment Not Activating
**Solution:**
```bash
# Delete existing venv and recreate
rmdir /s venv
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Issue 2: Frontend Not Starting
**Solution:**
```bash
cd frontend
# Clear npm cache and reinstall
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Issue 3: Port Already in Use
**Backend (Port 8000):**
```bash
# Find and kill process using port 8000
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F
```

**Frontend (Port 5173):**
```bash
# Kill Node processes
taskkill /F /IM node.exe
```

### Issue 4: VS Code Not Recognizing Python Environment
1. Press `Ctrl+Shift+P`
2. Type "Python: Select Interpreter"
3. Choose `./venv/Scripts/python.exe`
4. Restart VS Code if needed

---

## PART 10: Next Steps for Development

### Step 22: Understanding the Project Structure
```
Document-Sourcing-V2/
├── app/                    # Backend Python code
│   ├── api/               # FastAPI endpoints
│   ├── models/            # Data models
│   ├── services/          # Business logic
│   └── main.py           # Main FastAPI app
├── frontend/              # React TypeScript frontend
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── pages/        # Page components
│   │   └── services/     # API services
├── simple_backend.py      # Simplified backend for testing
├── .env                   # Environment configuration
└── requirements.txt       # Python dependencies
```

### Step 23: Key Files to Understand
1. **`simple_backend.py`** - Minimal working backend
2. **`app/main.py`** - Full-featured backend (requires database)
3. **`frontend/src/App.tsx`** - Main React application
4. **`.env`** - Configuration settings

---

## Summary

You now have a complete VS Code development environment set up for the Document Sourcing Platform. The project includes:

- ✅ **Backend API** running on http://localhost:8000
- ✅ **Frontend Interface** running on http://localhost:5173  
- ✅ **VS Code configured** with proper extensions and debugging
- ✅ **Development workflow** established

**Quick Start Commands:**
```bash
# Terminal 1 (Backend)
venv\Scripts\activate
python simple_backend.py

# Terminal 2 (Frontend)  
cd frontend
npm run dev
```

The platform is now ready for development and testing!