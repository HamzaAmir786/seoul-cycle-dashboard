# Deploy Seoul Cycle on Streamlit Community Cloud

## On the laptop where GitHub is logged in

1. Extract the ZIP file. Open the dashboard_project folder.
2. On https://github.com/new create a repository named seoul-cycle-dashboard.
3. Choose Public only if you are comfortable sharing the source and student details shown in the dashboard. Otherwise use a private repository and configure authorized access.
4. Select Create repository. If the repository is empty, click the link to upload an existing file. Otherwise choose Add file > Upload files.
5. Upload the CONTENTS of dashboard_project (not an outer ZIP). Keep the data/ and notebooks/ folders with their files. Include the .streamlit folder if possible and confirm that it contains config.toml. app.py and requirements.txt must be at the repository root.
6. Commit the changes.

Optional Git commands, if Git is installed and authentication is already configured, run from the extracted dashboard_project folder:

```powershell
git init
git add .
git commit -m "Add Seoul Cycle dashboard"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/seoul-cycle-dashboard.git
git push -u origin main
```

## Streamlit Community Cloud

1. Open https://share.streamlit.io/ and sign in.
2. Connect the same GitHub account that owns the repository (authorize only the access needed).
3. Click Create app and select the option for an existing app.
4. Repository: YOUR-USERNAME/seoul-cycle-dashboard
5. Branch: main
6. Main file path: app.py
7. Advanced settings: select Python 3.12 if offered. No secrets are required.
8. Choose Deploy. Wait for the app to finish installing dependencies and start.
9. Open the generated dashboard URL. Test date, season, slider, multiselect, search, and reset. Copy the actual URL and submit it if required.

Do not submit a guessed URL. Open it on another device to confirm that the instructor can access it with the chosen privacy settings.

Official guide: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
