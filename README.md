# papers-forwarder

Forwards new posts from a Telegram channel to a list of your contacts,
6x/day via GitHub Actions. Logs in as your user account (Telethon), so it
works on private channels you're only a subscriber of.

## Local test (do this first)

```bash
cd ~/papers
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# edit .env: put your API_ID, API_HASH, SOURCE_ID, RECIPIENTS

# 1) Log in once — creates papers_session.session
python gen_session.py

# 2) First run seeds state, forwards nothing
python forward_papers.py
# expect: "First run — seeded state at message id N. Nothing forwarded."

# 3) Wait for a new post in the channel, then run again
python forward_papers.py
# expect: "msg <id> -> +91... ok" lines and "Forwarded N message(s)..."
```

If both runs look right locally, you're ready to push to GitHub.

## Deploy to GitHub Actions

1. Create a **private** repo on GitHub.
2. Base64-encode the session for the secret:
   ```bash
   base64 -i papers_session.session | pbcopy
   ```
3. Repo → Settings → Secrets and variables → Actions. Add:
   - `API_ID`
   - `API_HASH`
   - `SESSION_B64` (paste from clipboard)
   - `RECIPIENTS` (e.g. `+919999999999,+919888888888`)
   - `SOURCE_ID` (e.g. `-1001463757727`)
4. Push the repo:
   ```bash
   git init -b main
   git add .
   git commit -m "initial papers forwarder"
   git remote add origin git@github.com:<you>/papers-forwarder.git
   git push -u origin main
   ```
5. Actions tab → forward-papers → Run workflow (manual). First run seeds state.

## Stop / pause

GitHub repo → Actions → forward-papers → ⋯ → Disable workflow.
