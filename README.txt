# Mr. Confidence

## Files
- `app.py`: the Streamlit confidence coach app.
- `requirements.txt`: Python packages needed by the app.
- `packages.txt`: FFmpeg system package for Streamlit Community Cloud.
- `confidence_topics.csv`: practice topics shown inside the app.

## Run locally
1. Install Python 3.11 if possible.
2. Open a terminal in this folder.
3. Install the Python packages: `python -m pip install -r requirements.txt`
4. Install FFmpeg and make sure `ffmpeg -version` works.
5. Start the app: `python -m streamlit run app.py`

Then open the local address shown in the terminal (usually http://localhost:8501).

## Important
The app analyzes spoken words and a few simple speech habits. Its scores are estimates,
not a true measurement of confidence. The first version does not have accounts or
private video storage, so do not upload private or sensitive videos.
