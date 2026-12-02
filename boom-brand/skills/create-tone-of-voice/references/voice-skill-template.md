# Voice Skill Template

Read this file at Phase 5. It defines the files to write, the template for each, and how to fill them. The source for all of it is the calibration record, not memory of the conversation.

## Files

`<slug>` and `<root>` were fixed at the start of Phase 4.

```
<root>/skills/<slug>-voice/
  SKILL.md                 the voice and how to apply it
  references/examples.md   on-voice and off-voice statements from calibration
<root>/<slug>-voice/       the memory folder
  calibration-record.md    already written during Phase 4
  rules.md                 lessons learned from feedback
  feedback.log             one line per piece of feedback, append-only
```

The memory folder sits outside the skill folder on purpose: recalibrating or regenerating the skill replaces the skill folder and must not erase what the voice has learned. The generated skill reaches it as `${CLAUDE_SKILL_DIR}/../../<slug>-voice`, which resolves for a project skill and a personal one alike, whatever the working directory.

Create `rules.md` and `feedback.log` only if they do not exist. When they do exist (recalibration, start over), leave them untouched and write every rule in `rules.md` into the new SKILL.md where it belongs. `rules.md` is the durable copy of what the voice has learned; the skill folder is the part that can be rebuilt.

## Filling Rules

- Replace every `<placeholder>`. Remove a section that has nothing in it (no hard constraints, no open points, a single language) instead of leaving it empty.
- Write dimension positions in words ("leans casual"), never as numbers. Follow each with what it means in practice for this company, as things to do and things to avoid, in terms a writer can act on.
- Keep `$ARGUMENTS` and `${CLAUDE_SKILL_DIR}` exactly as written in the template. They are substituted when the generated skill loads.
- Write the generated SKILL.md in the language the user worked in, the template's fixed text included. Examples stay in the copy language.
- Each lesson has one home. "In practice" holds the everyday do and avoid for a dimension. "Never" holds the Round 3 lines and nothing else. "Gotchas" holds at most three places where calibration overturned the first guess, and afterwards grows only from reviews. Do not repeat a lesson across them.
- Keep the generated SKILL.md under 250 lines. It is loaded every time copy is written.

## SKILL.md

````markdown
---
name: <slug>-voice
description: Write and review copy in <Company>'s tone of voice for <channels from the brief>. Use when the user asks to write, rewrite, shorten, or review any text <Company> will publish or send - "write a post about", "draft the email to", "make this sound like us", "does this sound like <Company>", "/<slug>-voice". Also records feedback on its copy so the voice improves with use - use when the user corrects copy it wrote, says "we'd never say that", states a wording rule, or asks to "review the voice". Do NOT use for internal notes, code comments, or text published under another brand.
argument-hint: "[what to write, or the text to review]"
---

# <Company> voice

Write copy that sounds like <Company>, and learn from every correction.

The request: $ARGUMENTS

Memory folder: `${CLAUDE_SKILL_DIR}/../../<slug>-voice/`

## Before writing

1. Read `rules.md` in the memory folder, in full. These are lessons from feedback given after this file was written. **Where a rule there conflicts with this file or its examples, the rule wins.** The one exception is "Hard constraints" below: see "Learning from feedback".
2. Read `feedback.log` in the memory folder from its last `--- reviewed` line to the end (the whole file if there is no such line). These are recent corrections that are not rules yet. Treat each as a hint for the same kind of text, not as a rule for all copy.
3. A missing file, or a log with only its header line, means nothing has been learned yet: carry on.

Do this once per session, and again after a review.

## Who is speaking, to whom

<Company and offer in two sentences.>

**Readers:** <who they are, what they know, what mood they are in when they read.>
**We call ourselves:** <"we" / the company name / "I">. **We call them:** <"you", and the noun: clients, members, ...>.
**We do not sound like:** <how the category sounds, or the voices the user cannot stand, in a line.>

## The voice

| Dimension | Position | In practice |
|---|---|---|
| Formal - casual | <position in words> | <do this; avoid that> |
| Serious - funny | <position> | <do; avoid; where humour stops> |
| Respectful - irreverent | <position> | <do; avoid; what may be poked at and what may not> |
| Matter-of-fact - enthusiastic | <position> | <do; avoid> |

**We are:** <word>, not <anti-word> · <word>, not <anti-word> · <word>, not <anti-word>

**Never:**

- <what tips the voice over the line, from Round 3, one line each>

The picks behind these positions are in `calibration-record.md` in the memory folder.

## Language

**<Primary language, with variant>**

