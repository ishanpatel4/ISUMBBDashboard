# ISU MBB Player Load Dashboard

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Passwords

Set via environment variables (or defaults are used):

| Variable | Default | Purpose |
|---|---|---|
| `DASHBOARD_PASSWORD` | `cyclones` | Required to view the dashboard |
| `UPLOAD_PASSWORD` | `cyclones2025` | Required to upload/delete CSV files |

**To change passwords before deploying:**
```bash
export DASHBOARD_PASSWORD="your_view_password"
export UPLOAD_PASSWORD="your_upload_password"
streamlit run app.py
```

Or on Streamlit Cloud, set them in **Settings → Secrets**:
```toml
DASHBOARD_PASSWORD = "your_view_password"
UPLOAD_PASSWORD = "your_upload_password"
```

## How It Works

- **Anyone** with the dashboard password can view all charts and data.
- **Uploaders** also need the upload password to add/remove CSV files.
- Uploaded files are saved to `data/practice/` and `data/game/` on disk.
- Files **persist** between sessions — data is never lost on page refresh.
- Uploading a file with the same name replaces it; uploading a new name adds to the dataset.
- Use the 🗑️ button next to any file to delete it.

## Deploying to Streamlit Community Cloud (free)

1. Push this folder to a GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io) and connect your repo.
3. Set secrets in the Streamlit Cloud dashboard under **Settings → Secrets**.

> **Note:** Streamlit Community Cloud resets the filesystem on each deploy.  
> For true persistence in the cloud, swap the `data/` folder for an S3 bucket  
> or use `st.experimental_memo` with a database. For local/server hosting, the  
> file-based approach works perfectly.
