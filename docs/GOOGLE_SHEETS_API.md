# Google Sheets API Reference (as used in this project)

This project wraps the Google Sheets API v4 through
`app/services/google_sheets_service.py`. This document explains the
underlying concepts so you understand what's happening under the hood.

## Key Concepts

| Term | Meaning |
|------|---------|
| **Spreadsheet ID** | The long ID in a Sheets URL, e.g. `https://docs.google.com/spreadsheets/d/`**`1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms`**`/edit` |
| **Sheet name / tab** | The name of an individual tab within a spreadsheet, e.g. `Sheet1`, `Q3 Sales` |
| **A1 notation** | A way to reference cells, e.g. `A1`, `A1:D10`, `Sheet1!A1:D10` |
| **Range** | A rectangular selection of cells, described using A1 notation |

## Finding Your Spreadsheet ID

Given the URL:

```
https://docs.google.com/spreadsheets/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit#gid=0
```

The spreadsheet ID is:

```
1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms
```

## Endpoints Provided by This Project

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/sheets/read` | POST | Read a range of cells into JSON |
| `/sheets/write` | POST | Write a 2D array of values into a range |
| `/sheets/update-rows` | POST | Update one or more specific rows by row number |
| `/ai/analyze` | POST | Ask the AI a free-form question about the data |
| `/ai/summarize` | POST | Get a short AI-generated summary of the data |
| `/reports/generate` | POST | Generate and persist a full AI report |
| `/reports/chart` | POST | Generate an SVG chart from two columns |
| `/reports/history` | GET | List previously generated reports |

## Example: Reading Data

```bash
curl -X POST http://localhost:8000/sheets/read \
  -H "Content-Type: application/json" \
  -d '{
        "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
        "sheet_name": "Sheet1",
        "cell_range": "A1:D20",
        "has_header": true
      }'
```

**Expected response:**

```json
{
  "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
  "sheet_name": "Sheet1",
  "headers": ["Date", "Product", "Region", "Revenue"],
  "rows": [["2026-01-01", "Widget", "West", "1200"]],
  "row_count": 1,
  "column_count": 4
}
```

## Example: Writing Data

```bash
curl -X POST http://localhost:8000/sheets/write \
  -H "Content-Type: application/json" \
  -d '{
        "spreadsheet_id": "1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms",
        "sheet_name": "Sheet1",
        "cell_range": "F1",
        "values": [["Total"], ["1200"]]
      }'
```

## Rate Limits

The Google Sheets API free tier allows:

- 300 read requests per minute per project
- 300 write requests per minute per project
- 60 requests per minute per user per project

For high-volume automation, add delays between batch calls or use the
`update-rows` batch endpoint instead of many single-cell writes.

## Further Reading

- [Google Sheets API official reference](https://developers.google.com/sheets/api/reference/rest)
- [A1 notation guide](https://developers.google.com/sheets/api/guides/concepts#cell)
