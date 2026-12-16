# Hand off the repair desk

**Goal** — Starting from a clean database, find the correct completed bike after restarting the app and produce a receipt for just that bike.

## Install and run

Use the [tested build](https://github.com/timothyson39-wq/bench-and-bolt/archive/885696441e902ea8223dd2f8ba45a5c183cffa16.zip) or the accompanying Review 4 ZIP. Extract the archive and open a terminal in the folder containing app.py. Use Python 3.11 or newer with SQLite 3.37 or newer. Installation requires access to the Python package index.

Windows PowerShell

~~~powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app.py
~~~

macOS or Linux

~~~sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
~~~

Open http://127.0.0.1:5182 on the same machine. Use fictional records only. The prototype assumes one trusted staff computer. It has no public accounts. If another copy is using that port, stop that copy first or use the following command with the virtual environment’s Python executable.

~~~sh
.venv/bin/python -m flask --app app run --port 5184
~~~

On Windows substitute .venv\Scripts\python.exe for .venv/bin/python. Open port 5184 instead if selected. Always restart from the same folder. The default store is instance/shop.sqlite. Do not include that file when sharing the project.

## Try a pickup

1. Register two city bikes under the same fictional label, Rider A. Use “Flat tire” for the first and “Wheel noise” for the second. Leave the model and preferred day empty. Write down the two generated tags.
2. Open the first repair and choose **Decline**. Confirm the decision. Its tag should move to History.
3. Find the second tag. Choose **Accept repair** and save an estimate. Change it by one day. Check that the revised date appears under Estimated in Calendar. There should be no preferred-day entry for this bike.
4. Open the second bike again. Enter “Loose fitting” as diagnosis and “Adjusted fitting” as work performed. Leave the fee blank and try to complete. The form should block submission. Enter 0 and complete the repair.
5. Stop the server with Ctrl+C. Repeat the start command. Search History by the second tag, open the result and select **View tag receipt**. Check the tag, city bike, missing-model message, work, Completed status and $0.00. The first tag should be absent. Select **Print receipt** and inspect the preview. Cancel without printing.

## Repeat the technical checks

With the virtual environment’s Python executable, run the following commands from the project folder. The browser check uses installed Chrome, temporary data and an available port 5183. It writes review-4-receipt.png in the current folder.

~~~powershell
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m pip install playwright
.venv\Scripts\python.exe browser_check.py
~~~

The decision test posts completion directly on a pending job, expects HTTP 422 and compares all stored values. The browser check uses three synthetic bikes and restarts the server twice. The two-bike task above is a separate walkthrough for the recipient. Windows and desktop Chrome were exercised. Other operating systems, physical phones, paper output and human usability remain unverified.
