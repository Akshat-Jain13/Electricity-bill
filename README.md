# Electricity Bill

A command-line customer and bill manager backed by MySQL.

## Requirements

- Python 3.9+
- MySQL server
- pip

## Setup

1. Create a database and table using `schema.sql`.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and set your MySQL connection values.
5. Run `python code.py`.

The program supports adding, updating, deleting, and listing customer records, and looking up a bill by IVRS number. Do not commit your local `.env` file or database credentials.
