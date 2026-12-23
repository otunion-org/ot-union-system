# Email-linked document intake and filing foundation

**Status:** classification foundation only; no mailbox connection or attachment ingestion is enabled.

## Intended workflow

1. Connect a dedicated organizational mailbox through delegated OAuth (Gmail API for the existing Google mailbox, or Microsoft Graph if the organization uses Microsoft 365). Do not use a personal password, basic authentication, or a committed app secret.
2. Fetch message metadata and attachment streams using a provider adapter. Keep provider message IDs and a mailbox cursor for idempotent synchronization.
3. Stage attachments in private quarantine storage, enforce size limits, verify file signatures and MIME type, and scan with the configured ClamAV service.
4. Extract safe text from supported formats only after scanning. Preserve the original message and attachment bytes as immutable evidence; do not silently rewrite originals.
5. Suggest a document category and folder from sender, subject, body text, and attachment names. Ambiguous, conflicting, personal, medical, payroll, or otherwise sensitive content goes to a restricted review queue.
6. An authorized records officer confirms document type, classification, organization, date, owner, retention schedule, and whether it is an official incoming document.
7. On approval, create a document register entry and immutable version, link the source email, and audit the action. Never grant access based only on who received the email.
8. Archive only after approval. Archive means label/move in the connected mailbox according to an approved policy; it does not mean deleting the source email. Keep a retention and legal-hold policy.

## Filing taxonomy (initial proposal)

- Ирсэн албан бичиг / Албан харилцаа
- Хамтын гэрээ
- Хурал, тэмдэглэл
- Шийдвэр, тогтоол
- Хууль, эрх зүй
- ХАБЭА
- Санхүү
- Нотлох баримт
- Ерөнхий
- Шалгах шаардлагатай

Classification is a suggestion, not an official legal determination. Every imported message and document requires human confirmation before it enters the official register. AI may later assist with summaries and metadata extraction, but must not make final classification, retention, access, or deletion decisions.

## Security and governance gates

- Use a dedicated mailbox (for example, a records mailbox) and least-privilege OAuth scopes.
- Store OAuth refresh tokens only in a secret manager; encrypt at rest and support revocation.
- Tenant isolation, per-folder and per-document ACLs, audit logs, and mailbox connection ownership are mandatory.
- Do not automatically forward or expose confidential union correspondence to an AI provider.
- Do not auto-delete mail, overwrite attachments, or archive before the records officer approves.
- Define retention periods, legal hold, duplicate handling, source-email traceability, and export before production.
- Configure provider-specific Gmail or Microsoft OAuth only after the organization confirms which mailbox should be connected and who is authorized to approve access.

## Current implementation

`backend/app/email_intake.py` defines provider-neutral message/attachment records and a conservative deterministic classifier. It only returns filing suggestions and always requires human review. Tests cover ambiguous, conflicting, and sensitive content. No credentials, network access, database writes, or mailbox mutations are included.
