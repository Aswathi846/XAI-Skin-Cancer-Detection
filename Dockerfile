# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Install system dependencies for OpenCV and C++ (Updated for Debian Trixie)
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory
WORKDIR /app

# Copy the requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Hugging Face Spaces strictly requires port 7860
EXPOSE 7860

# Create an inline shell script to spin up the API in the background (&) 
# and keep Streamlit running in the foreground on HF's assigned port (7860)
CMD ["sh", "-c", "uvicorn api.main:app --host 127.0.0.1 --port 8000 & streamlit run app_gui.py --server.port=7860 --server.address=0.0.0.0 --server.enableXsrfProtection=false"]