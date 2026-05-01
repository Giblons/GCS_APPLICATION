#!/bin/bash
# Absolute path to the virtual environment's python
PYTHON_PATH="/home/giblon/object-detection/.venv/bin/python3"
# Absolute path to the GCS main script
APP_PATH="/home/giblon/Thesis_Master/GCS/main.py"

# Force the app to use the correct Qt platform plugin
export QT_QPA_PLATFORM_PLUGIN_PATH=""

# Disable GPU acceleration to fix shared_image_manager errors and lag
export QTWEBENGINE_DISABLE_GPU=1

# Run the application
$PYTHON_PATH "$APP_PATH" --no-sandbox
