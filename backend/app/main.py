import hashlib, hmac, json
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from sqlalchemy import func, select
from . import config
from .db import Base, Review, Session, engine
from .worker import run_review

@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    yield

app = FastAPI(title="PRMitra", lifespan=lifespan)

def valid_signature(body: bytes, signature: str, secret: str) -> bool:
    expected = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return bool(secret) and hmac.compare_digest(expected.encode(), signature.encode())

def admin(x_admin_token: str = Header("")):
    if not config.ADMIN_TOKEN or not hmac.compare_digest(
            x_admin_token.encode(), config.ADMIN_TOKEN.encode()):
        raise HTTPException(401)

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/webhooks/github")
async def webhook(request: Request, x_hub_signature_256: str = Header(""),
                  x_github_event: str = Header("")):
    body = await request.body()
    if not valid_signature(body, x_hub_signature_256, config.WEBHOOK_SECRET):
        raise HTTPException(401, "bad signature")
    data = json.loads(body)
    if x_github_event != "pull_request" or data["action"] not in ("opened", "synchronize", "reopened"):
        return {"status": "ignored"}
    key = dict(repo=data["repository"]["full_name"], pr=data["number"],
               sha=data["pull_request"]["head"]["sha"])
    with Session() as db:
        rv = db.scalar(select(Review).filter_by(**key))
        if rv and rv.status != "failed":
            return {"status": "duplicate"}
        since = datetime.now(timezone.utc) - timedelta(days=1)
        used = db.scalar(select(func.count(Review.id)).where(
            Review.repo == key["repo"], Review.created > since))
        if not rv and used >= config.DAILY_LIMIT:
            return {"status": "daily limit reached"}
        rv = rv or Review(**key, installation_id=data["installation"]["id"])
        rv.status = "queued"
        db.add(rv)
        db.commit()  # the unique constraint blocks concurrent duplicates
        try:
            run_review.delay(rv.id)
        except Exception:
            rv.status = "failed"
            db.commit()
            raise HTTPException(503, "queue unavailable")
    return {"status": "queued"}

def as_dict(row):
    return {c.name: getattr(row, c.name) for c in row.__table__.columns}

@app.get("/reviews", dependencies=[Depends(admin)])
def reviews():
    with Session() as db:
        return [as_dict(r) for r in db.scalars(select(Review).order_by(Review.id.desc()).limit(50))]

@app.get("/reviews/{review_id}", dependencies=[Depends(admin)])
def review(review_id: int):
    with Session() as db:
        r = db.get(Review, review_id)
        if not r:
            raise HTTPException(404)
        return as_dict(r) | {"comments": [as_dict(c) for c in r.comments]}
