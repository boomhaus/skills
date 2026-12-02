# Calibration Protocol

Read this file at Phase 4. It defines the rounds of sample statements, how to read the user's answers, what to record, and when to stop.

The method is the one the NN/g article uses to show the dimensions: keep the message fixed and change one dimension at a time, so that a pick can only mean one thing.

## Rules for Every Statement

- **Real content.** Each statement says something true about the company, built from the brief: its real product, real features, real audience. If a statement needs a fact you do not have (a number, a date), pick a different message instead of inventing one.
- **Hypothetical situations are allowed, invented facts are not.** A reply to a frustrated customer needs something to have gone wrong. Ask the user for a real incident; if they have none, make up a plausible situation, tell the user it is hypothetical when you show the set, and label it so in the record.
- **Only the tone differs.** Within a set, every variant carries the same facts and the same call to action. No variant gets an extra benefit. Length may differ only as far as the tone itself causes it.
- **Short.** One or two sentences. Headlines shorter.
- **Native.** Written directly in the copy language, with the Phase 2 answers (address form, self-reference, gender, vocabulary) applied to every variant.
- **Blind in Rounds 1 and 2.** Label variants A, B, C in shuffled order. No dimension names, no "the casual one". After the pick, say in one line what differed.
- **Ask about the company, not the person.** "Which of these would <Company> publish?" Not "which do you prefer?"
- **Always leave two exits:** "between two of them" and "none of these, I'd say it like this".

When asking with a question tool (`AskUserQuestion` in Claude Code), put each statement's full text inside its option, because the dialog can cover the message above it. One set per question; the sets of a round can go into one dialog. Without a question tool, print the set and wait.

A rewrite by the user is the strongest evidence there is. Read it against the four dimensions, say what it tells you, and record it word for word.

## Round 1: Dimension Sweeps

One set per dimension, three variants per set: 12 statements. In each set the three variants sit on neighbouring steps of that one dimension, and the other three dimensions stay at the hypothesis.

**Do not put the hypothesis in the middle of every set.** People pick the middle of three, so a set centred on the hypothesis confirms it whatever it is. Build the sets like this:

- In two of the four sets, centre the hypothesis: one step below, the hypothesis, one step above.
- In the other two, put the hypothesis at the edge: the hypothesis and the two steps beyond it, on the side the evidence is weaker for. Choose for these the dimensions whose hypothesis is a guess or rests on stated personality alone.
- When the hypothesis is at step 1 or 5, the set is that step and the two next to it, which is an edge set already.

Use a different message for each dimension, chosen for where that dimension shows most:

| Dimension | Message to write three ways |
|---|---|
| Formal - casual | What the company does, as it would appear at the top of an About page |
| Serious - funny | A low-stakes product or site moment: an empty state, a 404, a small hiccup |
| Respectful - irreverent | A line about the problem the company solves, or about how the category usually handles it |
| Matter-of-fact - enthusiastic | A real feature or offer from the brief, presented to someone who has not seen it. Do not call it new unless it is |

If the company has no product UI, replace the empty-state message with another low-stakes one: an out-of-office reply, a newsletter sign-up confirmation.

Reading the answers:

| The user | Do |
|---|---|
| Picks the hypothesis variant | Position confirmed |
| Picks another variant | Move to it. If it was at the edge of the set and the scale continues past it, show one more variant a step further against the pick, and repeat until the inner one wins |
| Says "between A and B" | There are no half steps. Take the step nearer the hypothesis and record the lean in words ("casual, but short of slang") |
| Rejects all three | Ask what is wrong with them, or for a rewrite. Build one new set from the answer |
| Rejects the second set too | Stop sweeping. The problem is usually a mechanic (address form, "we" versus the company name) or the content of the message. Ask about those directly |
| Picked the middle variant in all four sets, including the edge sets | That is middle bias, not four findings. Say so, and re-ask the two edge sets as pairs: the hypothesis against the user's pick, with no middle to choose |

## Round 2: Voice in Context

Five situations, two variants each: 10 statements.

Choose the five situations that matter most for the channels in the brief. Include at least one where the reader is unhappy and at least one that is public marketing.

| Situation | Shift to test |
|---|---|
| Homepage headline with a supporting line | More enthusiastic |
| Welcome or first onboarding message | More casual |
| Bad news: price increase, outage, delay, apology | More serious |
| Reply to a frustrated customer | More respectful |
| Call to action: button text with one line above it | More matter-of-fact |
| Social post | More funny if the voice has any humour, otherwise more casual |
| Opening of a sales or outreach email | More respectful |
| Opening of a job ad | More enthusiastic |
| Billing, security, or legal-adjacent notice | More serious |

For each situation:

- **Variant A** is the base profile applied without adjusting, including its humour and its enthusiasm where the base has any. In an apology that can read as tone-deaf. That is the point: the pair asks whether the voice should bend here.
- **Variant B** is the base shifted **one step on the one dimension** in the table. Where the base already sits at that end, shift the dimension whose Round 1 result was least certain instead.

One dimension only. A pair that moves two cannot be read.

Reading the answers:

