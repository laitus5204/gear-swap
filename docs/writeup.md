# Gear Swap

**Live app:** https://gear-swap-zrjlnj.amplify.app/
**Repo:** https://github.com/laitus5204/gear-swap/tree/main
**Demo video:** https://youtu.be/19L1dPz4yZc

## The problem

Every winter, spare blankets, jackets and heaters sit unused in one hostel room or house while someone nearby is cold. Students move between cities, buy a heater for one season, and leave it behind. Others, often new arrivals, can't easily afford or find warm gear. There is no simple way to connect the two.

Gear Swap is for students and neighbors. Someone with a spare item posts it in under a minute. Someone who needs it claims it and gets the giver's contact details to arrange a pickup. No account is needed, so there is nothing to stop people from using it on the coldest morning of the year.

## What I built

Gear Swap is a small web app, deployed and live on AWS, with three actions:

- **Post an item:** enter what it is, where it is, and your contact details.
- **Browse items:** see everything on offer and whether it is still available. Contact details are never included in the public list.
- **Claim an item:** enter your name and click Claim. Only the person whose claim succeeds is shown the giver's contact details.

The main engineering problem is two people trying to claim the same item. If both load the page while a blanket is available, both see a Claim button, and only one of them can actually get it. I handled this with a DynamoDB conditional update: the claim only succeeds if the item's status is still "available" at the moment of the write, and the check and the update happen as a single atomic operation. The second person gets the message "Sorry, someone just claimed this one." I tested this by opening the site in two browser tabs, claiming an item in the first, and then claiming the same item from the second tab, whose page was still showing it as available. The demo video shows this.

Other details:
- The server validates required fields and limits the length of every input.
- The list endpoint deliberately omits contact details, so they cannot be scraped from the public page.
- The page uses plain HTML and JavaScript, styled to be readable on a phone, with clear messages for success and failure.

## Where AWS fits

- **AWS Lambda** holds all the application logic: posting, listing and claiming. It is exposed through a Lambda Function URL, so no separate API layer is needed.
- **Amazon DynamoDB** stores the items and provides the atomic conditional write that prevents double claims.
- **AWS Amplify Hosting** serves the web page publicly.

The demo video shows the Lambda function, the DynamoDB table containing the real items from the demo, and the Amplify app.

## AI tools used

- **Claude (Anthropic)** helped plan the project and wrote and explained the Lambda function. I set up the AWS resources, deployed, tested and recorded the demo myself, as well as write the web page code.
- **boto3**, the open-source AWS SDK for Python, is used inside the Lambda function.

## Limitations and next steps

- There is no login, so anyone could post a fake item. The next step is Amazon Cognito, so posters and claimers are verified users.
- The giver's contact is shown once, to the person who claims the item, so they have to note it down. A fuller version would let claimers see their claimed items later.
- The list is read with a full table scan, which is fine at this scale but would need an index or pagination as the app grows.
- Next I would add a "picked up" status, category filters, and an email to the giver through Amazon SNS when their item is claimed.
