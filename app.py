import os
import subprocess
from fastapi import FastAPI, HTTPException, Header
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Apna secret PIN yahan set karein taake sirf aap use kar sakein
APP_PIN = os.getenv("APP_PIN", "1234")

def run_script(cmd_list):
    env = os.environ.copy()
    env["SEC_USER_AGENT"] = os.getenv("SEC_USER_AGENT", "TraderUser trader@example.com")
    result = subprocess.run(cmd_list, capture_output=True, text=True, env=env, timeout=45)
    return result.stdout if result.returncode == 0 else f"Error:\n{result.stderr}\n{result.stdout}"

@app.get("/", response_class=HTMLResponse)
def home():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/run")
def execute_tool(action: str, ticker: str = "TSLA", x_pin: str = Header(None)):
    if x_pin != APP_PIN:
        raise HTTPException(status_code=401, detail="Galat PIN! Access Denied.")

    ticker = ticker.upper().strip()
    
    if action == "scan_daily":
        output = run_script(["python", "trader-scanner/scan.py", "daily"])
    elif action == "scan_orb":
        output = run_script(["python", "trader-scanner/scan.py", "orb"])
    elif action == "news":
        output = run_script(["python", "trader-news/news.py", "--tickers", ticker, "--hours", "24"])
    elif action == "entry":
        output = run_script(["python", "trader-entry/entry.py", "check", ticker, "--setup", "orb"])
    elif action == "analyst":
        output = run_script(["python", "trader-analyst/facts.py", ticker])
    elif action == "pelosi":
        output = run_script(["python", "trader-pelosi/ptr.py", "index", "--member", "pelosi"])
    else:
        raise HTTPException(status_code=400, detail="Unknown action")

    return {"status": "ok", "output": output}