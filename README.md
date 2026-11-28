# File Integrity Checker

Compare files using SHA-256. Run the Python command-line checker against a saved baseline, or use the browser edition to compare two file selections. Both report added, modified and deleted filenames.

## Browser demo

Serve the website locally with `python -m http.server 8000 --directory docs`, open http://localhost:8000 and select **Try sample files**. For your own comparison, choose all relevant files in each set. Omitting a file from the second set counts as a deletion. Processing happens in the browser. The browser edition holds one complete file in memory during hashing and is intended for small files.

## Python CLI

With Python 3.8 or newer, run:

```sh
python demo.py
python checker.py save sample baseline.json
python checker.py check sample baseline.json --json
```

For the last two commands, first create a folder named sample and add a text file. Edit the file between saving and checking. The CLI scans regular files directly inside the chosen folder. Keep the baseline outside the folder in a trusted location. A digest comparison shows what changed between scans and cannot identify who made a change.

## Evaluation

Run `python evaluate.py` for the nine comparison scenarios and `python -m unittest -v` for the six CLI tests. Recorded results are in evaluation.csv.

## GitHub Pages

In repository Settings → Pages, select Deploy from a branch, main, /docs, then Save. GitHub displays the public URL once deployment finishes.
