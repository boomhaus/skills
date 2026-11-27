---
name: typescript-comments
description: Governs every comment written or changed in TypeScript and TSX code -- whether it should exist, what it says, sentence form, multi-line wrapping, and JSX comment syntax. Use on ANY task that writes, edits, refactors, or fixes .ts or .tsx code, even when the request never mentions comments, because implementing a feature, fixing a bug, and refactoring all create or move comments. Use it for every review too ("review this file", "look over this component", "anything off here?"): stale and malformed comments are review findings. Load it alongside typescript-standards, not instead of it. Also use when the user says "add comments", "document this function", "explain this in the code", "clean up the comments", "update the TODO". Load it before investigating when stray text, slashes, or a developer note renders on the page: that is usually a "//" comment inside JSX. Do NOT use for questions that only ask what code does, README or Markdown docs, commit messages, PR, review, or issue comments, config-only changes, or comments in non-TypeScript languages.
---

# TypeScript Comments

When this skill is loaded, output exactly this line before any other response:

> typescript-comments

Whether a comment should exist in TypeScript and TSX, and how to word, format, and place it when it should. This skill is the single source for comment rules; `/boom-typescript:typescript-standards` defers to it.

Code blocks are labelled in prose, not with in-code markers. Every comment in a block is written to these rules unless the block is labelled **Wrong**.

## Quick Reference

| Situation | Form |
|---|---|
| Note inside a function or module | `//` on its own line above the code, a full sentence |
| Note longer than one line | Stacked `//` lines wrapped at the print width |
| Between JSX children | `{/* */}` above the element |
| Between JSX props | `//` or `/* */` on its own line inside the tag |
| Tool directive (`eslint-disable`, `@ts-expect-error`) | The tool's syntax, then `--` and a reason sentence |

## Whether to comment

**A comment must carry information the code cannot.** Before writing one, ask: could a reader get this from the name, signature, types, or body in front of them? If yes, do not write it -- it costs reading time, drifts out of date, and dilutes the comments that matter. When reviewing or editing, delete such comments.

Never write:
- Doc comments that restate a name, getter, field, or one-line body (`/** The run id. */` on `get id()`)
- `@param id the id` / `@returns the result` tags that add nothing beyond the signature
- Labels repeating the next line (`// Layout.` above layout math, `// --- follow mode ---` above `describe('follow mode')`)
- Section banners (`// ----- Helpers -----`) -- method and function names already show the grouping
- Doc comments on test fixtures that repeat the fixture's own `description:` or obvious content

**Wrong** -- the comment is derivable from the code under it:

```ts
// True for a non-null, non-array object.
export function isRecord(value: unknown): value is Record<string, unknown> {
    return typeof value === 'object' && value !== null && !Array.isArray(value);
}
```

**Correct** -- the comment states a fact the code cannot show:

```ts
// Linux caps a single argv string at 128 KiB (MAX_ARG_STRLEN), so larger
// prompts go via stdin.
const ARGV_TEXT_LIMIT_BYTES = 128 * 1024;
```

Comments worth keeping: why a choice was made, a non-obvious constraint or invariant, an ordering or race reason, an external tool/OS/protocol quirk, a workaround with its trigger, a pointer to behavior defined elsewhere, test intent the assertion alone does not convey, and lint/TS directives. If a comment is mostly restatement with one useful clause, cut it down to that clause.

Everything below assumes the comment passed this test.

## Describe the code, not the change

A comment is read by someone who sees only the current file. They do not know what the code looked like before, what was asked for, or what bug was fixed. Anything about the edit itself belongs in the commit message.

**Wrong** -- each of these is meaningless once the diff is merged:

```ts
// Now debounced to fix the rate limit issue.
// Added null check as requested.
// Changed from 500 to 300.
// New helper for the settings page.
const debouncedSearch = useDebounce(search, 300);
```

**Correct** -- states the standing reason:

```ts
// The search endpoint allows 5 requests per second, and firing on every
// keystroke exhausts that during fast typing.
const debouncedSearch = useDebounce(search, 300);
```

