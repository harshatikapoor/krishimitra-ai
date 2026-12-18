# KrishiMitra AI — Installation Guide (for beginners)

Commands go in the **VS Code terminal** (menu: Terminal → New Terminal) unless stated.

## STEP 1: Install these once
Python 3.10+ (python.org — tick **"Add Python to PATH"**), Git, VS Code, Chrome.
Check: `python --version` → shows e.g. `Python 3.12.x`.

## STEP 2: Extract the ZIP
1. Download `KrishiMitraAI.zip`. Right-click → **Extract All…** → Extract.
2. Open VS Code → File → **Open Folder** → select the inner `KrishiMitraAI` folder (the one containing `manage.py`).
3. First file to read: `README.md`. Error? Make sure you opened the folder that directly contains `manage.py`.

## STEP 3: Set up Python
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Expect `(venv)` at the start of the line, then "Successfully installed…".
- `python not recognised` → reinstall Python with "Add to PATH", restart VS Code. Or try `py -m venv venv`.
- Activation blocked ("running scripts is disabled") → run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again.
- pip errors → run `python -m pip install --upgrade pip`, check internet, retry.

## STEP 4: Gemini API key
1. Open https://aistudio.google.com → sign in → **Get API key** → **Create API key** (choose or create a project) → copy it.
2. In VS Code Explorer, right-click `.env.example` → Copy, Paste, rename the copy to **`.env`** (same folder as `manage.py`).
3. Open `.env`. Replace `PASTE_YOUR_GEMINI_API_KEY_HERE` with your key (no quotes, no spaces). Also replace `PASTE_YOUR_DJANGO_SECRET_KEY_HERE` with any long random text (or generate: `python -c "import secrets;print(secrets.token_urlsafe(50))"`). Save (Ctrl+S).
4. Never paste the key in HTML/JS, GitHub or websites. `.env` is already in `.gitignore`.
5. Verify: do a photo check in Step 5. A key problem shows "Gemini rejected the API key". Free quotas are limited and can change; a "usage limit" message means wait or check AI Studio. An AI Pro subscription is separate from API access.

## STEP 5: Run the project
```
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Expect "Starting development server at http://127.0.0.1:8000/". Open **http://127.0.0.1:8000** in Chrome. (Admin: /admin/.) Stop server: Ctrl+C.
Test checklist (tick each):
- [ ] Register (choose Gujarati) → lands on dashboard
- [ ] Check crop photo → report appears in Gujarati
- [ ] Switch to Hindi/English → new report in that language
- [ ] Upload a text file renamed .jpg → friendly error
- [ ] Chat question → answer; follow-up uses earlier messages
- [ ] Microphone (Chrome) → speaks/answers or shows a clear fallback message
- [ ] Weather page: type your village, and "Use my location"
- [ ] History: filter by crop, delete a record
- [ ] Log in as a second farmer: cannot see the first one's reports
- [ ] `python manage.py test` → "OK"
Errors: "no such table" → run `migrate`. "Port in use" → `python manage.py runserver 8001`.

## STEP 6: Uploaded photos
Django creates `media/uploads/<year>/<month>/` automatically — no manual folder needed. Photos are resized to 1280 px JPEG. They are shown only through a login-protected URL, not a public folder. Test: Step 5 checklist, then look in `media/uploads`. `media/*` is git-ignored so photos never go to GitHub.

## STEP 7: GitHub
1. github.com → New repository (e.g. `krishimitra-ai`), Private, no README.
2. In the terminal:
```
git init
git add .
git status
git commit -m "First version"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/krishimitra-ai.git
git push -u origin main
```
3. **Check `git status` does NOT list `.env`, `db.sqlite3` or `media/` files.** If `.env` ever got pushed, delete that key in AI Studio and make a new one.
Later changes: `git add .` → `git commit -m "what changed"` → `git push`.

## STEP 8: Deployment (overview)
Hosting platforms and free-tier limits change — check current pricing first. Options: PythonAnywhere, Render, Railway.
1. Set environment variables on the host: `GEMINI_API_KEY`, `SECRET_KEY` (new random), `DEBUG=False`, `ALLOWED_HOSTS=yourdomain`, `CSRF_TRUSTED_ORIGINS=https://yourdomain`.
2. Install command `pip install -r requirements.txt`; run `python manage.py collectstatic --noinput` and `python manage.py migrate`; start with `gunicorn config.wsgi` (add `gunicorn` to requirements.txt; PythonAnywhere uses its own WSGI setup).
3. Database: SQLite resets on many free hosts. For real use, create a PostgreSQL database and change the `DATABASES` block in `config/settings.py` (needs `psycopg[binary]`).
4. Static files: served by WhiteNoise after `collectstatic`. Uploaded photos: many hosts delete local files on restart — use a persistent disk or object storage (needs extra code/cost).
5. After deploying: open the site on HTTPS, register, upload a photo, chat, check weather, and check `/admin/` loads with styling.

## STEP 9: Troubleshooting
| Problem | Fix |
|---|---|
| `python` not recognised | Reinstall with "Add to PATH"; try `py` |
| `pip` errors | Upgrade pip; check internet; one package at a time |
| `ModuleNotFoundError` | Activate venv (`venv\Scripts\activate`), run `pip install -r requirements.txt` |
| "API key is missing / rejected" | Check `.env` is named exactly `.env`, no spaces/quotes, saved, then restart server |
| "usage limit" (quota) | Wait, reduce tests, check quota/billing in AI Studio |
| "model name not found" | Change `GEMINI_MODEL` in `.env` to a current model listed in the Gemini docs |
| "not a valid photo" | Use JPG/PNG/WEBP under 8 MB |
| Database errors | `python manage.py migrate`; as last resort (loses data) delete `db.sqlite3` and migrate again |
| Page has no styling | Bootstrap loads from the internet (CDN) — check connection; hard-refresh Ctrl+F5 |
| Site not opening | Is `runserver` still running? Use http:// not https:// locally |
| Deployment 400/DisallowedHost | Set `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` |
