# Frontmatter schema

Every published note carries frontmatter that states its place in the curriculum. Links in frontmatter are quoted wiki links (`"[[note|Label]]"`) so Obsidian and Quartz both resolve them. This folder is excluded from the published site.

## Shared fields

| Field | Meaning |
|---|---|
| `title` | Display title used by Quartz and Obsidian. |
| `aliases` | Other names the note can be linked by, such as `Chapter 4`. |
| `description` | One or two sentences on what the note covers; used for search and link previews. |
| `type` | `chapter`, `foreword`, `glossary-term`, `index` or `overview`. |
| `part`, `part_title` | Curriculum part: 0 Foundational Overview, 1 Core Language, 2 Codebase Architecture, 3 Backend Services, 4 Rule Engines, 5 Frontends and Desktop, 6 Packaging and Operations. |
| `prerequisites` | Notes that must be understood first. Chapters list chapters; glossary terms list terms. |
| `tags` | Quartz tag pages, such as `chapter` and `part-2`. |

## Chapters and Foreword (`type: chapter` / `foreword`)

| Field | Meaning |
|---|---|
| `subtitle` | The part of the heading after the em dash. |
| `chapter` | Chapter number. |
| `primary_domain` | The chapter's domain in the Master Traversal Matrix of the primer. |
| `reading_order` | Position in Track A (Foreword is 1, Chapter 0 is 2). |
| `previous`, `next` | Neighbouring notes in reading order. |
| `recommended_prerequisites` | Chapters that help but are not required. |
| `assumed_knowledge` | Background from outside the curriculum. |
| `learning_objectives` | What the reader can do after the chapter. |
| `key_concepts` | Glossary terms whose Curriculum Reference includes this chapter. |
| `technologies` | Crates, tools and platforms used. |
| `deliverable`, `artifacts` | What is built, and the crates or programs it produces. |
| `milestone_gate` | The verification gate the chapter leads up to. |
| `learning_tracks` | Reading tracks (A, B, C) that include the chapter. |
| `external_resources` | Companion books from the primer's bookshelf. |

## Glossary terms (`type: glossary-term`)

| Field | Meaning |
|---|---|
| `domain` | One of the twelve glossary domains. |
| `introduced_in` | The first chapter that covers the term. |
| `chapters` | Every chapter in the term's Curriculum Reference. |
| `related` | Terms worth reading alongside this one. |

## Index pages (`type: index` / `overview`)

`audience`, `parts`, `learning_tracks`, `milestone_gates` and `start_here` describe the curriculum as a whole.
