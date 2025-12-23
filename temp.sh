cd /mnt/c/Users/sebas/Documents/Code/Kalkyl
ls -la .venv
source .venv/bin/activate
which python
python -c "import flask; print(flask, getattr(flask,'__file__', None))"
python -m pip show flask
