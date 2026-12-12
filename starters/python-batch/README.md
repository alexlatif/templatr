# Batch job

Run `python3 job.py < examples/input.jsonl` to transform JSON Lines. Run `python3 -m unittest discover -s tests` to check the contract.

The job owns one bounded input-to-output transformation. A scheduler owns storage, retries, completion receipts and publishing output after a successful exit.