The same applies to removed code: delete it. Do not leave it commented out, and do not leave a marker saying something was removed.

## Sentence form

Start with an uppercase letter and end with a period. A comment is prose, and a terminated sentence shows the reader the thought is complete rather than cut off by an edit.

```ts
// Amounts arrive in the smallest unit, so divide before display.
const displayAmount = rawAmount / 10 ** decimals;
```

- **Identifier first:** do not capitalize a code identifier to satisfy the rule, and do not start a sentence with a lowercase one. Reword: "The `retryCount` resets on success." rather than "retryCount resets on success."
- **Tags:** `TODO:` and `FIXME:` keep their prefix, then follow the rule: `// TODO: Remove once the v1 endpoint is retired.` State the condition that resolves it.
- **Directives:** tool syntax is fixed and exempt. The reason after it is a sentence:

```ts
// eslint-disable-next-line no-console -- This is the CLI's only output channel.
console.log(report);
```

## Placement

Put the comment on its own line directly above the code it describes, at the same indentation. A trailing comment pushes the line past the print width, and the formatter then moves or re-wraps it away from what it described.

## Multi-line comments

Stack `//` lines and wrap at the project's print width (`printWidth` in the Prettier config; 80 when none is set). The whole comment is one piece of prose: a wrapped line continues the sentence, so it does not start with a capital or end with a period unless the sentence does.

```ts
// Retries stop after the third attempt because the payment provider treats a
// fourth identical request as a duplicate charge. The idempotency key expires
// after 24 hours, which is longer than any retry window used here.
const MAX_ATTEMPTS = 3;
```

Do not use `/* */` blocks for implementation notes. They cannot be nested, so they break when someone comments out the surrounding code.

## Comments in JSX

**Between children, a comment must be wrapped in `{/* */}`. A `//` line there is not a comment: it renders as visible text on the page.** Place it above the element it describes.

**Wrong** -- ships "// Skeleton keeps the layout stable." to the user:

```tsx
<Row>
    // Skeleton keeps the layout stable.
    {isLoading ? <Skeleton /> : <Balance value={account.balance} />}
</Row>
```

**Correct:**

```tsx
<Row>
    {/* Skeleton keeps the layout stable while the balance loads. */}
    {isLoading ? <Skeleton /> : <Balance value={account.balance} />}
</Row>
```

Inside an opening tag, between props, the braces are not needed and are a syntax error. Use a plain comment:

```tsx
<Input
    // Autofill is off because the browser offers the login password here.
    autoComplete="off"
    value={code}
/>
```

A JSX comment that needs more than one line stays in a single `{/* */}`, wrapped like any other. Prettier puts the braces on their own lines; leave them there:

```tsx
{
    /* The total aligns with the right edge of the title above. When the title
    is shorter, the gap keeps it 24px from the label. */
}
```

## Existing comments

When editing code for another reason:

- Update any comment whose code you changed. A comment that no longer matches the code is worse than none, because the reader trusts it.
- Leave untouched comments alone, including ones that break these rules. Restyling them buries the real change in diff noise. Fix them only when the user asks for a comment cleanup.
- Do not delete a comment because the code under it moved. Move it with the code.

When reviewing rather than writing, report a misleading or stale comment as its own finding. Roll all form violations (case, period, wrapping, block style) into a single finding with the locations listed, not one finding per comment.

## Gotchas

- A comment that narrates the edit ("now uses", "added", "fixed", "as requested", "new") describes the diff, not the code. Rewrite it as the standing reason or drop it.
- A "why" comment states only a reason found in the code or given by the user. Do not invent a plausible one, and do not reuse the wording of the examples in this file; if the reason is unknown, write no comment or ask.
- `//` between JSX children renders as text. Use `{/* */}`.
- `{/* */}` between JSX props is a syntax error. Use `//` or `/* */`.
- A wrapped `//` line that starts with a capital and ends with a period reads as a separate comment. Only sentence boundaries get them.
- Rewriting every comment in a file while fixing one function is out of scope unless asked.

Add an entry here whenever this skill produces a wrong or unwanted comment: what was written, and what it should have been.
