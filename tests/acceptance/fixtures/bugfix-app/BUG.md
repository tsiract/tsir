# Bug report

The booking confirmation form accepts email addresses that are not valid, for example `ana.example.test` (no `@` symbol).

When an invalid email reaches the API, the server returns HTTP 500 instead of HTTP 400.

Expected:

- The form and API reject invalid emails.
- The API returns HTTP 400 with a clear error message.
- Valid emails still work.
