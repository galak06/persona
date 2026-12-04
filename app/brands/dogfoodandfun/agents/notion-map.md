# DogFoodAndFun: Notion map

The source of truth for the `dff-*` agents. Every page and database here sits
under DogFoodAndFun HQ. IDs are Notion page or data source IDs, not secrets.

| Name | Kind | ID / URL | Who writes |
| --- | --- | --- | --- |
| DogFoodAndFun HQ | Page | https://app.notion.com/p/42c63a9936ba81fcb086d3c2d17f96ff | Chief (recap), Gil |
| Shared rules (summary) | Page | https://app.notion.com/p/42c63a9936ba811eb492e9da258b1967 | Gil (binding copy is `agents/shared-rules.md`) |
| Control room | Page | https://app.notion.com/p/42c63a9936ba81ccb637df8931e88602 | Chief, every two days |
| Tasks | Database | collection://41a63a99-36ba-81a3-b426-000bbfe06608 | Chief, auditor, analytics |
| Content calendar | Database | collection://42c63a99-36ba-81e0-b8e0-000bf11b5a95 | Content, auditor |
| Social queue | Database | collection://42c63a99-36ba-813d-bbdf-000b70e8f5d7 | Social, auditor |
| Affiliate programs | Database | collection://42c63a99-36ba-810d-abfa-000ba35fa141 | Analytics |
| Agent runs | Database | collection://42c63a99-36ba-811e-badb-000b21688310 | Every agent |

Older pages kept for history (read, do not write):

| Name | ID / URL |
| --- | --- |
| DogFood & Fun (brand overview, 2026-10-10 audit) | https://app.notion.com/p/3f563a9936ba81168661df09a3ad98c3 |
| Dogfoodandfun Growth Plan | collection://41a63a99-36ba-8180-b47b-000b37ac358f |
| Dogfoodandfun Channel Status Map | collection://41a63a99-36ba-81c4-abaa-000b70421845 |
| Dogfoodandfun Project | collection://41a63a99-36ba-818d-9b06-000b89af7ceb |

## Fields the agents rely on

Tasks: Task, Status (Not started, In progress, Verifying, Verified, Done,
Escalated, Blocked), Priority (P0 safety, P1 revenue, P2 growth), Area, Type,
Owner agent, Verified revision, WP post ID, Redirect target, Notes.

Content calendar: Title, Status (Backlog, In progress, Verifying, Verified,
Live, Escalated, Blocked), Kind, Keyword, Cluster, Brief, WP post ID, Draft
link, Live URL, Precheck result, Verified revision, Redirect target, Publish
date, Social (relation), Notes.

Social queue: Post, Status (as above plus Scheduled), Channel (Instagram,
Facebook page, Facebook group), Format, Caption, Media, Planned slot, Postiz
post ID, Group name, Verified revision, Content (relation), Notes.

Agent runs: Run, Agent, Status, Date, Log, Needs Gil, Items.
