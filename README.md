<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img src="assets/header-light.svg" width="100%" alt="Where would a learner get stuck? An AI skill for instructional designers.">
</picture>

A course can work in the editor and still lose a learner. This skill plans the walkthrough that catches it: one learner, one path, and every point where that person could get stuck.

It drafts the test plan and builds an interactive map. A person still runs the checks.

This is a starting point. [Make a copy](#make-it-yours), run it on your own course, and change what you disagree with.

<a href="examples/food-pantry-invented/audit.md"><img src="assets/map-example.png" width="100%" alt="A map of one volunteer's path through an onboarding course. The quiz stop is open: 3 out of 5 gets no badge yet, 4 out of 5 gets the shift badge. Every check says not run."></a>

<sub>The food pantry and its course are invented. The plan is drafted, and nobody has run its 15 checks.</sub>

## How it walks a course

| | The question | What the skill does with it |
| :-- | :-- | :-- |
| **01 Meet** | Who is this person, and what's going on around them? | Asks up to five questions, and won't start without a learner and a path |
| **02 Walk** | What would they wonder at each stop? | Writes the path as three to seven stops, each with a learner's question |
| **03 Look** | What kind of moment is this? | Looks for different problems in a quiz, a reflection, a video or a download |
| **04 Check** | What happens to them if this fails? | Writes one thing to try, what to expect and what it costs the learner |
| **05 Decide** | Which failures matter most here? | Shows the riskiest checks and asks the designer |
| **06 Test** | What did you actually see? | Records a result only with a date and a note |

The research behind each kind of stop, with full references, is in [the ideas](learner-friction-audit/references/the-ideas.md).

## What the AI does, and what you decide

| Claude drafts | You decide | The script refuses |
| :-- | :-- | :-- |
| The stops on the path | Who the learner is and what they need | A "pass" with no evidence |
| The checks and what to expect | Which failures matter most | A quiz rule tested on one side only |
| The map and the written plan | Whether the course is ready | "Ready" while a question is still open |

## Try it

**In Claude:** download this repository, compress the inner `learner-friction-audit` folder, then go to Customize > Skills > + > Create skill > Upload a skill. Code execution has to be on.

**In Claude Code:** copy the inner folder to `~/.claude/skills/`.

Then ask:

```text
Here's the outline of my course. Where would a learner get stuck?
```

```text
We launch on Friday. Plan the walkthrough, and tell me which checks to run first.
```

## Make it yours

1. Press **Use this template**, then **Create a new repository**. Give your copy its own name.
2. Write your first entry in [LOG.md](LOG.md): what you're making, and why.
3. Run the skill on a course you're allowed to show, and put the result in `examples/`.
4. Change a rule you disagree with, and say why in the commit message.
5. Answer the questions in [YOUR-README.md](YOUR-README.md), then use your answers to replace this page.

A template copy starts its own history, so the work you do there is yours to show. To send something back here, [use a fork](CONTRIBUTING.md).

## What it doesn't do

- It can't open your course. It plans the walkthrough, and you do the walking.
- It isn't a WCAG audit. It includes a short first look at access and says so.
- It doesn't replace watching a real learner.

## License

[MIT](LICENSE). Use it, change it and share it, and keep the license notice with it.

<sub>Drafted with Claude.</sub>
