from app.email_intake import (
    DocumentCategory,
    EmailAttachment,
    InboundEmail,
    MailProvider,
    classify_email,
)


def message(subject, body="", attachments=()):
    return InboundEmail(
        provider=MailProvider.GMAIL,
        provider_message_id="provider-id-1",
        mailbox="documents@example.org",
        sender="sender@example.org",
        recipients=("documents@example.org",),
        subject=subject,
        received_at="2026-12-23T10:00:00Z",
        plain_text_body=body,
        attachments=attachments,
    )


def test_classifies_clear_collective_agreement_subject():
    result = classify_email(message("Хамтын гэрээний хэрэгжилтийн тухай"))
    assert result.category == DocumentCategory.COLLECTIVE_AGREEMENT
    assert result.suggested_folder == "Хамтын гэрээ"
    assert result.requires_human_review is True


def test_ambiguous_message_goes_to_review():
    result = classify_email(message("Мэдээлэл", "Сайн байна уу"))
    assert result.category == DocumentCategory.NEEDS_REVIEW
    assert result.suggested_folder == "Шалгах шаардлагатай"


def test_sensitive_content_is_never_auto_categorized():
    result = classify_email(message("Хурал", "Эмнэлгийн оношийн мэдээлэл"))
    assert result.category == DocumentCategory.NEEDS_REVIEW
    assert result.requires_human_review is True


def test_conflicting_categories_go_to_review():
    result = classify_email(message("Хамтын гэрээ", "Нэхэмжлэхийн мэдээлэл"))
    assert result.category == DocumentCategory.NEEDS_REVIEW


def test_attachment_filename_can_support_suggestion_but_not_auto_approval():
    result = classify_email(message(
        "Ирсэн файл",
        attachments=(EmailAttachment("att-1", "хурлын тэмдэглэл.pdf", "application/pdf", 1024),),
    ))
    assert result.category == DocumentCategory.MEETING_MINUTES
    assert result.requires_human_review is True
