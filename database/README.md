# Database Setup Guide

This guide explains how to install dependencies, configure environment variables, run PostgreSQL with pgvector in Docker, and initialize the database tables.

---

## Prerequisites

- Python 3.11
- Docker and Docker Compose
- Virtual environment (recommended)

---

## Installation

### 1. Start PostgreSQL with pgvector

Navigate to the directory containing `docker-compose.yml` and start the container:

```bash
docker compose up -d
```

This launches a PostgreSQL instance with the `pgvector` extension enabled.

Verify the container is running:

```bash
docker ps
```

You should see a container named `hr_bot`.

### 2. Initialize Database Tables

Run the initialization script to create all SQLAlchemy models and enable `pgvector`:

```bash
python main.py
```

---

## Working with the Database

### Connect to PostgreSQL

Access the PostgreSQL shell inside the Docker container:

```bash
docker exec -it postgres_vector psql -U postgres -d postgres
```

For a different database:

```bash
docker exec -it postgres_vector psql -U postgres -d mydb
```

### Useful Commands (Inside Container)

Once connected to the PostgreSQL shell, use these commands:

`\dt` - List all tables

`\d+ [table_name]` - Show table structure

`\l` - List all databases

`\c [database_name]` - Connect to a different database

`\q` - Exit PostgreSQL shell

`SELECT * FROM pg_extension;` - List installed extensions (verify pgvector)

`SELECT * FROM documents;` - Query documents table

`SELECT * FROM chunks LIMIT 10;` - Query chunks table with limit

---

## Container Management

**Stop the database container:**

```bash
docker stop postgres_vector
```

**Remove the container:**

```bash
docker rm postgres_vector
```

**Note:** Data persists in Docker volumes.

**Stop and remove everything (container + volume):**

⚠️ This will delete all data:

```bash
docker compose down -v
```

This removes both the container and the `pgdata` volume.

---

## Reference Files

Two SQL files are included for documentation purposes:

- `schema.sql` - Complete schema definition for `documents`, `chunks`, and vector columns
- `init.sql` - Example SQL for manual table initialization

These files are not used automatically but serve as references for debugging or migration tasks.

---

## Working with the Database

### Connect to PostgreSQL

Access the PostgreSQL shell inside the Docker container:

```bash
docker exec -it postgres_vector psql -U postgres -d postgres
```

For a different database:

```bash
docker exec -it postgres_vector psql -U postgres -d mydb
```

### Useful Commands (Inside Container)

Once connected to the PostgreSQL shell, use these commands:

`\dt` - List all tables

`\d+ [table_name]` - Show table structure

`\l` - List all databases

`\c [database_name]` - Connect to a different database

`\q` - Exit PostgreSQL shell

`SELECT * FROM pg_extension;` - List installed extensions (verify pgvector)

`SELECT * FROM documents;` - Query documents table

`SELECT * FROM chunks LIMIT 10;` - Query chunks table with limit

---

## Container Management

**Stop the database container:**

```bash
docker stop postgres_vector
```

**Remove the container:**

```bash
docker rm postgres_vector
```

**Note:** Data persists in Docker volumes.

**Stop and remove everything (container + volume):**

⚠️ This will delete all data:

```bash
docker compose down -v
```

This removes both the container and the `pgdata` volume.

