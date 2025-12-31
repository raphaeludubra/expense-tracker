PRAGMA foreign_keys = ON;

-- Lookup tables
CREATE TABLE IF NOT EXISTS accounts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  type TEXT CHECK (type IN ('cash','checking','savings','credit','other')) NOT NULL,
  currency TEXT NOT NULL DEFAULT 'CAD'
);

CREATE TABLE IF NOT EXISTS categories (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE,
  parent_id INTEGER REFERENCES categories(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS merchants (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE
);

-- Core fact table
CREATE TABLE IF NOT EXISTS transactions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
  merchant_id INTEGER REFERENCES merchants(id) ON DELETE SET NULL,
  category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
  amount NUMERIC NOT NULL,               -- negative for expenses, positive for income
  currency TEXT NOT NULL DEFAULT 'CAD',
  txn_date TEXT NOT NULL,                -- ISO YYYY-MM-DD
  description TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Many-to-many tagging
CREATE TABLE IF NOT EXISTS transaction_tags (
  transaction_id INTEGER REFERENCES transactions(id) ON DELETE CASCADE,
  tag_id INTEGER REFERENCES tags(id) ON DELETE CASCADE,
  PRIMARY KEY (transaction_id, tag_id)
);

-- Optional: budgets per category per period
CREATE TABLE IF NOT EXISTS budgets (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
  period_start TEXT NOT NULL,
  period_end TEXT NOT NULL,
  amount NUMERIC NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_txn_date ON transactions(txn_date);
CREATE INDEX IF NOT EXISTS idx_txn_category ON transactions(category_id);
CREATE INDEX IF NOT EXISTS idx_txn_merchant ON transactions(merchant_id);

CREATE UNIQUE INDEX IF NOT EXISTS u_accounts_name_type
ON accounts(name, type);