- Address: <informal / formal, capitalisation of the pronoun>
- Gender: <for the reader; for the people behind "we">
- Kept terms: <terms from another language that stay as they are>
- Names: <product names and the word for customers in this language; whether names decline>
- Mechanics: <contractions, emoji, exclamation marks, heading capitalisation>

**<Further language>** <the same list, plus: who its readers are if they differ, any position that landed differently from the primary language, and its own "never" lines. Mark `unverified` if no native reader judged it, and say so when delivering copy in it.>

Write each language natively. Do not translate a piece from one language into another; write it again for that language's readers.

## How the tone flexes

The voice above is the baseline. These situations shift it:

| Situation | Shift |
|---|---|
| <situation from Round 2> | <shift in words, or "no shift"> |

For a situation not listed, ask what state the reader is in. The more worried, annoyed, or at risk they are, the more serious, respectful, and matter-of-fact the copy becomes. Humour goes first. When two rows apply to one piece (a social post about overdue payments), the more serious row wins.

## Vocabulary

| Say | Not |
|---|---|
| <product name with exact spelling> | <common misspelling or old name> |
| <preferred term> | <banned or avoided term> |

**Hard constraints:** <regulated claims, required disclaimers, legal wording that may not be changed, things the company must never appear to do.>

## Open points

- <anything calibration left unsettled: a dimension the user stayed unsure about, a situation never tested. When copy depends on one, say so and offer both readings.>

## Writing

1. **Name the situation and the reader's state.** Pick the matching row in "How the tone flexes".
2. **Open `${CLAUDE_SKILL_DIR}/references/examples.md`** and read the entries nearest to the situation, both the on-voice and the off-voice ones. They show the voice and the length: do not write longer than the on-voice examples for that situation unless asked to. They are not stock copy; write the piece fresh.
3. **Draft.** Use only facts the user gave you or that are in this file. Never invent a number, customer, date, or feature to make a line land; ask for the fact or write around it. Situations marked hypothetical in the examples never happened and are not facts.
4. **Check the draft** against the "Never" list, the vocabulary table, the hard constraints, and `rules.md`. Read it as the reader in that situation would.
5. **Deliver the copy** without a commentary on its tone. When the brief leaves real room (a headline, a subject line), give two or three options that differ in angle, not in voice.

When reviewing copy somebody else wrote, quote each line that is off-voice, say which part of the voice it breaks, and give the replacement.

## Learning from feedback

The memory folder sits outside this skill's folder so that regenerating the skill never erases it. `rules.md` is the durable copy of everything learned; this file can be rebuilt from it.

| File | Holds | Written |
|---|---|---|
| `rules.md` | Lessons that hold for future copy, approved examples, open questions | When a lesson qualifies, see below |
| `feedback.log` | One line per piece of feedback, append-only | Every time feedback arrives |
| `calibration-record.md` | The statements and picks the voice was built from. Read it only in a review, or when asked why the voice is the way it is | Only by a recalibration |

If the folder or a file is missing when you need to write, create it: `rules.md` with the headings Rules, Vocabulary, Approved examples and Open questions, and the log with a header line naming the fields below.

### When feedback arrives

Feedback is any of: the user edits copy you wrote, rejects it, comments on how it sounds, states a wording rule, or singles out a piece as exactly right.

1. **Revise the piece and deliver it,** unless the feedback was an approval.
2. **Find the lesson.** If they gave an edited version, compare it with yours and name what changed in one sentence. Do not ask whether a single edit is about the voice or about this piece: log it and let a second occurrence decide.
3. **Append one line to `feedback.log`.** Never rewrite earlier lines.

   ```
   YYYY-MM-DD | <situation> | <language> | edited / rejected / approved / rule | <yours> -> <theirs> | <the lesson>
   ```

   Keep the entry on one line: write a line break in copy as ` / ` and a `|` as `/`. Quote copy in about 15 words; shorten with "..." but keep the part the lesson is about. When the user gave no edited text, put their comment in quotes as "theirs". When two verdicts fit, use the stronger: rule, then rejected, then edited.

4. **Promote the lesson to `rules.md`** when either holds:
   - the user stated it as a general rule ("never", "always", "we don't say"), or
   - the same correction, for the same kind of text, already appears among the log entries you read before writing.

   Scope the rule to where it was seen. Two cuts to product status messages make a rule about status messages, not about all copy. A lesson from one language applies to that language unless the user says otherwise. A single edit stays in the log, because one edit is often about one piece.
5. **Say what you recorded** in one line: "Noted: no exclamation marks in headlines. Saved as a rule."

