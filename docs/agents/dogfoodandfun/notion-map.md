# DogFoodAndFun: Notion map

The source of truth for the `dff-*` agents. Every page and database here sits
under DogFoodAndFun HQ. IDs are Notion page or data source IDs, not secrets.

| Name | Kind | ID / URL | Who writes |
| --- | --- | --- | --- |
| DogFoodAndFun HQ | Page | https://app.notion.com/p/42c63a9936ba81fcb086d3c2d17f96ff | Chief (recap), Gil |
| Shared rules | Page | mirrors `shared-rules.md`; set after build | Gil |
| Tasks | Database | collection://41a63a99-36ba-81a3-b426-000bbfe06608 | Chief, auditor, analytics |
| Content calendar | Database | set after build | Content, auditor |
| Social queue | Database | set after build | Social, auditor |
| Affiliate programs | Database | set after build | Analytics |
| Agent runs | Database | set after build | Every agent |
| Control room | Page | set after build | Chief |

Older pages kept for history (read, do not write):

| Name | ID / URL |
| --- | --- |
| DogFood & Fun (brand overview, 2026-10-10 audit) | https://app.notion.com/p/3f563a9936ba81168661df09a3ad98c3 |
| Dogfoodandfun Growth Plan | collection://41a63a99-36ba-8180-b47b-000b37ac358f |
| Dogfoodandfun Channel Status Map | collection://41a63a99-36ba-81c4-abaa-000b70421845 |
| Dogfoodandfun Project | collection://41a63a99-36ba-818d-9b06-000b89af7ceb |

## Fields the agents rely on

Tasks: Task, Status, Priority (P0 safety, P1 revenue, P2 growth), Area, Type
(Safety fix, Content, SEO, Technical, Social, Affiliate, Report), Owner agent,
Needs approval, Verified revision, WP post ID, Redirect target, Notes.

Content calendar: Title, Status, Keyword, Cluster, Brief, WP post ID, Draft
link, Precheck result, Verified revision, Publish date, Social (relation).

Social queue: Post, Status, Channel (Instagram, Facebook page, Facebook group),
Caption, Media, Postiz draft ID, Group name, Planned slot, Content (relation),
Verified revision.

Agent runs: Run, Agent, Status, Date, Log, Items (links).
