# Wiremit Transfers Practical

I started with the database and the fee calculation, then built the API one endpoint at a time. I couldn’t install a web framework while working offline, so I used Python’s built-in HTTP server and SQLite. That let me keep going and test everything on my laptop without installing extra Python packages.

I stored money in whole cents. For example, a $50 transfer is stored as 5000 cents, its $2 fee as 200 cents, and the database adds them to get 5200 cents. I also checked that a transfer could be cancelled once, and that a second attempt returned a 409 without changing anything.

## Run it locally

Use Python 3.12. From a fresh copy of the project, run:

```sh
python init_db.py
python offline_api.py
```

Open http://127.0.0.1:8000/health. You should see `{"status":"ok"}`. You can also open http://127.0.0.1:8000/customers/1/transfers to see the sample transfers.

The setup script creates `wiremit.db` from `schema.sql` and `seed.sql`. All the sample data is fictional. It won’t overwrite an existing database. S

## Tests and reports

With the server still running, open a second terminal and run:

```sh
python -m unittest -v test_fees.py test_api.py
```

All six tests passed locally. The API tests check that the service can read the database and that it rejects a transfer below $10. The three SQL reports are in `queries.sql`. I ran them against a fresh set of sample records.

## Docker

Had a hard time with this, had never used it before