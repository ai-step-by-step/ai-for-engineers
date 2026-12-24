# Runbook of payment-service

## Before you touch anything

Open the dashboard Payments and look at three lines: requests, errors, and free connections. Write the time in the incident channel. If the errors are under 1%, it is not an incident, and you can open a ticket for team Money. If they are over 1% for five minutes, call the person on duty of team Money, also at night. Do not restart the service before you save the logs. A restart deletes the list of open connections, and without it nobody can say which job kept them.

## Restart the service

Run `release restart payment-service`. The instances restart one by one, and the complete restart takes about six minutes. During that time the service accepts payments, but the capacity is lower by a third. Check that the health path answers in each new instance before you close the incident. There is one case in which you must not restart: between 23:50 and 00:20 the daily settlement is running. A restart in that window leaves the settlement half done, and the bank refuses the second file of the day. Wait until 00:20, or ask the head of team Money for a written approval.

## Change the size of the pool

The variable POOL_MAX sets how many connections each instance can open to the bank adapter. The value in production is 50. You can raise it to 80 without asking. Over 80, the bank closes all our connections, because our contract has a limit of 480 for the company and we have six instances. If you add instances, calculate it again: the limit divided by the number of instances. After the change, restart the service, because the variable is read only at the start.

## Refund a payment by hand

Use the tool refund-cli with the id of the payment. You need the role payments-operator, and the tool asks for a reason. The customer receives the money in three to five working days. A refund by hand is only for payments of the last 90 days. For an older payment, the card network does not accept the refund, so the finance team makes a bank transfer, and it needs the form F-12 signed by two people. Never refund a payment that has an open dispute. The customer would receive the money twice, and we cannot claim it back.

## Rotate the keys of the bank

The keys of the bank expire each 180 days, and the calendar of team Money has the date. Create the new key in the portal of the bank, save it in the vault as bank-key-next, and run `keys promote bank`. Both keys work together for 48 hours. After that, the old one stops. If you promote a key by mistake, run `keys rollback bank` in the first 48 hours. Later there is no way back, and you must ask the bank for another key, which takes one working day.

## When the bank is down

If the status page of the bank says that it is down, turn on the flag payments-queue. New payments wait in a queue, and the customer sees “We are confirming your payment”. The queue holds the payments for two hours. After two hours, it cancels them and sends an email to the customer. When the bank returns, turn off the flag slowly: 10% of the traffic each five minutes. If you turn it off at once, all the payments of the queue go out together and the bank blocks us again.
