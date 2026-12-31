*English · [עברית](4-changing-a-skill.he.md)*

# 4 — Changing a skill: the right place, and a second reader

**Type:** an operating procedure. **Status:** in effect 2026-12-31.

A correction made while working on one product ends up as a line in a skill that every
product uses. Whoever writes it knows the case and sees one skill; what goes wrong is
elsewhere: the rule already exists in other words, belongs to another skill, contradicts a
third, or makes sense only to whoever was in the conversation. The scripts do not see any
of these. **Whoever makes the change is responsible for it, and a fresh reader checks it.**

[The third procedure](3-updates.md) comes after this one: what else to update once the
change itself is right.

## Before writing: where it goes

1. **A rule, or one case?** It is a rule when it would hold for the next product too. One
   case is fixed where it happened; a term goes to that product's glossary.
2. **Who owns the topic?** The table "Who owns what" in [SKILLS.md](../../SKILLS.md). The
   rule is written in the owner's file only. Another skill that needs it gets a pointer.
3. **Is it already there?** Search the owner's file and the whole of `plugins/` by meaning,
   not only by the words. A rule that exists is corrected or sharpened in place.
4. **Does anything say the opposite?** A skill, an orchestrator, a contract. One of the two
   is changed in the same piece of work, or the owner is asked which holds.
5. **Which step needs it?** It goes in the step where the reader will act on it, not at the
   end of the file. The story behind it goes to the skill's `LESSONS.md`.

## Writing it

- An instruction someone can carry out without having been in the conversation. "This
  app" and "as we saw" mean nothing there.
- As short as it can be. Every session that loads the skill reads it.
- A fact about a store, a system or a tool was checked, and carries its date.
- What the skill reads, writes, or stops for has changed: its Report and Boundaries, and
  the orchestrator's step, change with it.

## The second reader

A subagent with a fresh context reads the change. It gets the diff, this page and the
repo; it does not get the conversation or the reasons. It answers each question with the
place it looked, and changes nothing:

| Question | It fails when |
|---|---|
| **Correct** | a statement is false, or was not checked |
| **Place** | another skill owns the topic, or another step needs it |
| **Once** | the same rule or the same example is also written elsewhere |
| **No contradiction** | a skill, an orchestrator or a contract says otherwise |
| **The flow** | something a later step expects no longer arrives, or an owner's stop is gone |
| **Clear alone** | the line needs the conversation to be understood |
| **General** | it holds only for the product it came from, or names one |

Whoever made the change fixes what is found, or says why not. A disagreement about what
the rule should be is the owner's.

A typo, a broken link or a number needs no second reader; the commit says so.

## How a missed review is found

The commit that changes a skill ends with one of these lines:

```
Skill-review: passed
Skill-review: not needed — <why>
```

A change that was committed without one is reviewed later, and the commit that closes it
names it: `Skill-review: passed <hash>`. More than one hash can follow.

`python3 factory/what_to_update.py` lists each commit since the last release that changed
a skill and has no such line. With `--check` it fails, and that is step 0 of a release: a
change from any session can wait, but it is not published unread.

The line says that a review was made. It does not prove that it was a good one.
