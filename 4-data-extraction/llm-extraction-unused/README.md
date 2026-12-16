# LLM-assisted extraction (exploratory, not used)

These scripts and outputs are an early, exploratory attempt to extract data from the primary studies with an LLM (OpenAI API): `driver.py` runs the extraction with the prompts in `prompt.md` / `prompts.txt` and the output schema in `schema.json`; `extracted_data.csv` and `1_extracted_data.csv` are its outputs.

The attempt was abandoned. **None of these outputs were used for any result reported in the paper.** All reported data come from manual coding of the full texts in ATLAS.ti by the first author (see `5-data-analysis/`). The files are kept for transparency only.

To run `driver.py`, an `OPENAI_API_KEY` must be set in a local `.env` file (not included).
