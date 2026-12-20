# Gear Swap

**Live app:** [YOUR AMPLIFY URL]
**Repo:** [YOUR GITHUB REPO URL]
**Demo video:** [YOUR YOUTUBE URL]

## The problem

Every winter, spare blankets, jackets and heaters sit unused in one hostel room or house while someone nearby is cold. Students move between cities, buy a heater for one season, and leave it behind. Others, often new arrivals, can't easily afford or find warm gear. There's no simple way to connect the two.

Gear Swap is for students and neighbours. A person with a spare item posts it in under a minute. Someone who needs it claims it, and gets the giver's contact details to arrange a pickup. No account is needed.

## What I built

Gear Swap is a small web app with three actions:

- **Post an item:** enter what it is, where it is, and your contact details.
- **Browse items:** see everything on offer and whether it's still available. Contact details are never shown in the public list.
- **Claim an item:** enter your name and click Claim. Only the person who successfully claims it sees the giver's contact details.

The core engineering problem is two people claiming the same blanket at the same moment. I solved it with a DynamoDB conditional update. The claim only succeeds if the item's status is still "available" at the instant of the write, and the check and the update happen atomically. The second person gets the message "Sorry, someone just claimed this one." I tested this by clicking Claim on the same item from two browser tabs at once, and it is shown in the demo video.

I also validate and limit input lengths on the server, and the list endpoint deliberately leaves out contact details.

## Where AWS fits

- **AWS Lambda** holds all the logic: posting, listing and claiming. It's exposed through a Lambda Function URL.
- **Amazon DynamoDB** stores the items and provides the atomic conditional write that prevents double claims.
- **AWS Amplify Hosting** serves the web page publicly.

The demo video shows the Lambda function, the DynamoDB table with real items in it, and the Amplify app.

## AI tools used

- **Claude (Anthropic)** helped me plan the project, and wrote and explained the Lambda function and the web page, which I then set up, deployed and tested myself.
- **AWS libraries:** the Lambda function uses `boto3`, the open-source AWS SDK for Python.

## Limitations and next steps

- There is no login, so anyone could post a fake item. The next step is adding Amazon Cognito so posters and claimers are real, verified users.
- The giver's contact is shown once to the claimer, who has to note it down. A proper version would let claimers see their claimed items later.
- Next I would add a "picked up" status, category filters, and an email to the giver through Amazon SNS when their item is claimed.