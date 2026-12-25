import time
from celery import Celery
from . import config, github
from .db import Comment, Review, Session
from .llm import review_diff

celery = Celery("prmitra", broker=config.REDIS_URL)

@celery.task(bind=True, max_retries=3)
def run_review(self, review_id: int):
    start = time.time()
    with Session() as db:
        rv = db.get(Review, review_id)
        if not rv or rv.status == "done":
            return
        rv.status, rv.error = "running", None
        db.commit()
        try:
            with github.client(rv.installation_id) as gh:
                url = f"/repos/{rv.repo}/pulls/{rv.pr}"
                r = gh.get(url, headers={"Accept": "application/vnd.github.v3.diff"})
                r.raise_for_status()
                found = review_diff(r.text)
                # If newer commits arrived, that commit gets its own review
                head = gh.get(url).raise_for_status().json()["head"]["sha"]
                if head != rv.sha:
                    rv.status = "outdated"
                    db.commit()
                    return
                gh.post(f"{url}/reviews", json={
                    "commit_id": rv.sha, "event": "COMMENT",
                    "body": f"PRMitra found {len(found)} possible issue(s).",
                    "comments": [{"path": f.path, "line": f.line, "side": "RIGHT",
                                  "body": f"**{f.severity}**: {f.body}"} for f in found],
                }).raise_for_status()
            rv.comments = [Comment(**f.model_dump()) for f in found]
            rv.status, rv.seconds = "done", time.time() - start
            db.commit()
        except Exception as e:
            final = isinstance(e, OverflowError) or self.request.retries >= self.max_retries
            rv.status, rv.error = ("failed" if final else "retrying"), str(e)[:500]
            db.commit()
            if not final:
                raise self.retry(exc=e, countdown=30 * 2 ** self.request.retries)
