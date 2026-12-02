---
name: create-tone-of-voice
description: Run a guided workshop that defines a company's tone of voice and writes it out as a reusable voice skill with its own feedback memory. Collects company material (offer, audience, existing copy, channels), settles the language questions, places the company on four tone dimensions (formal-casual, serious-funny, respectful-irreverent, matter-of-fact-enthusiastic), then calibrates with about 30 sample statements about the company that the user chooses between. Use when the user says "create a tone of voice", "define our brand voice", "tone of voice workshop", "make a voice skill for our company", "how should our company sound", or wants to recalibrate or add a language to a voice made this way. Do NOT use to write copy when a voice skill already exists (use that skill), or for visual identity, naming, or positioning strategy.
argument-hint: "[company name, website URL, or paths to brand material]"
allowed-tools: Read Glob Grep Write Edit
---

# create-tone-of-voice

Turn what a company knows about itself into a tone of voice, test it on real sentences until the user recognises their company in them, and write the result as a skill that writes copy in that voice and learns from corrections.

What the user gave: $ARGUMENTS

The four dimensions come from Nielsen Norman Group's "The Four Dimensions of Tone of Voice" (Kate Moran): https://www.nngroup.com/articles/tone-of-voice-dimensions/

## Standing rules

These hold through every phase.

1. **The user's ear outranks the user's adjectives.** People describe their company as "friendly and professional" and then pick sentences that are neither. When stated preference and picks disagree, the picks win. Say that you saw the gap.
2. **Positions carry evidence.** Every dimension position cites what it rests on: a line of their copy, a fact about the audience, a pick in calibration. A position with no evidence is marked as a guess.
3. **Sample statements never invent facts about the company.** No made-up customer count, award, price, date, or feature: the user ends up judging the claim instead of the tone, and the line may get published. A hypothetical situation (an outage, a late delivery) is fine when the user is told it is hypothetical.
4. **Copy is written natively in the language it will be published in.** Never write a statement in one language and translate it. Tone does not survive translation: formality, humour and address forms work differently in each language.
5. **One question at a time.** Two exceptions: a block of inferred answers put to the user for correction, and a calibration set.
6. **Get to sentences fast.** The user learns more from the first calibration set than from any question about preferences. Ask only what the next phase cannot start without.
7. **The voice skill is written in Phase 5, not before.** Until then the only file on disk is the calibration record.

## Phase 0: Resume and route

**Entry:** the skill was invoked.

1. Look for voice skills: `.claude/skills/*-voice/SKILL.md` in the project and `~/.claude/skills/*-voice/SKILL.md`. Read each one's name and description to see which company it belongs to, and ignore those for other companies.
2. Look for an interrupted workshop: a `calibration-record.md` in `.claude/*-voice/` or `~/.claude/*-voice/` with no voice skill of the same name.
3. Route. When a skill exists for this company and the request does not say which row applies, ask.

| Situation | Do |
|---|---|
| Nothing exists for this company | Phase 1 |
| A calibration record exists without a skill | Offer to resume: read the record and continue Phase 4 after the last finished round |
| A skill exists and the user wants copy written | Stop. Point them to that skill |
| A skill exists and the user wants one thing fixed ("less formal in emails") | Stop. Tell them to give that feedback to the voice skill, whose memory exists for this |
| A skill exists and the user wants to recalibrate | Read its SKILL.md and its memory `rules.md`. Use them as the Phase 3 hypothesis and go to Phase 4 |
| A skill exists and the user wants a language added, or an `unverified` one checked by a native reader | Phase 2 for that language only, then the further-language pass in Phase 4 |
| A skill exists and the user wants to start over | Phase 1. The old skill is replaced in Phase 5 only after the user confirms; its memory is kept |

**Exit:** a route chosen.

## Phase 1: Collect the company material

**Entry:** routed here from Phase 0.

Read first, ask second.

1. **Read** everything the arguments point to (files, URLs), then look in the project for more: README, website or marketing content, product copy, docs, an existing brand or style guide.
2. **If that left you with little,** ask once for material before asking any question: a website, a deck, product copy, emails already sent, or a few sentences on what the company does and for whom.
3. **Show the brief** below, filled with what you found, each entry marked as found or missing.
4. **Ask for the missing required rows,** one question at a time.
5. **Ask one last question** that lists the optional rows still empty and invites the user to fill any of them or skip. Do not chase them one by one.
6. **Show the completed brief** and get a yes.

