#!/bin/bash

# Load environment variables from .env file
set -a
source .env.dev
set +a

# Define the requirements file
REQUIREMENTS_FILE="requirements.txt"

# Check if the requirements file exists
if [[ ! -f $REQUIREMENTS_FILE ]]; then
  echo "$REQUIREMENTS_FILE not found!"
  exit 1
fi

# Replace placeholders in the requirements file with actual values
sed -i "s|<<GIT_USERNAME>>|${GIT_USERNAME}|g" $REQUIREMENTS_FILE
sed -i "s|<<GIT_TOKEN>>|${GIT_TOKEN}|g" $REQUIREMENTS_FILE

echo "Git credentials replaced in $REQUIREMENTS_FILE"
