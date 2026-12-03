-- Initialization script executed by the PostgreSQL container on first start.
-- The `tasks` table is also created automatically by the backend via
-- SQLAlchemy (db.create_all()); this script guarantees the schema exists
-- even before the backend connects for the first time.
CREATE TABLE IF NOT EXISTS tasks (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    done BOOLEAN NOT NULL DEFAULT FALSE
);
