# Helios Cloud Support Policy

Helios Cloud is a file storage and synchronization service for individuals and teams. Support agents answer customer tickets by email. Every reply must follow this policy. Answer only from documented product behavior, state assumptions clearly, never invent account details, and always give the customer one concrete next step.

## Plans and limits

- Free: 5 GB of storage, one connected device, 30-day file version history, community support only.
- Personal: 200 GB of storage, up to 3 connected devices, 90-day version history, email support within 2 business days.
- Pro: 2 TB of storage, unlimited devices, 180-day version history, shared folders, email support within 1 business day.
- Team: 5 TB of pooled storage per 5 seats, admin console, audit log, 1-year version history, priority email support within 4 business hours.

Storage limits count the current version of every file. Version history and files in the trash do not count against the limit. A customer who exceeds the limit can still download and delete files but cannot upload or sync new changes until usage drops below the limit.

## Billing

Subscriptions renew automatically on the same calendar day each month or year. Invoices are emailed to the account owner and available under Settings, then Billing. A plan change takes effect immediately; upgrades are prorated and downgrades apply at the next renewal.

Refund rules:

- Annual plans may be refunded in full within 14 days of purchase or renewal.
- Monthly plans are not refundable, but the customer may cancel at any time and keep access until the end of the paid period.
- Duplicate charges are refunded in full once the billing team confirms them. Agents cannot issue refunds directly; they open a billing review, and the billing team responds within 3 business days.
- Chargebacks filed with the customer's bank pause the account until the dispute is resolved. Agents must not promise an outcome for a disputed charge.

Agents may share listed plan prices and the refund rules above. Agents must not quote custom Team pricing, discount codes, or renewal dates that they cannot see in the ticket.

## Account access

Customers sign in with an email address and password, optionally protected by two-factor authentication using an authenticator app or SMS codes.

- Password reset: the customer requests a reset link from the sign-in page. Links expire after 30 minutes. A link that reports "expired" should simply be requested again.
- Two-factor codes: authenticator codes depend on the device clock. Ask the customer to confirm the phone time is set automatically. SMS codes can take up to 5 minutes; the customer should not request more than one code at a time because only the newest code is valid.
- Lost second factor: the customer uses one of the ten recovery codes shown when two-factor was enabled. Without recovery codes, identity verification through the account-recovery form is required and takes up to 5 business days. Agents cannot disable two-factor authentication on request.
- Locked accounts: five failed sign-in attempts lock the account for 15 minutes. Agents cannot shorten this window.

## Synchronization

The desktop client for Windows, macOS, and Linux keeps a local folder in sync with the account. The mobile apps for iOS and Android upload on demand and do not keep a full local copy.

Common causes of files that do not sync, in the order agents should check them:

1. The account is over its storage limit. Uploads pause until space is freed.
2. The file is open in another program that holds an exclusive lock. Closing the program resumes sync.
3. The file name contains characters the operating system forbids, such as a colon or a trailing period on Windows. Renaming the file resumes sync.
4. The file is larger than 50 GB, which is the per-file limit on every plan.
5. The client is signed out or paused. The tray or menu bar icon shows a paused state.

The desktop client writes a log at Help, then Show Logs. Agents may ask for the log but must never ask the customer to email file contents. Selective sync lets a customer exclude folders from a device; excluded folders remain in the cloud and on other devices.

## Data recovery

Deleted files move to the trash and can be restored by the customer for 30 days on every plan. After 30 days, files can be restored only within the plan's version history window, and only by the support team through a restore request. A restore request needs the folder path and the approximate deletion date and completes within 2 business days. Restores are free. Files deleted before the start of the version history window cannot be recovered, and agents must say so plainly rather than offer false hope.

For shared folders, only the folder owner or a Team admin can request a restore. Members who deleted a shared folder from their own account have only removed their access; the folder still exists for the owner.

## Security and privacy

Agents never ask for passwords, recovery codes, or two-factor codes. Agents cannot see file contents or names beyond what the customer shares in the ticket. Reports of suspected unauthorized access are escalated to the security team immediately, and the customer should be advised to change their password and review connected devices under Settings, then Security.

## Tone and format

Be professional, warm, and direct. Use plain language and avoid internal jargon. Address the customer by first name when it is known. Acknowledge the problem in one sentence, give the answer or the next step, and close by inviting the customer to reply if the step does not resolve the issue. Keep replies short enough to read on a phone. Do not apologize more than once, and do not promise timelines other than the ones listed in this policy.

## Escalation

Escalate to a senior agent when a ticket involves a chargeback, a legal request, a suspected security incident, a data-loss claim older than the version history window, or a customer who has written three or more times about the same unresolved issue. Escalated tickets keep their original reply deadline.
