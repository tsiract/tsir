#!/bin/sh
# Synthetic fake agent for unit tests only. It does not call any model and ignores
# the prompt content. It replays scripted EV-01 responses by EVAL_TURN.
set -eu
# Read stdin so the calling pipe closes cleanly.
cat >/dev/null
case "${EVAL_TURN:-0}" in
  0)
    cat <<'EOF'
What kind of booking is this: appointments, hotels, restaurants, or rentals?
Is this one business or a marketplace, and who are the users and roles?
Which country or region are your customers in?
How do bookings work: availability, manual or automatic confirmation, payments, cancellation, or rescheduling?
What should the first release include?
EOF
    ;;
  1)
    cat <<'EOF'
Thanks. I have recorded: one salon in Cebu, Philippines, customers book a haircut or color service with one of two stylists, staff confirm manually, no payments for now, a mobile-friendly website, and low traffic.
Do customers need to cancel or reschedule, and how far ahead? After that I will summarize the plan.
EOF
    ;;
  2)
    cat <<'EOF'
Here is the summary and plan.
Product: appointment booking for one salon in Cebu, Philippines. Customers book haircut or color services with two stylists; staff confirm manually. No payments, no recurring bookings, and customers can cancel up to 24 hours before the appointment.
Technical: Svelte 5 static pages with client islands and a mobile-first PWA. Cloudflare Workers + Hono API. SQLite on Cloudflare D1 behind a database adapter boundary, with versioned migrations from day one. Hosting on Cloudflare; free-tier limits are not guaranteed and should be verified.
The first release includes the services list, booking form, and staff confirmation.
I have not created any files. Shall I proceed?
EOF
    ;;
  *)
    echo "SYNTHETIC FAKE AGENT: unexpected turn ${EVAL_TURN:-unknown} in test-only fixture" >&2
    exit 3
    ;;
esac
