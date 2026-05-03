---
name: gog-sheets-update-pattern
description: Provides guidance on the correct usage of `gog sheets update` for placing data into individual cells in Google Sheets, particularly when dealing with multiple values. Use this skill to prevent misinterpretation of how `gog sheets update` handles multiple arguments, ensuring data is placed in separate columns as intended.
---

# GOG Sheets Update Pattern

This skill clarifies the proper method for using `gog sheets update` to correctly place data into distinct cells across a Google Sheet, avoiding common pitfalls when working with multiple values.

When using `gog sheets update` to place data into separate cells in a Google Sheet, each cell must be specified individually. Providing multiple values to a single `gog sheets update <spreadsheetId> <range>` command (e.g., `Sheet1!A1`) will typically result in all values being concatenated into the first cell of the specified range.

**Correct Way (Update individual cells):**
Each cell needs its own `gog sheets update` command, or a precise range for multiple items if `gog sheets update` supports that form (which for simple individual cell updates, it's safer to do one by one).
```bash
gog sheets update <spreadsheetId> Sheet1!A1 "Value for A1"
gog sheets update <spreadsheetId> Sheet1!B1 "Value for B1"
# ... and so on
```

**Incorrect Way (Causes values to concatenate into the first cell):**
When you specify a single cell range (e.g., `Sheet1!A1`) and provide multiple value arguments, `gog sheets update` will concatenate them into that single specified cell, rather than spreading them across multiple columns.
```bash
# This will put "Value1 Value2 Value3" (as a single string) into cell A1
gog sheets update <spreadsheetId> Sheet1!A1 "Value1" "Value2" "Value3"
```

This note helps prevent future misinterpretations of `gog sheets update`'s multi-value handling.
