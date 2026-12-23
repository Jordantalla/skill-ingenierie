-- Les clés étrangères composées (association_id, …) font refuser par la base
-- elle-même tout prêt qui mélangerait deux associations.

CREATE TABLE associations (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    created_at TEXT NOT NULL
) STRICT;

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    association_id INTEGER NOT NULL REFERENCES associations (id),
    -- Unique pour tout le service : la connexion ne demande que l'email.
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('member', 'admin')),
    created_at TEXT NOT NULL,
    UNIQUE (association_id, id)
) STRICT;

CREATE TABLE sessions (
    token_hash TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    expires_at TEXT NOT NULL
) STRICT;
CREATE INDEX sessions_user ON sessions (user_id);
CREATE INDEX sessions_expiry ON sessions (expires_at);

CREATE TABLE items (
    id INTEGER PRIMARY KEY,
    association_id INTEGER NOT NULL REFERENCES associations (id),
    name TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity >= 1),
    created_at TEXT NOT NULL,
    UNIQUE (association_id, id)
) STRICT;

CREATE TABLE loans (
    id INTEGER PRIMARY KEY,
    association_id INTEGER NOT NULL,
    item_id INTEGER NOT NULL,
    requester_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity >= 1),
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
    created_at TEXT NOT NULL,
    -- Dernier changement de statut : qui et quand.
    decided_by INTEGER,
    decided_at TEXT,
    CHECK (start_date <= end_date),
    CHECK (status <> 'approved' OR decided_by <> requester_id),
    CHECK ((status = 'pending') = (decided_by IS NULL)),
    CHECK ((decided_by IS NULL) = (decided_at IS NULL)),
    FOREIGN KEY (association_id, item_id) REFERENCES items (association_id, id),
    FOREIGN KEY (association_id, requester_id) REFERENCES users (association_id, id),
    FOREIGN KEY (association_id, decided_by) REFERENCES users (association_id, id)
) STRICT;
CREATE INDEX loans_association ON loans (association_id, id);
CREATE INDEX loans_requester ON loans (requester_id, id);
CREATE INDEX loans_approved ON loans (item_id, end_date) WHERE status = 'approved';