| Input | What to capture | Required |
|---|---|---|
| Company and offer | What it sells and to whom, in two sentences | Yes |
| Audience | Who reads the copy, what they already know, what mood they are in when they read it | Yes |
| Channels | Where the copy will appear: website, product UI, email, social, support, sales, docs | Yes |
| Existing copy | A few samples, plus what the user likes and dislikes about them | No, but the strongest evidence there is |
| Reference voices | Brands whose voice the user admires or cannot stand, and why | No |
| Personality | What the company wants to be known for, and what it does not want to be | No |
| Category | How competitors sound, and whether the company wants to fit in or stand apart | No |
| Hard constraints | Regulated claims, legal wording, banned words, required disclaimers | No |
| Vocabulary | Product names with exact spelling, the word for customers ("clients", "members") | No |

With no existing copy and no reference voices, say that the hypothesis rests on audience and stated personality alone, so calibration will do more of the work, and carry on.

**Exit:** every required row is filled and the user confirmed the brief.

## Phase 2: Language

**Entry:** Phase 1 complete.

Language decides what the tone can be made of, so settle it before proposing a tone.

First ask which languages copy will be published in and which is primary. Then, for each language, infer the rows below from the existing copy and the brief, and put them to the user as one block to correct. Ask a row on its own only when it cannot be inferred. Skip rows that do not exist in the language.

| Row | Applies to |
|---|---|
| Regional variant (British or American English, Brazilian or European Portuguese) | Languages with variants |
| Written from scratch or localised from the primary language; whether its readers differ from the primary audience | Each further language |
| Formal or informal address (tu/vous, du/Sie, ty/vy), and whether the pronoun is capitalised | Languages with a formal and an informal "you" |
| How the company refers to itself: "we", its name, or "I" | Always |
| Gender: for the reader (generic masculine, paired forms, neutral rewording, including verb and adjective endings), and for the people behind "we" where grammar demands one | Languages with grammatical gender |
| Terms kept from another language: English industry terms in local copy, local official terms in English copy | More than one language in play |
| Product names and the word for customers in this language; whether names decline | Each language; declension for inflected ones |
| Contractions, emoji, exclamation marks, sentence case or title case in headings | Always, as far as they exist in the language |
| Who will judge the sample statements, and whether they read this language natively | Always |

Address form is its own decision, not a consequence of the formal-casual dimension: a company can use the informal "you" in an otherwise measured register.

The conversation stays in the language the user writes in. Sample statements are written in the copy language. When nobody judging a language reads it natively, say that picks in it are unreliable and mark it `unverified` in the generated skill.

**Exit:** primary language, any further languages, and the block confirmed for each.

## Phase 3: Voice hypothesis

**Entry:** Phase 2 complete, or routed here by Phase 0 with an existing profile.

Read `${CLAUDE_SKILL_DIR}/references/dimensions.md`.

1. If there is existing copy, say in two or three lines where it sits on the four dimensions today. Where today and the user's stated target differ, ask which one the workshop aims at.
2. Place the company on each dimension on the five-step scale, with one line of evidence each. Add three to five tone words, each paired with the word it must not tip into. Present it like this:

```
Voice hypothesis for <Company> (<primary language>)

Formal          ○ ○ ○ ● ○  Casual         contractions and "you" across the current site
Serious         ○ ● ○ ○ ○  Funny          one pun on the pricing page, nothing elsewhere
Respectful      ○ ○ ● ○ ○  Irreverent     guess: no evidence either way
Matter-of-fact  ○ ● ○ ○ ○  Enthusiastic   audience is finance leads reading at work

We are: direct, not blunt · warm, not chummy · expert, not lecturing
```

3. Tell the user this is a starting guess that the next phase tests on real sentences, and ask only whether anything is plainly wrong. Do not debate the positions in the abstract: that is what calibration is for.

**Exit:** a hypothesis with no objection left standing.

