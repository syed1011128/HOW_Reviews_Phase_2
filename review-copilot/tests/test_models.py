import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import (
    ActionItem,
    Batch,
    Cluster,
    Payment,
    ReplyDraft,
    Review,
    UsageCounter,
    User,
    Workspace,
)


def make_user(db, email="seller@example.com") -> User:
    user = User(email=email, password_hash="x", name="Seller")
    db.add(user)
    db.commit()
    return user


def test_full_chain_and_defaults(db):
    user = make_user(db)
    assert user.plan == "free"

    ws = Workspace(user_id=user.id, shop_name="Dhaka Fashion")
    db.add(ws)
    db.commit()
    assert ws.platform == "facebook" and ws.default_reply_tone == "friendly"

    batch = Batch(workspace_id=ws.id)
    db.add(batch)
    db.commit()
    assert batch.status == "pending" and batch.source == "paste"

    cluster = Cluster(batch_id=batch.id, label="delivery", review_count=1, severity=4)
    db.add(cluster)
    db.commit()

    review = Review(batch_id=batch.id, raw_text="delivery khub late chilo", cluster_id=cluster.id)
    db.add(review)
    db.commit()

    db.add(ActionItem(batch_id=batch.id, cluster_id=cluster.id, title="Delivery fast koro", priority=1))
    db.add(ReplyDraft(review_id=review.id, text="Sorry apu, ami dekhchi"))
    db.commit()

    assert db.scalar(select(ActionItem)).status == "todo"
    assert db.scalar(select(ReplyDraft)).tone == "friendly"


def test_user_email_unique(db):
    make_user(db)
    db.add(User(email="seller@example.com", password_hash="y"))
    with pytest.raises(IntegrityError):
        db.commit()


def test_payment_txn_id_unique(db):
    user = make_user(db)
    db.add(Payment(user_id=user.id, txn_id="TX123", amount=39))
    db.commit()
    db.add(Payment(user_id=user.id, txn_id="TX123", amount=39))
    with pytest.raises(IntegrityError):
        db.commit()


def test_usage_counter_unique_per_period(db):
    user = make_user(db)
    db.add(UsageCounter(user_id=user.id, period="2026-12"))
    db.commit()
    db.add(UsageCounter(user_id=user.id, period="2026-12"))
    with pytest.raises(IntegrityError):
        db.commit()


def test_deleting_user_cascades_down_the_chain(db):
    user = make_user(db)
    ws = Workspace(user_id=user.id, shop_name="Shop")
    db.add(ws)
    db.commit()
    batch = Batch(workspace_id=ws.id)
    db.add(batch)
    db.commit()
    db.add(Review(batch_id=batch.id, raw_text="ok"))
    db.commit()

    db.delete(user)
    db.commit()

    assert db.scalar(select(Workspace)) is None
    assert db.scalar(select(Batch)) is None
    assert db.scalar(select(Review)) is None


def test_foreign_keys_enforced(db):
    db.add(Workspace(user_id=9999, shop_name="Ghost"))
    with pytest.raises(IntegrityError):
        db.commit()