| The user | Record |
|---|---|
| Picks A | "No shift" for this situation |
| Picks B | The shift, in words: "bad news: no humour" |
| Takes one and borrows from the other ("A, but with B's greeting") | The borrowed element as the shift, exactly as specific as the user was |
| Rejects both | Ask for a rewrite or for what is wrong, and record the shift from that. Often the situation needs a different dimension to move than the table guessed |
| Picks B in four or five situations, all in the same direction | The base profile is off, not the situations. Move the base one step in that direction and tell the user |

A situation may need a second shift (bad news that is both more serious and more respectful). Test it with a second pair only when the first pick left the statement still sounding wrong to the user; otherwise leave it.

A Round 2 pick that contradicts Round 1 outside of a situation shift (the user chose "leans funny" in the sweep and rejects every hint of humour here, including in the social post) is a contradiction to resolve now. Show both picks side by side and ask which one is the company.

## Round 3: Where the Line Is

One statement per tone word: 3 to 5 statements.

Each statement deliberately overshoots into the paired anti-word: "confident" written until it is arrogant, "friendly" until it is chummy. This round is not blind. Tell the user up front that these are meant to go too far, and ask which ones do.

| The user says | Do |
|---|---|
| Too far | Ask what tips it over. It is usually one word or one move (an exclamation mark, a joke at the reader's expense). Record the statement as an off-voice example with that reason |
| Fine | The line is further out than assumed. Note it; if the statement is one they would publish, the related dimension may sit a step further out, so check with one follow-up pair |

The result is the voice's "never" list, each entry with an example the generated skill can compare against.

## Round 4: Final Check

Five new statements in the finished voice, single versions, unlabelled. Each carries a message not used in an earlier round; prefer situations not used either, and repeat a situation only when the brief has run out of new ones. Apply the Round 2 shifts where the situation calls for one.

For each, ask: publish as it is, or change something? If change, what?

A statement counts as accepted only when unchanged. An edit of a single word is still an edit: keep the edited version as the on-voice example and record what the edit says about the voice, whether or not the check passes.

| Result | Do |
|---|---|
| Four or five accepted unchanged | Calibration is done |
| Three or fewer | Apply the changes, work out which part of the profile they point at, update it, show the update, and run five more new statements |
| Second pass also fails | Stop generating. Ask the user to rewrite the two statements furthest from the mark themselves. Derive the correction from the rewrites, then run one last pass |

## Further Languages

For each language after the primary, carry the profile over and run a shorter pass natively in that language: 11 to 13 statements. The Phase 2 answers for the language are already settled; apply them.

1. **One formal-casual sweep** (3 statements). Formality is the dimension that transfers worst between languages.
2. **Where the line is** (3 to 5 statements), as in Round 3. What makes a line chummy or arrogant is specific to the language, so the primary language's overshoots do not stand in for these.
3. **A final check** (5 statements), as in Round 4, with the same pass mark.

Write for that language's readers, who may differ from the primary audience (Phase 2). Choose messages for them instead of mirroring the primary-language statements one for one: a parallel set is a translation in all but name.

Record any position that lands differently from the primary language as a per-language note. If nobody who reads the language natively is judging, run the pass anyway, mark the language `unverified`, and say so at hand-off.

## When It Is Enough

Calibration is finished when all three hold for the primary language:

1. Every dimension has a position the user picked in Round 1, and Round 2 did not contradict it or the contradiction was resolved.
2. Every tone word has an over-the-line example, or the user confirmed its overshoot was acceptable.
3. The final check passed: at least four of five publishable unchanged.

Each further language is finished when its own final check passes.

The usual run for one language is 30 to 32 statements (12 + 10 + 3 to 5 + 5). Reruns can take it toward 50. If the count for one language passes 50 without a passing final check, stop and name what keeps conflicting. The usual causes are two decision-makers with different ears, or a user judging by personal taste instead of what the company would publish. Ask directly which it is; more statements will not settle it.

The user can stop early at any point. Write the skill from what is settled and list the unsettled points as open in the generated SKILL.md.

## The Calibration Record

After each round, append it to `calibration-record.md` in the memory folder (the path is fixed at the start of Phase 4). Create the folder if it is missing. On a recalibration, append under a new dated heading and leave earlier runs in place.

```markdown
# <Company> voice: calibration record

## <YYYY-MM-DD> - brief

<The confirmed brief and the Phase 2 language answers, compact. Existing copy samples word for word, with what the user liked and disliked.>

## <YYYY-MM-DD> - hypothesis

<The Phase 3 block.>

## <YYYY-MM-DD> - Round 1 (<language>)

### Formal - casual: <message>
- A (leans formal): "<statement>"
- B (neutral): "<statement>"
- C (leans casual): "<statement>" <- picked
- User: "<reason or rewrite, word for word>"
- Settled: <position, lean in words>

## <YYYY-MM-DD> - Round 2 (<language>)

### <Situation> <(hypothetical: <the made-up circumstance>)>
- A (base): "<statement>"
- B (<dimension> one step toward <pole>): "<statement>" <- picked
- User: "<reason or rewrite>"
- Shift: <in words>
```

Rounds 3 and 4 and further languages follow the same pattern: every statement, what the user said, what it settled.

The record is the source for Phase 5. Picked and rejected versions of the same message are the most useful thing in it: they show the voice by contrast.
