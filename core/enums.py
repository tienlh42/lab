from django.db import models


class TransportType(models.TextChoices):
    TRAIN = "train", "Train"
    FLIGHT = "flight", "Flight"


class TripStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    OPEN = "open", "Open for sale"
    CLOSED = "closed", "Closed"
    CANCELLED = "cancelled", "Cancelled"
    DEPARTED = "departed", "Departed"
    COMPLETED = "completed", "Completed"


class SeatClass(models.TextChoices):
    ECONOMY = "economy", "Economy"
    BUSINESS = "business", "Business"
    FIRST = "first", "First"
    SOFT_SLEEPER = "soft_sleeper", "Soft Sleeper"
    HARD_SLEEPER = "hard_sleeper", "Hard Sleeper"
    SEAT = "seat", "Seat"


class InventoryStatus(models.TextChoices):
    AVAILABLE = "available", "Available"
    HELD = "held", "Held"
    BOOKED = "booked", "Booked"
    BLOCKED = "blocked", "Blocked"


class HoldStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    CONSUMED = "consumed", "Consumed"
    EXPIRED = "expired", "Expired"
    CANCELLED = "cancelled", "Cancelled"


class BookingStatus(models.TextChoices):
    CREATED = "created", "Created"
    HOLDING = "holding", "Holding"
    PENDING_PAYMENT = "pending_payment", "Pending Payment"
    CONFIRMED = "confirmed", "Confirmed"
    TICKETING = "ticketing", "Ticketing"
    TICKETED = "ticketed", "Ticketed"
    PAYMENT_FAILED = "payment_failed", "Payment Failed"
    EXPIRED = "expired", "Expired"
    CANCELLED = "cancelled", "Cancelled"
    FAILED = "failed", "Failed"


class PaymentStatus(models.TextChoices):
    INITIATED = "initiated", "Initiated"
    PENDING = "pending", "Pending"
    SUCCEEDED = "succeeded", "Succeeded"
    FAILED = "failed", "Failed"
    CANCELLED = "cancelled", "Cancelled"
    REFUNDED = "refunded", "Refunded"


class TicketStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    ISSUED = "issued", "Issued"
    ISSUE_FAILED = "issue_failed", "Issue Failed"
    CANCELLED = "cancelled", "Cancelled"


class PassengerType(models.TextChoices):
    ADULT = "adult", "Adult"
    CHILD = "child", "Child"
    INFANT = "infant", "Infant"


class PaymentMethod(models.TextChoices):
    CARD = "card", "Card"
    E_WALLET = "ewallet", "E-Wallet"
    BANK_TRANSFER = "bank_transfer", "Bank Transfer"
    QR = "qr", "QR Payment"


class EventStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    PROCESSING = "processing", "Processing"
    PROCESSED = "processed", "Processed"
    FAILED = "failed", "Failed"
