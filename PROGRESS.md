# Progress record

| Date | Stage | What was done | Status |
|---|---|---|---|
| 29 Nov 2026 | Requirements | Adapted the cafeteria requirements sheet into a car dealership requirements sheet (inputs and validation, classes and methods, Gradio buttons, build and test). Reworded it in plainer language. | Done |
| 2 Dec 2026 | Python logic and test log | Wrote `DealershipSale` and `FleetSale` with try/except price validation and the Gradio handlers. Test log covers a normal input, a boundary value (AED 99,999 and AED 100,000), an invalid entry (`ninety`) and the corrected entry (`90000`). 26 of 26 checks passed. | Done |
| 3 Dec 2026 | Saving and loading | Added Save sale and Load saved sale, a JSON data file, a sample data file and a restart demo that runs in two separate Python processes. The saved record was retrieved after the restart. | Done |
| 3 Dec 2026 | Report and repository | Prepared the report and the repository folder (code, run instructions, logs, sample file, this record). | Done |
| 3 Dec 2026 | Gradio screenshot | The Gradio screen was not launched in the build environment (Gradio was not installed there). Run the app, take the screenshot and add it under `screenshots/`. | Done |
| Pending | GitHub and LMS | Create the GitHub repository, push this folder and submit the link on the LMS. | To do |
