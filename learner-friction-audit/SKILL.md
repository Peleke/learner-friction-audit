---
name: learner-friction-audit
description: Plans a pre-launch walkthrough of a course from the learner's side, the way an instructional designer would. Maps the path a learner takes, finds the points where they could get stuck (navigation, quiz gates, read-aloud and video, downloads, coming back later), writes checks a person can run from a learner account, and builds an interactive map plus a written test plan. Use when someone wants to QA, test, review or sign off a course, module, onboarding flow, workshop adaptation or LMS build before release, or asks where learners will get stuck. Do not use it for writing course content or for a formal WCAG conformance audit.
license: MIT
compatibility: Needs Python 3.8+ to build the map. No packages to install and no network access.
metadata:
  version: "0.1"
---

# Learner friction audit

A course can work in the editor and still lose a learner. This skill plans the walkthrough that catches it: one learner, one path, and every point where that person could get stuck.

You draft. The designer decides, and a person runs the checks. You cannot open their LMS from here, so you never know whether something passed.

## Ground rules

1. **Never report a result nobody gave you.** Every check starts as `not run`. Mark one `pass` or `needs fix` only when the user tells you what they saw, and record it in their words with the date. If they ask you to mark checks as passed without testing, say that you can't, and offer the checks worth running first instead (Step 4).
2. **Ask for the structure, not the content.** Module names, activity types, rules and links are enough. Don't ask for learner names, answers, scripts or quiz questions. If they paste any, leave them out of the files and say so.
3. **Mark what you don't know.** When a rule or an expected result is missing, write `TODO:` followed by the question. Common sense is enough for things any learner would expect, such as a button that works. It isn't enough where the designer had a choice, such as how many retakes are allowed or what gets saved. Those are a `TODO:`, even when stuck-points.md suggests an answer.
4. **Keep the learner in the sentence.** Write "the volunteer lands back on page 3", not "state persists".

## Step 1: Meet the learner

Look first at what the user already gave you. Then ask only for what is missing, in one message, five questions at most:

- Who is the learner, and what is going on around them when they open this?
- What should they be able to do, or leave with, at the end, and what would show that it worked?
- What is the path, in order? An outline or a list of modules is fine.
- Which rules change what a learner can see or open? (scores, dates, completion, payment)
- Can you test from a learner account, and on which device do learners use it?

If you can't tell who the learner is, or have no path at all, stop and ask, even if they told you not to, because every check depends on those two. If you have the parts of a path but not the order, propose an order. For anything else, carry on and mark it `TODO:`.

## Step 2: Walk the path

Write the path as three to seven stops, from signing in to finishing. Give each stop the question a learner would have there, such as "did it save my place?"

Then name what kind of moment each stop is, because that decides what to test:

| Kind | The learner is | So check that |
| --- | --- | --- |
| `navigate` | finding their way | they always know where they are and what comes next |
| `read` | taking in an explanation | they can tell why it matters to them, and every link and example works |
| `practice` | trying something | they can recover from a wrong turn and see why it was wrong |
| `reflect` | thinking about their own experience | it is optional, private, and never scored |
| `gate` | being let through or held back | both sides of the rule behave, and the held-back side says what to do |
| `media` | watching or listening | the order makes sense and they can stop it |
| `takeaway` | taking something with them | they can open it later, on the device they have |

**Checkpoint.** Show the user the learner, the goal and the stops in a few lines. Ask what is wrong or missing, and wait for the answer before you write checks. If they have told you not to stop for questions, list what you assumed under `assumptions` in the audit and carry on.

## Step 3: Find the stuck points

Read [references/stuck-points.md](references/stuck-points.md). It lists what tends to go wrong at each kind of stop. Use it to look, not as a list to copy: keep only what could happen to this learner on this path.

Aim for two or three checks at each stop and up to five at a gate. Fifteen in total is the limit that wins: cut the ones that only slow a learner down first. A plan nobody finishes protects no one.

Each kind of stop has an idea behind it, and the map shows it. If the user asks why a check matters, or wants a source, read [references/the-ideas.md](references/the-ideas.md). Don't cite anything that isn't there unless they give it to you.

## Step 4: Write the checks

Each check has four parts:

- **Do:** one thing to try, from a learner account.
- **Expect:** what the learner sees if it works. Someone else should be able to say yes or no.
- **If it fails:** what happens to the learner. If you can't name a consequence, cut the check.
- **Stakes:** `stops` (they can't continue), `misleads` (they continue with the wrong idea) or `slows` (they lose time or patience).

For a gate, test the score just below the line and the score on the line. Say in `below_label` and `meets_label` what each side gets, because some gates lock a lesson and others only give a badge. Check the menu and the page behind it, because a lesson can look locked and still open from a direct link. The tester copies that link from the editor first. Put the `below` checks first and use an account with no score yet, because one pass can open the lessons for good. Retakes come last among them, for the same reason.

Then mark up to five checks `"first": true`: the ones to run if there is only an hour. Choose what can stop or mislead a learner, and what changed most recently.

**Checkpoint.** Show the checks marked `stops` and every check on a gate, and ask whether the stakes look right. Wait for the answer before you build. The designer knows this learner and you don't. If they have told you not to stop, skip the question and say which stakes you were least sure about. If they reject a check, take it out.

## Step 5: Build the map and the plan

1. Write `audit.json`, following [references/audit-format.md](references/audit-format.md).
2. Run `python3 scripts/build_audit.py path/to/audit.json --out path/to/folder` from this skill's folder.
3. Fix whatever it refuses, and never by inventing a value. It refuses a result without evidence, a result on a check whose expected outcome is still a `TODO:`, and a gate tested on only one side.
4. Open `map.html` if you can, or ask the user to, and read it once as the learner's designer would.

It writes two files: `map.html`, an interactive map that opens in any browser, and `audit.md`, the same plan as text for a ticket, a repo or a screen reader.

## Step 6: Hand it over

Tell the user, in this order:

1. The answer to what they asked: where a learner is most likely to get stuck, or whether the course is ready. If they asked for something you didn't do, say so here and why.
2. The checks to run first, starting with one, and why that one.
3. What is still marked `TODO:`, and what you assumed.
4. What this audit does not cover. It is not a WCAG audit, and it does not replace watching a real learner use the course.

If they plan to launch with checks not run, say which ones and what could happen to a learner. The decision is theirs.

When they come back with results, update `audit.json`, choose again which checks come first, and rebuild. Then:

- If a result is unclear, ask one question before you record it. Until you know, leave the check at `not run` and put the note in its `history`.
- A fix that fails its retest goes back to `needs fix`. Add the new note and keep the earlier one.
- A problem gets `"owner": "platform"` only once someone has confirmed that the designer can't change it, in the settings or the platform's help pages. A hunch isn't enough: leave it with the course and add a `TODO:` to check. Platform problems are listed, and they don't hold up the launch.
- Call the course ready only when every check has been run, nothing the course owner can fix is still open and no `TODO:` is left.

## Before anything goes public

If the user wants to share the audit, ask whether the course belongs to an employer or a client and whether they have agreed. Offer to swap in a fictional name. Never create a repository, push or publish as part of this skill.
