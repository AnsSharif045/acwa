# from titiler.application.main import app
# from fastapi.middleware.cors import CORSMiddleware
# import uvicorn

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# if __name__ == "__main__":
#     uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
import xarray as xr
import rioxarray
import os
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from titiler.core.factory import TilerFactory
import uvicorn

# ---- Load NetCDF once (stays in memory) ----
NC_FILE = os.getenv("NC_FILE", os.path.join(os.path.dirname(__file__), "inmaps.nc"))
ds = xr.open_dataset(NC_FILE)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(BASE_DIR, "cog_cache"), exist_ok=True)

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])

# ---- Endpoint: build a COG for a chosen variable + day ----
@app.get("/slice")
def make_slice(variable: str = Query("precip"), day: int = Query(0)):
    out = os.path.join(BASE_DIR, "cog_cache", f"{variable}_{day}.tif")
    if not os.path.exists(out):          # cache: build only once per slice
        da = ds[variable].isel(time=day)
        da = da.rio.write_crs("EPSG:4326")
        da = da.rio.set_spatial_dims(x_dim="longitude", y_dim="latitude")
        da.rio.to_raster(out, driver="COG", compress="deflate")
    # return absolute path for TiTiler
    date_str = str(ds.time.values[day])[:10]
    return {"cog": os.path.abspath(out).replace("\\", "/"), "date": date_str}

@app.get("/point")
def get_point(lat: float = Query(...), lon: float = Query(...), day: int = Query(0)):
    result = {"date": str(ds.time.values[day])[:10], "lat": lat, "lon": lon, "values": {}}
    for var in ds.data_vars:
        try:
            val = ds[var].isel(time=day).sel(
                latitude=lat, longitude=lon, method="nearest"
            ).values
            result["values"][var] = round(float(val), 3)
        except Exception as e:
            result["values"][var] = None
    return result

@app.get("/timeseries")
def get_timeseries(lat: float = Query(...), lon: float = Query(...)):
    result = {"lat": lat, "lon": lon, "dates": [], "series": {}}
    # saari dates
    result["dates"] = [str(t)[:10] for t in ds.time.values]
    # har variable ka poore saal ka data us point par
    for var in ds.data_vars:
        try:
            vals = ds[var].sel(
                latitude=lat, longitude=lon, method="nearest"
            ).values
            result["series"][var] = [round(float(v), 3) for v in vals]
        except Exception:
            result["series"][var] = []
    return result

# ---- Attach TiTiler (serves the COG tiles) ----
cog = TilerFactory()
app.include_router(cog.router, prefix="/cog")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", "5000")))