# Release handbook

## When you can release

You can release from Monday to Thursday, between 09:00 and 16:00. On Friday you can release only a correction of an incident, with the approval of the person on duty. From 20 November to 2 January there is a freeze, and only security corrections go out. The freeze is for all the services, also for the internal ones. A change of configuration counts as a release. A change of a flag does not, but you must write it in the channel releases.

## What a release needs

A release needs a review of another person, green tests, and a line in the changelog. If it changes the database, it also needs a review of team Platform, and the migration must work with the version before. That is because the instances are replaced one by one, and for some minutes both versions read the same tables. Do not rename a column in one release. Add the new one, copy the data, change the code, and remove the old one in a later release.

## Release step by step

Run `release start` with the name of the service. First, one instance receives 5% of the traffic for ten minutes. If the errors go over 1%, or the time of the slowest 5% of the requests doubles, the pipeline goes back by itself. Then the rest of the instances change one by one. You must be in front of the dashboard until it ends, about 25 minutes. For payment-service the first step is 1% of the traffic and it takes 30 minutes, because an error there costs money.

## Go back to the version before

Run `release undo` with the name of the service. It takes about four minutes. It changes the code, and it keeps the database as it is. If the release had a migration that deleted or changed data, do not use it. The old code can write wrong data in the new tables. In that case turn off the feature with its flag, and call team Platform. You can go back to one of the last five versions. The older images are deleted each Sunday.

## Flags

Each flag has an owner and an end date. A flag lives 60 days at most, and after that the pipeline of its service fails until somebody removes it. A flag for operations, such as payments-queue, has no end date. Turn on a flag for 1% of the users, then 10%, then 50%, and wait one hour between the steps. For a flag that touches payments, wait one day between the steps. If something goes wrong, turn it off. It takes up to one minute to arrive at all the instances.

## Secrets

Secrets live in the vault, and never in the repository or in a message. An engineer can read the secrets of the test environment. To read one of production you need an approval that lasts two hours, and the vault writes your name. If a secret arrives in a repository, deleting the commit is not enough, because there are copies. Change the secret first, in less than one hour, and then clean the history. Tell the security team also when the repository is private.
