from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from PIL import Image, ImageOps
import io, zipfile

app = FastAPI(title="HyperCatalog API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

FIELDS = [
    "Brand", "Product Name", "Model Number", "Category", "Sub Category",
    "Description", "Key Features", "Capacity", "Dimensions", "Power",
    "Voltage", "Material", "Warranty", "Replacement Policy", "Return Policy"
]

@app.get("/health")
def health():
    return {"status": "ok", "service": "hypercatalog-api"}

@app.post("/api/images/process")
async def process_images(files: list[UploadFile] = File(...)):
    if not files:
        raise HTTPException(400, "No images uploaded")
    zip_buffer = io.BytesIO()
    count = 0
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as z:
        for uploaded in files:
            data = await uploaded.read()
            try:
                img = Image.open(io.BytesIO(data)).convert("RGB")
            except Exception as exc:
                raise HTTPException(400, f"Invalid image: {uploaded.filename}") from exc
            fitted = ImageOps.contain(img, (460, 460))
            canvas = Image.new("RGB", (500, 500), "white")
            x, y = (500 - fitted.width)//2, (500 - fitted.height)//2
            canvas.paste(fitted, (x, y))
            out = io.BytesIO()
            canvas.save(out, format="JPEG", quality=95, optimize=True)
            safe = (uploaded.filename or "image").rsplit(".", 1)[0]
            z.writestr(f"{safe}_500x500.jpg", out.getvalue())
            count += 1
    zip_buffer.seek(0)
    return StreamingResponse(zip_buffer, media_type="application/zip", headers={"Content-Disposition": f'attachment; filename="hypercatalog_500x500_{count}.zip"'})

@app.post("/api/catalog/normalize")
async def normalize_catalog(file: UploadFile = File(...)):
    import pandas as pd
    name = (file.filename or "").lower()
    data = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(data)) if name.endswith(".csv") else pd.read_excel(io.BytesIO(data))
    except Exception as exc:
        raise HTTPException(400, "Could not read CSV/XLSX file") from exc
    aliases = {
        "brand name":"Brand", "brand":"Brand", "model":"Model Number", "model no":"Model Number", "model number":"Model Number",
        "product":"Product Name", "product name":"Product Name", "category":"Category", "subcategory":"Sub Category", "sub-category":"Sub Category",
        "description":"Description", "features":"Key Features", "capacity":"Capacity", "dimension":"Dimensions", "dimensions":"Dimensions",
        "power":"Power", "voltage":"Voltage", "material":"Material", "warranty":"Warranty", "replacement":"Replacement Policy", "return":"Return Policy"
    }
    df.columns = [str(c).strip() for c in df.columns]
    df = df.rename(columns={c: aliases.get(c.lower(), c) for c in df.columns})
    for field in FIELDS:
        if field not in df.columns:
            df[field] = ""
    return {"fields": FIELDS, "rows": df[FIELDS].fillna("").astype(str).to_dict(orient="records")}
