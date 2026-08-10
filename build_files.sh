#!/bin/bash
echo "Building the project..."
python3 -m pip install -r requirements.txt --break-system-packages
export PYTHONPATH=$PYTHONPATH:$(python3 -c "import site; print(site.getusersitepackages())")
python3 manage.py collectstatic --noinput --clear
echo "Build Completed!"
