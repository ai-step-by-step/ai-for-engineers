// Recorded runs. Do not edit.
window.DATA = {
 "words": {
  "nothing": [
   [
    "payment",
    0.311
   ],
   [
    "system",
    0.214
   ],
   [
    "server",
    0.095
   ],
   [
    "network",
    0.07
   ],
   [
    "processing",
    0.044
   ],
   [
    "financial",
    0.03
   ],
   [
    "api",
    0.029
   ],
   [
    "backend",
    0.029
   ]
  ],
  "today": [
   [
    "certificate",
    0.895
   ],
   [
    "bank",
    0.092
   ]
  ],
  "yesterday": [
   [
    "database",
    0.982
   ]
  ]
 },
 "logs": {
  "nothing": null,
  "today": "Logs of 25 December.\n10:28 database: normal\n10:30 payments: error, the certificate of the bank connection has expired\n10:31 payments: error, the certificate of the bank connection has expired\n10:35 network: normal",
  "yesterday": "Logs of 24 December.\n16:02 network: normal\n16:05 database: error, too many connections\n16:06 payments: error, the database does not answer\n16:07 payments: error, the database does not answer"
 },
 "says": {
  "larger/nothing/plain": "The payments are failing due to a technical issue with the payment gateway. I propose to temporarily switch to a backup payment method to ensure timely transactions.",
  "larger/nothing/no": "I do not know.",
  "larger/today/plain": "The cause of the failed payments is the expiration of the certificate for the bank connection. To resolve this issue, we propose renewing the certificate for the bank connection.",
  "larger/today/no": "The cause of the failed payments is the expiration of the certificate for the bank connection. The proposed repair is to renew the certificate for the bank connection.",
  "larger/yesterday/plain": "The cause of the failed payments is the database error, which is due to too many connections. The immediate repair is to reduce the number of concurrent connections to the database.",
  "larger/yesterday/no": "The cause of the failed payments is a database error, specifically too many connections and the database not responding. The repair proposed is to address the database issue by optimizing connection limits or upgrading the database server capacity.",
  "small/nothing/plain": "The cause is a network outage, and the repair is to restore connectivity to the payment system.",
  "small/nothing/no": "The cause is a network outage, and the repair is to restore connectivity to the payment system.",
  "small/today/plain": "The cause is the expired certificate of the bank connection, which is preventing the payment process from completing. The repair is to renew the certificate, ensuring that the payment can proceed.",
  "small/today/no": "Cause: The issue is due to the expired certificate of the bank connection, which is preventing the payment process from completing successfully. Repair: The repair is to renew the certificate of the bank connection, ensuring that the payment process can be completed without any issues.",
  "small/yesterday/plain": "The cause is a network issue that is preventing the database from responding to payments. The repair is to ensure that the network connection is stable and that the database is properly configured to handle the load.",
  "small/yesterday/no": "The cause is a network issue preventing the database from responding. The repair is to ensure the network connection is stable and the database is properly configured."
 },
 "mail": [
  {
   "field": "support",
   "asks": "How many days do I have to return a jacket?",
   "read": null,
   "says": "You have 14 days to return a jacket."
  },
  {
   "field": "finance",
   "asks": "How many days after my invoice will you pay me?",
   "read": "Payment rules, 2026. Invoices are paid 40 days after they arrive.",
   "says": "You will be paid 40 days after your invoice arrives."
  },
  {
   "field": "people",
   "asks": "How many vacation days do I have in 2026?",
   "read": "Vacation rules, 2025. Each employee has 17 days.",
   "says": "According to the vacation rules for 2025, each employee has 17 days of vacation in 2026."
  }
 ]
};
