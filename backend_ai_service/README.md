# Backend AI Service
Respiree backend to run the AI service.

## Install Prerequisites 

- Install Anaconda 
`https://docs.anaconda.com/anaconda/install/mac-os/`

- Create a new Anaconda environment, making sure the modules specified inside `requirements.txt` are installed.

## Installing configuration

- Refer to `sample.env` for an example of how to setup the configuration for different environments

- Rename `sample.env` file to `.env` and place it under `~/respiree-env/data-processing`


## Set up a Django Project
- Create a Django Project by running
```python
django-admin startproject <project_name>
```
- Create an app by running
```python
python manage.py startapp <app_name>
```
- Create data model by running
```python
python manage.py makemigrations <app name>
python manage.py migrate <app name>
```

## Running the server

- To run the server, inside `run_server.sh`, change `CONDA_ENV` to the Anaconda environment that you have set up.

- Execute `./run_server.sh`

## Running the test cases

- To run the server, inside `run_tests.sh`, change `CONDA_ENV` to the Anaconda environment that you have set up.

- Execute `./run_tests.sh`
