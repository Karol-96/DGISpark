"""agent_runs audit log helper. Append-only. Never update or delete."""
import hashlib
import json
import time
import uuid
from contextlib import contextmanager
from typing import Optional
from sqlalchemy.orm import Session
from ..models import AgentRun


def _hash_inputs(inputs: dict) -> str:
    return hashlib.sha256(json.dumps(inputs, sort_keys=True, default=str).encode()).hexdigest()


@contextmanager
def agent_run(
    db: Session,
    *,
    agent_name: str,
    organization_id: Optional[uuid.UUID] = None,
    actor: str = "system",
    model: Optional[str] = None,
    inputs: Optional[dict] = None,
):
    """Context manager that wraps an agent invocation, persisting a single AgentRun row.

    Usage:
        with agent_run(db, agent_name="brand_profiler", organization_id=org.id, inputs={...}) as run:
            run.outputs = {...}
    """
    started = time.time()
    run = AgentRun(
        agent_name=agent_name,
        organization_id=organization_id,
        actor=actor,
        model=model,
        inputs=inputs,
        inputs_hash=_hash_inputs(inputs or {}),
        status="running",
    )
    db.add(run)
    db.flush()
    try:
        yield run
        run.status = "ok"
    except Exception as exc:
        run.status = "error"
        run.error = repr(exc)[:2000]
        raise
    finally:
        run.duration_ms = int((time.time() - started) * 1000)
        db.commit()
