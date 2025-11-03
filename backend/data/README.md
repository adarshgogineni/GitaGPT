# Data Directory

This directory contains the source data for the Bhagavad Gita chatbot.

## Required File

You need to place the Bhagavad Gita PDF in this directory before running the application for the first time.

### File Required:
- **bhagavad_gita.pdf** - The Bhagavad Gita text in PDF format

### Where to Get It:

You can download a Bhagavad Gita PDF from several public sources:

1. **Sacred Texts Archive**: https://www.sacred-texts.com/hin/gita/
2. **Project Gutenberg**: Search for "Bhagavad Gita" (various translations available)
3. **Internet Archive**: https://archive.org/ (search "Bhagavad Gita PDF")
4. **Public Domain Translations**: Many translations are in the public domain

### File Placement:

Once downloaded, place the PDF file in this directory:
```
backend/data/bhagavad_gita.pdf
```

### Note:

- The PDF is not included in the Git repository due to file size constraints
- The application will automatically extract and index the text on first run
- The indexed data will be stored in `backend/chroma_db/` for fast retrieval
- You only need the PDF for the initial setup; after indexing, you can remove it if desired

### Alternative:

If you already have a ChromaDB index built (in `backend/chroma_db/`), you don't need the PDF file. The index contains all the necessary embeddings.
