from enum import StrEnum


class Plan(StrEnum):
    FREE = "free"
    PRO = "pro"


class Platform(StrEnum):
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    DARAZ = "daraz"
    OTHER = "other"


class Tone(StrEnum):
    FRIENDLY = "friendly"
    FORMAL = "formal"
    APOLOGETIC = "apologetic"


class ReplyLanguage(StrEnum):
    BN = "bn"
    BANGLISH = "banglish"
    EN = "en"


class ReviewLanguage(StrEnum):
    BN = "bn"
    BANGLISH = "banglish"
    EN = "en"
    MIXED = "mixed"


class BatchSource(StrEnum):
    PASTE = "paste"
    CSV = "csv"


class BatchStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


class Sentiment(StrEnum):
    POS = "pos"
    NEU = "neu"
    NEG = "neg"


class ActionStatus(StrEnum):
    TODO = "todo"
    DOING = "doing"
    DONE = "done"


class PaymentMethod(StrEnum):
    BKASH = "bkash"
    NAGAD = "nagad"
    BANK = "bank"


class PaymentStatus(StrEnum):
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"
