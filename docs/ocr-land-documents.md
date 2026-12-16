# OCR for Vietnamese Land Documents at Scale

Land registration work means thousands of scanned parcel forms (phiếu kê
thửa) whose fields must become structured data: owner, parcel number, area,
land type, origin. I built the pipeline that does this for commune-level
land campaigns in Vietnam.

## Pipeline

1. **Ingest:** scanned PDFs/images land in a file store with checksums;
   every file is accounted for (a reconciliation pass once recovered
   410/410 checksum-matched files after a storage incident).
2. **OCR:** RapidOCR (ONNX Runtime) for printed text; PaddleOCR-VL was
   evaluated head-to-head and rejected for this workload — slower and less
   accurate on these forms — a reminder to benchmark on your own documents.
3. **Structuring:** field extraction with validation rules (parcel ids,
   areas, land-type codes), human review queues for low-confidence pages.
4. **Output:** parcel spreadsheets synced both ways with the database
   (database wins on conflict), print-ready registration forms (Mẫu 15a)
   generated as merged PDFs, and a parcel map with form-status marking.

## Numbers

- 15,000+ parcels across multiple communes in the system.
- Form batches generated and printed daily during campaigns, with print
  status tracked per parcel to avoid duplicates.
