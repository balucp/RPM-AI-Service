# Use the official Python image as a base
FROM python:3.10-slim

# Set environment variables
ENV PYTHONUNBUFFERED 1

# Set work directory
WORKDIR /app

# Install git and other dependencies
RUN apt-get update && apt-get install -y git

# Copy .env and shell script
COPY .env.dev ./
COPY replace_git_credentials.sh ./

# Make the shell script executable
RUN chmod +x replace_git_credentials.sh

# Copy the requirements file
COPY requirements.txt /app/

# Execute the shell script to replace credentials in requirements.txt
RUN ./replace_git_credentials.sh

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the project
COPY . /app/

# Set the work directory to the Django project directory
WORKDIR /app/backend_ai_service

# Expose port 8000 for Django
EXPOSE 8000

# Run Django development server
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
