# ACWA NetCDF Daily Data Demo

This package contains:
- `index.html` - frontend
- `serve.py` - FastAPI backend
- `inmaps.nc` - NetCDF input
- `requirements.txt` - Python dependencies
- `render.yaml` - Render deployment configuration

## Local run

```bash
pip install -r requirements.txt
uvicorn serve:app --host 0.0.0.0 --port 5000
```

Open:
http://127.0.0.1:5000

## Important deployment note

The frontend uses `window.location.origin` by default, so when the frontend and backend are served by the same deployment, no localhost URL is required.

The backend reads `inmaps.nc` from the project directory unless `NC_FILE` is set.

The backend listens on `0.0.0.0` and uses the hosting platform's `PORT` environment variable.

## Render

Push this folder to a GitHub repository and create a Render Web Service using the included `render.yaml`.

This is intended as a demo deployment. The NetCDF is loaded into memory when the service starts and COG slices are cached under `cog_cache/`.
