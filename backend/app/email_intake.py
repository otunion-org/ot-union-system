"""Provider-neutral email intake and conservative document classification.

This module classifies metadata only. It does not fetch mail, persist attachments,
or grant document access; provider adapters and secure storage are separate gates.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol


class MailProvider(StrEnum):
    GMAIL = "gmail"
    MICROSOFT = "microsoft"
    IMAP = "imap"


class DocumentCategory(StrEnum):
    OFFICIAL_CORRESPONDENCE = "official_correspondence"
    COLLECTIVE_AGREEMENT = "collective_agreement"
    MEETING_MINUTES = "meeting_minutes"
    RESOLUTION = "resolution"
    LEGAL = "legal"
    HSE = "hse"
    FINANCE = "finance"
    EVIDENCE = "evidence"
    GENERAL = "general"
    NEEDS_REVIEW = "needs_review"


@dataclass(frozen=True)
class EmailAttachment:
    provider_attachment_id: str
    filename: str
    content_type: str | None = None
    byte_size: int | None = None


@dataclass(frozen=True)
class InboundEmail:
    provider: MailProvider
    provider_message_id: str
    mailbox: str
    sender: str
    recipients: tuple[str, ...]
    subject: str
    received_at: str
    plain_text_body: str = ""
    attachments: tuple[EmailAttachment, ...] = ()


@dataclass(frozen=True)
class Classification:
    category: DocumentCategory
    confidence: float
    reasons: tuple[str, ...]
    suggested_folder: str
    requires_human_review: bool = True


class EmailProviderAdapter(Protocol):
    """Provider adapters must use delegated OAuth or a protected service identity."""

    def iter_new_messages(self, cursor: str | None) -> tuple[list[InboundEmail], str | None]:
        ...


_RULES: tuple[tuple[DocumentCategory, tuple[str, ...], str], ...] = (
    (DocumentCategory.COLLECTIVE_AGREEMENT, ("хамтын гэрээ", "collective agreement"), "Хамтын гэрээ"),
    (DocumentCategory.MEETING_MINUTES, ("хурлын тэмдэглэл", "хурлын протокол", "minutes of meeting"), "Хурал, тэмдэглэл"),
    (DocumentCategory.RESOLUTION, ("тогтоол", "шийдвэр", "resolution"), "Шийдвэр, тогтоол"),
    (DocumentCategory.LEGAL, ("нэхэмжлэл", "шүүх", "хууль", "өмгөөлөгч", "legal notice"), "Хууль, эрх зүй"),
    (DocumentCategory.HSE, ("хабэа", "аюулгүй ажиллагаа", "осол", "incident", "safety"), "ХАБЭА"),
    (DocumentCategory.FINANCE, ("нэхэмжлэх", "төлбөр", "санхүү", "invoice", "payment"), "Санхүү"),
    (DocumentCategory.EVIDENCE, ("нотлох баримт", "гэрч", "evidence", "баримт хавсаргав"), "Нотлох баримт"),
    (DocumentCategory.OFFICIAL_CORRESPONDENCE, ("албан бичиг", "албан хүсэлт", "мэдэгдэл", "official letter"), "Албан харилцаа"),
)

_SENSITIVE_TERMS = ("эмнэлэг", "онош", "өвчний түүх", "цалин", "хувийн мэдээлэл", "medical", "payroll")


def classify_email(message: InboundEmail) -> Classification:
    """Suggest a filing category; ambiguous or sensitive mail stays in review."""
    subject = re.sub(r"\\s+", " ", message.subject).strip().casefold()
    body = re.sub(r"\\s+", " ", message.plain_text_body[:12000]).casefold()
    filename_text = " ".join(a.filename for a in message.attachments).casefold()
    haystack = f"{subject} {body} {filename_text}"
    matches: list[tuple[DocumentCategory, str]] = []
    for category, terms, folder in _RULES:
        for term in terms:
            if term in haystack:
                matches.append((category, term))
                break

    sensitive = any(term in haystack for term in _SENSITIVE_TERMS)
    if sensitive or len(matches) != 1:
        reasons = tuple(
            (["Sensitive content indicator detected"] if sensitive else [])
            + ([f"Matched: {term}" for _, term in matches])
            + (["No unique category match"] if len(matches) != 1 else [])
        )
        return Classification(
            category=DocumentCategory.NEEDS_REVIEW,
            confidence=0.0 if not matches else 0.35,
            reasons=reasons,
            suggested_folder="Шалгах шаардлагатай",
            requires_human_review=True,
        )

    category, term = matches[0]
    folder = next(folder for rule_category, _, folder in _RULES if rule_category == category)
    return Classification(
        category=category,
        confidence=0.75,
        reasons=(f"Matched: {term}",),
        suggested_folder=folder,
        requires_human_review=True,
    )
