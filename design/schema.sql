-- Review 1 design experiment. Run only against a fresh database.
CREATE TABLE inquiry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rider TEXT NOT NULL CHECK (length(trim(rider)) > 0),
    bike_type TEXT NOT NULL CHECK (bike_type IN ('city','road','other')),
    model TEXT,
    problem TEXT NOT NULL CHECK (length(trim(problem)) > 0 AND length(problem) <= 240),
    preferred_day TEXT CHECK (length(preferred_day) <= 40),
    registered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status TEXT NOT NULL DEFAULT 'Pending review'
        CHECK (status IN ('Pending review','Accepted','Declined','Completed')),
    estimate_day TEXT,
    diagnosis TEXT,
    work_done TEXT,
    fee_cents INTEGER CHECK (fee_cents >= 0),
    completed_at TEXT,
    CHECK (status IN ('Accepted','Completed') OR estimate_day IS NULL),
    CHECK (estimate_day IS NULL OR length(trim(estimate_day)) > 0),
    CHECK (CASE WHEN status = 'Completed' THEN
        estimate_day IS NOT NULL AND coalesce(length(trim(diagnosis)),0) > 0
        AND coalesce(length(trim(work_done)),0) > 0 AND fee_cents IS NOT NULL
        AND completed_at IS NOT NULL
    ELSE diagnosis IS NULL AND work_done IS NULL AND fee_cents IS NULL AND completed_at IS NULL END)
) STRICT;

CREATE TRIGGER intake BEFORE INSERT ON inquiry WHEN NEW.status <> 'Pending review'
BEGIN SELECT RAISE(ABORT, 'Start in Pending review'); END;

CREATE TRIGGER decision BEFORE UPDATE ON inquiry WHEN NOT (
    (OLD.status = 'Pending review' AND NEW.status IN ('Accepted','Declined') AND NEW.estimate_day IS NULL)
    OR (OLD.status = 'Accepted' AND NEW.status = 'Accepted' AND NEW.estimate_day IS NOT NULL)
    OR (OLD.status = 'Accepted' AND NEW.status = 'Completed' AND OLD.estimate_day IS NOT NULL
        AND NEW.estimate_day = OLD.estimate_day)
)
BEGIN SELECT RAISE(ABORT, 'Action unavailable for this status'); END;