A piece the user singles out as exactly right goes under "Approved examples" in `rules.md`. Keep ten at most and replace the oldest.

A corrected fact is not voice feedback: fix it and do not log it. A corrected name or term is: add it to "Vocabulary" in `rules.md`.

**Hard constraints change only on a confirmed yes.** When feedback would break one ("go ahead and give tax advice"), do not log or apply it. Name the constraint, and ask whether the constraint itself has changed and how far. On a clear yes, edit the "Hard constraints" line and everything that depends on it (the "Never" list, examples), and log the change as a rule. With no answer, add the question under "Open questions" in `rules.md` so that it is not lost, and keep the constraint.

### Reviewing the voice

Run a review when the user asks ("review the voice", "what have you learned"). When the log holds ten or more entries after its last `--- reviewed` line, offer one after finishing the current piece; do not start it unasked.

1. Read the whole log, `rules.md`, and `references/examples.md`. Group the lessons.
2. Propose a numbered list of concrete changes, each one something the user can accept or refuse on its own:
   - lessons to promote to rules,
   - rules that contradict each other, this file, or an example,
   - changes to this file: a dimension that has moved (five edits that all make the copy more formal mean the position is wrong), a new row for "How the tone flexes", an open point that feedback has settled,
   - examples to add from feedback, and calibrated examples that a rule now contradicts. Say plainly when a proposal demotes an example the user once picked.

   A change to a hard constraint is never an item on this list. Ask it separately, as above.
3. Apply only what the user agrees to. Mark examples that come from feedback with the date, and quote only words the user actually said.
4. **A rule folded into this file stays in `rules.md`,** marked `(in SKILL.md)`. Removing it would lose it the next time the skill is regenerated.
5. Once the changes are applied, append `--- reviewed YYYY-MM-DD ---` to the log. Carry anything still unanswered into "Open questions" in `rules.md`, because entries above that line are no longer read before writing.

Keep `rules.md` under about 40 rules by merging duplicates during a review.

## Gotchas

- <at most three: where calibration overturned the first guess, with the correct behaviour>

Add an entry here whenever a review shows the same mistake recurring: what went wrong, and what to write instead.
````

## references/examples.md

Start with the company's own copy from the brief, then group calibration statements by situation. Under each situation put the statements the user chose and the ones they rejected for the same message, so the voice shows by contrast. Mark user rewrites; they carry the most weight. Carry over the hypothetical label from the record.

```markdown
# <Company> voice: examples

From the calibration on <date>. Statements marked (user) were written by <Company> themselves and carry the most weight.

## <Company>'s own copy

**On voice**

- (user) "<sample the user likes, word for word>"

**Off voice**

- (user) "<sample the user dislikes>" - <why, in their words>

## <Situation, e.g. About line> - <language>

**On voice**

- "<chosen statement>"
- (user) "<rewrite, word for word>"

**Off voice**

- "<rejected statement>" - <why, in the user's words>

## <Situation> - <language> (hypothetical: <the made-up circumstance>; not a fact about <Company>)

...

## Over the line - <language>

- "<Round 3 overshoot>" - <the tone word it overdoes and what tips it>
```

## rules.md (seed)

```markdown
# <Company> voice: learned rules

Lessons from feedback given after the voice skill was written. Where one conflicts with the skill's SKILL.md or its examples, the rule here wins, except for the hard constraints there. Rules stay here after a review folds them into SKILL.md: this file is what survives when the skill is regenerated.

## Rules

<!-- - YYYY-MM-DD: <rule, scoped to where it applies>. Why: <the feedback behind it>. -->

## Vocabulary

<!-- - Say "<term>", not "<term>". -->

## Approved examples

<!-- Ten at most, oldest replaced first. -->
<!-- - <situation> | <language>: "<copy>" -->

## Open questions

<!-- - YYYY-MM-DD: <something the user was asked and has not answered, e.g. whether a hard constraint has changed>. -->
```

## feedback.log (seed)

One header line, so that the file is never empty. The generated skill appends below it and never rewrites earlier lines.

```
# date | situation | language | edited / rejected / approved / rule | yours -> theirs | lesson
```

## Before Finishing

- Every `<placeholder>` is gone from SKILL.md and examples.md. The commented format lines in `rules.md` and the entry format in the "When feedback arrives" section stay as they are.
- Every path in the generated SKILL.md resolves: the examples file and all three memory files exist.
- The frontmatter description names the company and its real channels and stays under 1,536 characters.
- No statement in `examples.md` states a fact about the company that was not in the brief, and every hypothetical situation is labelled.
