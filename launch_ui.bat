@echo off
echo 🎓 Starting Adaptive Learning System UI...
echo.
echo Installing/updating dependencies...
pip install -r requirements.txt
echo.
echo 🚀 Launching Streamlit UI...
echo.
echo 💡 The UI will open in your default browser automatically.
echo    If it doesn't, go to: http://localhost:8501
echo.
echo Press Ctrl+C to stop the server when you're done testing.
echo.
streamlit run streamlit_app.py