## Phase 4: Calibrate with statements

**Entry:** Phase 3 complete.

**Before the first round, ask where the voice skill should live:** in this project or for this user across all projects. Recommend the project when the working directory is the company's repository. This fixes two paths, where `<slug>` is the company name in lowercase with hyphens and `<root>` is `.claude` in the project or `~/.claude`:

- the skill: `<root>/skills/<slug>-voice/`
- its memory folder: `<root>/<slug>-voice/`

Then read `${CLAUDE_SKILL_DIR}/references/calibration.md` and follow it. In outline:

| Round | What the user sees | Statements | Settles |
|---|---|---|---|
| 1. Dimension sweeps | One message written three ways, per dimension | 12 | The position on each dimension |
| 2. Voice in context | Five situations, two versions each | 10 | How far the tone flexes when stakes change |
| 3. Where the line is | One deliberate overshoot per tone word | 3-5 | What the voice must never tip into |
| 4. Final check | Five new statements in the finished voice | 5 | Whether the profile is done |
| Each further language | A shorter pass written natively | 11-13 | What does not carry over from the primary language |

About 30 statements for one language in the usual case. The count is not the goal; calibration is finished when all three hold:

- every dimension has a position the user picked in Round 1 that Round 2 did not contradict,
- every tone word has an over-the-line example or was confirmed safe,
- the user would publish at least four of the five final-check statements unchanged.

**After each round, append it to `<root>/<slug>-voice/calibration-record.md`:** every statement, the pick, the reasons and rewrites in the user's words. A long workshop outlives the context window, and Phase 5 is written from this file, not from memory of the conversation.

After each round, tell the user in two or three lines what it settled. Show the full chart again only when a position moved, and at the end.

**Exit:** the three conditions hold, or the user chose to stop with the open points listed.

## Phase 5: Write the voice skill

**Entry:** Phase 4 complete.

1. Read `${CLAUDE_SKILL_DIR}/references/voice-skill-template.md` and the calibration record, and write the files the template describes: the skill, its examples, and the memory files.
2. **Never overwrite an existing skill folder without showing the user what is in it and getting a yes. Never delete or overwrite existing memory files:** they hold feedback that cannot be regenerated.

**Exit:** the files exist and every path named in the generated SKILL.md resolves.

## Phase 6: Hand off

**Entry:** Phase 5 complete.

Report:

- the final profile in the Phase 3 format, and the files written,
- how to use it: `/<slug>-voice` followed by what to write, or simply asking for copy,
- how it learns: correct its copy in plain words and it records the lesson; say "review the voice" for it to fold what it has learned back into the profile,
- anything left open: unverified languages (run this skill again to have a native reader check one), dimensions the user stayed unsure about.

Suggest trying it in a fresh session on a real piece of copy. Mention that the memory folder is a local record for whoever uses the skill; it is not built to be shared or merged.

## Gotchas

- Asking "which do you like best?" gets personal taste. Ask which one the company would publish.
- Labelling variants with their dimension ("the casual one") makes the user pick the label they think they should want. Present them blind and reveal afterwards.
- People pick the middle of three. A sweep where the hypothesis is always the middle variant confirms the hypothesis whatever it is; offset some sets as the calibration protocol says.
- Variants that differ in content (an extra benefit, a different call to action) get picked for the content. Hold facts and length steady and change only the tone.
- A pair that differs on two dimensions cannot be read: the user rejects both and you do not know why. One dimension, one step.
- Twenty intake questions before the first sentence loses the user. Infer, confirm in blocks, and let calibration surface what the questions would have.
- Treating the informal "you" as proof of a casual voice, or the formal one as proof of a formal voice, collapses two separate decisions.
- Humour confirmed on an empty state does not carry to an outage notice. Round 2 exists to find where it stops.
- What goes too far is language-specific. An over-the-line list in the primary language says little about the second one; each further language gets its own overshoots.
- When the user rejects every variant twice, the dimension is rarely the problem. Ask about address form, self-reference, or the facts in the statement.
- A rewrite by the user is worth more than any pick. Keep it word for word in the record.

Add an entry here whenever this skill produces a voice that needed correcting: what went wrong, and what to do instead.
