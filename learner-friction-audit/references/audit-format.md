# audit.json

`scripts/build_audit.py` reads this file. Use plain text in every value, with no HTML or Markdown.

```json
{
  "title": "Welcome course walkthrough",
  "course": "Name of the course, or a fictional one",
  "learner": "Who they are, in one line",
  "goal": "What they should be able to do or leave with",
  "signal": "What would show, after launch, that it worked",
  "account": "The learner account and device to test from",
  "start": { "label": "Sign in", "context": "Why the walkthrough starts here" },
  "stops": [
    {
      "id": "quiz",
      "label": "Safety quiz",
      "kind": "gate",
      "question": "did i do enough to go on?",
      "rule": "4 of 5 correct opens the tools section",
      "below_label": "3/5: tools stay locked",
      "meets_label": "4/5: tools open",
      "checks": [
        {
          "do": "Submit the quiz with 3 of 5 correct.",
          "expect": "The tools section stays locked, and the page says how to try again.",
          "if_it_fails": "The learner skips practice they still need.",
          "stakes": "misleads",
          "side": "below",
          "first": true,
          "status": "not run"
        }
      ]
    }
  ],
  "end": { "label": "Ready for learners", "context": "What sign-off means here" },
  "assumptions": ["Things you decided without asking"],
  "not_covered": ["Things this audit leaves out"]
}
```

## Fields

- `stops`: one to seven, in the order a learner meets them. Each `id` is unique, in lowercase letters, numbers and hyphens.
- `kind`: `navigate`, `read`, `practice`, `reflect`, `gate`, `media` or `takeaway`.
- `rule`: required for a `gate`.
- `below_label` and `meets_label`: optional, for a `gate`. What each side gets, in a few words, for the fork on the map.
- `side`: required for each check on a `gate`, either `below` (the rule isn't met) or `meets`. A gate needs at least one of each.
- `stakes`: `stops`, `misleads` or `slows`.
- `first`: optional, `true` for the checks to run first. Five at most, not counting any that already have a result.
- `status`: `not run`, `pass` or `needs fix`.
- `tested_on` and `evidence`: required as soon as `status` is not `not run`. `tested_on` is a date such as `2027-01-15`. `evidence` is what the person saw, in their words.
- `owner`: optional, `course` (the default) or `platform`.
- `history`: optional list of earlier notes, oldest first. It can also hold an unclear note on a check that is still `not run`.
- `assumptions`: optional list. Anyone who only sees the plan needs to know what was assumed.
- `not_covered`: at least one item.

Any value can hold a `TODO:` when the answer isn't known yet, alone or after the part you do know. The plan lists every `TODO:` near the top, and the course can't read as ready while one is left.
