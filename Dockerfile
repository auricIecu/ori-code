# Python image to use.
FROM python:3.12-slim

# Set the working directory to /app
WORKDIR /app


# copy the requirements file used for dependencies
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir --trusted-host pypi.python.org -r requirements.txt

# Copy the rest of the working directory contents into the container at /app
COPY . .

# Define environment variable
ENV PYDEVD_DISABLE_FILE_VALIDATION=1


# Run app.py when the container launches
#CMD ["uvicorn", "app.app:app", "--host", "0.0.0.0", "--port", "8000"]
#CMD ["uvicorn", "app.app:app", "--host", "0.0.0.0", "--port", "$PORT"]
CMD ["sh", "-c", "uvicorn app.app:app --host 0.0.0.0 --port $PORT"]
#CMD ["fastapi", "run", "app/app.py", "--port", "8000"]
#CMD ["python", "app.py"]
