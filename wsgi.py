"""WSGI entry point for hosting (PythonAnywhere / gunicorn / Render ...).
    gunicorn wsgi:application
"""
from app import app as application   # noqa: F401
