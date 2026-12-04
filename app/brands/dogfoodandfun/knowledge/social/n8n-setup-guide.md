# n8n Social Media Pipeline — Setup Guide

## What This Does

When a new post is published on dogfoodandfun.com, this workflow automatically generates an Instagram caption, Facebook post, and 30-second Reel script using Claude AI — all in Nalla's Dad's voice. Results are saved to a Google Sheet and you get a Slack notification to review before scheduling.

## Required Credentials

Add these in n8n → Settings → Credentials:

1. **WordPress API** — Your dogfoodandfun.com REST API URL (`https://dogfoodandfun.com/wp-json`) plus application password for the `claude_user` account.
2. **Anthropic API** — Your Claude API key (uses `claude-sonnet-4-6` model). Get one at console.anthropic.com.
3. **Google Sheets OAuth2** — Connect your Google account, then set the target spreadsheet ID in the "Save to Google Sheets" node.
4. **Slack API** (optional) — Bot token with `chat:write` permission. Set the notification channel in the Slack node.

## Import Steps

1. Open n8n → Workflows → Import from File
2. Select `n8n-social-pipeline.json`
3. Add the 4 credentials above
4. Set the Google Sheets document ID in the Sheets node
5. Activate the workflow
