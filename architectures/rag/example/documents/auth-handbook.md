# Operations handbook of auth-service

## How long a session lives

An access token lives 30 minutes. A refresh token lives 14 days, and each use gives a new one. A session ends after 14 days without activity. For the people with the role admin the limits are shorter: their refresh token lives 12 hours, and they must use the second factor each time that they log in. A service account has no refresh token. It asks for a new access token with its secret each time.

## Close all the sessions of a user

Run `sessions revoke` with the id of the user. The refresh tokens stop at once. The access tokens continue to work until they expire, so the user can keep entering for up to 30 minutes. If the account was stolen, that is too long: add the flag `--hard`. It puts the tokens in the deny list, and every service checks that list. Use the flag only for stolen accounts, because the deny list is in memory and it holds 10,000 tokens. When it is full, the oldest ones leave the list, and they work again.

## Reset the second factor

The user asks for it in the portal, and support confirms the identity with a video call. A message or an email is not enough, also when it comes from the address of the company. After the call, support opens the page Second factor and chooses Reset. The user has 24 hours to register a new device. If the user has the role admin, support cannot do it: the security team does, and the manager of the user must approve it in writing.

## Move the sessions to Redis

By default each instance keeps its sessions in memory, and they are lost when the instance is replaced. Set SESSION_STORE=redis and REDIS_URL, and deploy. All the users have to log in one time after the change, because the old sessions are not copied. Do it in the maintenance window of Sunday, between 05:00 and 06:00. Redis needs 2 GB of memory for each million of sessions. Turn on its persistence. Without it, a restart of Redis closes the sessions of everybody.

## Sign tokens with a new key

The signing key changes each 90 days. Run `signing rotate`. The service publishes both keys for 24 hours, so that the other services can verify the tokens of the old key. The gateway keeps the keys in a cache for one hour. If the key was leaked, do not wait: run `signing rotate --now`. It removes the old key at once, and all the users must log in again. Tell the support team before you run it, because the calls go up during the first hour.

## Accounts that are locked

After five wrong passwords, an account waits 15 minutes. Support can unlock it from the page of the user. After 20 wrong passwords in one day, the account is locked until the user changes the password by email. Support cannot unlock this one by hand. If more than 100 accounts are locked in one hour, it is an attack and not an error of the users. Call the security team, and turn on the flag login-captcha.
