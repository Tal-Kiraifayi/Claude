<!-- Generated from standards/clean-code-foundation.md by scripts/sync-team-method.sh. Do not edit here. Relative links point to the standards repository on GitHub. -->

# Clean code foundation

The base layer under every other standard. The SOP, the agent lifecycle standard and every repository's own rules sit on top of this and must not contradict it. Read it before designing, writing or reviewing code, scripts, IaC, pipelines, skills, prompts, decision tables or agents. Version 0.3, 2026-12-26. Status: **scope, contested rules and TDD decided by the owner (see Decisions at the end); each principle is still open to the owner's review by ID.** Reply by ID (for example "G2: emphasize…") to confirm, emphasize or change one. The 23 patterns are covered in depth in `gof-patterns.md` (same folder).

Sources, by ID prefix:

| Prefix | Source |
|---|---|
| G | Gamma, Helm, Johnson, Vlissides, *Design Patterns* (1994), chapter 1 |
| C | Robert C. Martin, *Clean Code* (2008, first edition), by chapter |
| S | SOLID, from Martin's *Agile Software Development: Principles, Patterns, and Practices* (2002) and *Clean Architecture* (2017), part III |
| A | Martin, *Clean Architecture* (2017), parts IV to VI |
| C3, C4 exceptions | John Ousterhout, *A Philosophy of Software Design* (second edition, 2021); Martin and Ousterhout, "A Philosophy of Software Design vs Clean Code", discussion held September 2024 to February 2025, https://github.com/johnousterhout/aposd-vs-clean-code |
| P | Martin, *The Clean Coder* (2011), *Clean Agile* (2019), *Clean Craftsmanship* (2021) |

All principles are paraphrased, not quoted. Each entry gives: the principle, the mechanism (why it works), how it applies here, the check a reviewer runs, and how it is misused.

"Applies here" covers five kinds of work. **Code**: application code and libraries. **Scripts**: PowerShell, Bash, Python automation. **IaC**: Bicep, Terraform, ARM, pipelines. **Instructions**: skills, prompts, agent definitions. **Decisions**: decision tables, agent orchestration, tool contracts.

---

## Part 1. Gang of Four: design for change

The GoF book's first chapter is a set of principles; the 23 patterns are applications of them.

### G1. Program to an interface, not an implementation
- **Principle:** Clients depend on the abstract interface of what they use, never on the concrete class behind it.
- **Mechanism:** Clients stay unaware of which concrete type they hold, so implementations can be swapped, tested and extended without touching the client. Dependencies shrink to the contract.
- **Applies here:** Code: depend on interfaces and inject implementations. Scripts: functions take parameters with declared types and validated sets, not hard-coded paths or globals. IaC: modules expose typed parameters and outputs; callers never reach into a module's resources. Instructions: an agent depends on a tool's contract (an MCP tool schema), never on how the tool works. Decisions: every worker model is called through a fixed output schema, so any model that honours the schema can replace it.
- **Check:** Can the implementation be replaced (a new provider, a stub in a test, a cheaper model) without editing the caller? If not, the caller depends on an implementation.
- **Misuse:** An interface for every class with one implementation and no foreseeable variation. That is ceremony; see G3 for when to abstract.

### G2. Favor object composition over class inheritance
- **Principle:** Build behaviour by assembling objects that delegate to each other, rather than by subclassing.
- **Mechanism:** Inheritance is white-box reuse: subclasses see parent internals, so a parent change breaks children, and the structure is fixed at compile time. Composition is black-box reuse through interfaces and can be rearranged at run time. Delegation gives inheritance's reuse with composition's flexibility.
- **Applies here:** Code: small collaborating objects over deep hierarchies. Scripts: compose small functions in a pipeline rather than one script that grows flags. IaC: compose modules; avoid module wrappers that re-expose every parameter of the module beneath. Instructions: compose small skills; never build a "base prompt" that every agent copies and then patches. Decisions: an orchestration is a composition of single-purpose agents, each replaceable.
- **Check:** Is any hierarchy more than two levels deep, or any "base" being copied and patched? Then compose instead.
- **Misuse:** Composition everywhere, even for true "is-a" relationships with a stable parent; that scatters one concept across many objects.

### G3. Encapsulate the concept that varies
- **Principle:** Find what is likely to change and put it behind its own abstraction, so the change stays local.
- **Mechanism:** Change is the main cost in software. Isolating each axis of variation means one change touches one place.
- **Applies here:** Code: strategies, factories and adapters wrap the varying part. Scripts and IaC: environment-specific values live in parameter files, not in logic. Instructions: model choice, thresholds and limits live in settings, not in prompt text. Decisions: rules that change often live in tier 1 tables; the engine that evaluates them does not change.
- **Check:** For each likely change (new provider, new environment, new rule, new model), how many files change? More than one place for one reason is a smell.
- **Misuse:** Abstracting speculative variation that never comes. Wait for the second real case (the rule of three), unless the variation is already in the requirements.

### G4. Design for change: the eight causes of redesign
- **Principle:** GoF lists eight common causes of redesign and the patterns that prevent each. Use the list as a review checklist.
- **The causes, with GoF's remedies:**

| Cause | Example here | Patterns GoF names |
|---|---|---|
| Creating an object by naming its class directly | A script that news up a specific API client | Abstract Factory, Factory Method, Prototype |
| Depending on specific operations | Hard-coded request handling | Chain of Responsibility, Command |
| Depending on a hardware or software platform | Code that calls Paper or one AI provider directly | Abstract Factory, Bridge |
| Depending on how an object is represented | Callers that parse another module's internals | Abstract Factory, Bridge, Memento, Proxy |
| Algorithmic dependencies | Callers that assume a particular algorithm | Builder, Iterator, Strategy, Template Method, Visitor |
| Tight coupling | Components that cannot be tested or deployed alone | Abstract Factory, Bridge, Chain of Responsibility, Command, Facade, Mediator, Observer |
| Extending behaviour only by subclassing | Copy-and-patch prompts or modules | Bridge, Chain of Responsibility, Composite, Decorator, Observer, Strategy |
| Being unable to change a class | Third-party SDKs and vendor APIs | Adapter, Decorator, Visitor |

- **Check:** In design review, walk the eight rows and name the answer for each one that applies.
- **Misuse:** Applying a pattern because a row matches without a real change pressure. Patterns have costs, listed in each one's Consequences section.

### G5. Patterns are documented in a fixed form
- **Principle:** A pattern is a name, a problem, a solution and its consequences, written in a fixed template: name and classification, intent, also known as, motivation, applicability, structure, participants, collaborations, consequences, implementation, sample code, known uses, related patterns. Patterns are classified by purpose (creational, structural, behavioural) and scope (class or object).
- **Mechanism:** A shared name compresses a whole design into one word, and the consequences section makes the trade-offs explicit before anyone commits to them.
- **Applies here:** Every reusable solution we document (runbooks included) states intent, applicability, consequences and related patterns. A deviation under comply or explain names the pattern it departs from.
- **Check:** Does the design name its patterns, and does it state their consequences for this case?
- **Misuse:** Name-dropping patterns without the consequences.

---

## Part 2. Clean Code

### C1. Clean code is readable, focused and cared for (chapter 1)
- **Principle:** Code is read far more than it is written; clean code reads like well-written prose, does one thing well, and shows that someone cared. The Boy Scout Rule: leave the code a little cleaner than you found it.
- **Mechanism:** Mess compounds. Each change made in a mess makes the next change slower, until the team asks for a rewrite, which repeats the mess. Small continuous cleaning prevents the rewrite.
- **Applies here:** All five kinds of work. Each change also cleans the code it touches, inside the change's scope.
- **Check:** Is the touched code cleaner after the change than before?
- **Misuse:** "Cleaning" unrelated code in the same change, which hides the real change from review. Clean the code you touch; file the rest.

### C2. Meaningful names (chapter 2)
- **Principle:** Names reveal intent, avoid disinformation, make meaningful distinctions, are pronounceable and searchable, avoid encodings, use one word per concept, and come from the solution domain or the problem domain.
- **Mechanism:** A good name removes the need to read the body or a comment.
- **Applies here:** Scripts: PowerShell approved verbs with a precise noun. IaC: resource and parameter names that say purpose, following the CAF naming convention where it applies. Instructions: skill and agent names say what they do. Decisions: rule and event names use the domain's own terms, which ties into comply or explain.
- **Check:** Can a reader tell what the thing does from its name alone? Is the same concept named the same way everywhere?
- **Misuse:** Long names that restate the type or the context the reader already has.

### C3. Functions: small, one thing, one level of abstraction (chapter 3)
- **Principle:** Functions are small. Each does one thing, at one level of abstraction, and reads top-down like a story (the stepdown rule). Prefer few arguments (none, one or two; three needs justification), no flag arguments, no output arguments. No hidden side effects. Separate commands (do something) from queries (answer something). Prefer exceptions to error codes. Don't repeat yourself.
- **Mechanism:** Small single-purpose functions can be named precisely, tested alone and reused. Mixing levels of abstraction forces the reader to switch context. Flag arguments announce that the function does two things.
- **Applies here:** Scripts: one function per verb; a switch parameter that changes what a function does is a flag argument and means two functions. IaC: one module per purpose. Instructions: one skill per job; a prompt with "if mode is X do this, otherwise that" is a flag argument. Decisions: tools separate reads from actions (MCP tool annotations such as read-only and destructive hints express this).
- **Check:** Can the function's purpose be said in one sentence without "and"? Does any parameter switch behaviour? Does a query change state?
- **Misuse:** Splitting until logic is scattered across many tiny functions that are only called once and hide the flow.
- **Named exception (decided):** a **deep module** (John Ousterhout, *A Philosophy of Software Design*): a simple interface over a substantial implementation. It is an accepted Adapt when splitting further would scatter one idea across functions that are only ever called together. **Test:** an extraction is not worth making when, in Martin's words, "The implementation is not more deeply detailed than the interface" ([Martin and Ousterhout, published discussion](https://github.com/johnousterhout/aposd-vs-clean-code)); that is, the split would expose as much as it hides, and its parts are only ever called together. Both authors accept that test; they differ on how much weight to give decomposition against depth (Martin: "I'd rather err on the side of decomposition"), which is why Martin's rules stay the default. The reviewer records it by name ("C3 Adapt: deep module, because…"). The function still does one thing at one level of abstraction; only the size rule is relaxed, and the exception does not widen the One Thing Rule.

### C4. Comments (chapter 4)
- **Principle:** Comments do not make up for bad code. Explain in code first; comment only what code cannot say: intent, reasons, warnings, legal notices, public API documentation, and clearly owned TODOs. Delete commented-out code, journal comments and noise.
- **Mechanism:** Comments are not compiled or tested, so they drift from the code and then mislead.
- **Applies here:** Scripts: comment-based help for public functions; comments explain why, not what. IaC: descriptions on parameters. Instructions: a skill's description states when to use it; the body is the behaviour. Decisions: each rule records why it exists (its problem record), not what it does.
- **Check:** Does each comment say something the code cannot? Would renaming remove the need for it?
- **Misuse:** Treating "no comments" as a goal. Reasons and warnings are required.
- **Named exception (decided):** design-intent comments on a module's interface, in Ousterhout's sense (what the abstraction promises and what it hides), are welcome even where the code is clean. They describe the interface, not the implementation. **Agreed ground:** on a public or cross-team interface both authors want the comment, so it is expected there (Martin agrees "for public APIs"; Ousterhout: "If you choose not to write an interface comment … you leave the interface … undefined."; [published discussion](https://github.com/johnousterhout/aposd-vs-clean-code)). **Contested:** on an interface internal to a team Martin sees "little need to comment" it, and Ousterhout does not. This standard keeps the exception there too (ADR 0002), as welcome, not required. Implementation comments stay under the default rule above: only what the code cannot say, reasons and warnings included.

### C5. Formatting (chapter 5)
- **Principle:** Formatting is communication. The newspaper metaphor: the headline and summary at the top, detail lower down. Related code sits close together; the team agrees one set of rules and an automatic formatter applies them.
- **Applies here:** One formatter per language, run in CI (for example PSScriptAnalyzer, `terraform fmt`, `bicep format`, the language's standard formatter).
- **Check:** Does the formatter pass? Does each file read top-down?
- **Misuse:** Arguing about style in review instead of encoding it in the formatter.

### C6. Objects and data structures (chapter 6)
- **Principle:** Objects hide data and expose behaviour; data structures expose data and have no behaviour. Don't make hybrids. The Law of Demeter: a method talks only to its immediate collaborators, not to the collaborators' collaborators (no "train wrecks" of chained calls).
- **Mechanism:** Hybrids get the worst of both: hard to add behaviour and hard to add data. Long call chains couple a caller to the whole structure.
- **Applies here:** Code and scripts: pass plain data objects between steps; keep behaviour in functions. Decisions: snapshots and tool results are data structures with a schema; agents do not reach through one tool's output to call another system.
- **Check:** Any chain of three or more member accesses into foreign structure?
- **Misuse:** Applying Demeter to plain data, such as reading fields of a configuration object.

### C7. Error handling (chapter 7)
- **Principle:** Use exceptions rather than return codes. Write the try-catch-finally structure first. Give each error enough context to act on. Define exception classes by how callers handle them. Don't return null and don't pass null.
- **Mechanism:** Error handling mixed into logic hides the logic. Null forces every caller to check and someone eventually forgets.
- **Applies here:** Scripts: `$ErrorActionPreference = 'Stop'` or `-ErrorAction Stop`, then try/catch with context; no silently continuing errors. IaC: fail the deployment early with a validation step (what-if or plan) rather than half-deploy. Instructions and decisions: a tool returns a typed error with a reason and a remedy, never an empty result that looks like success; agents surface errors instead of hiding them.
- **Check:** Can any failure pass silently? Does every error message say what failed, where and what to do?
- **Misuse:** Catching everything and logging it, which turns a failure into silent wrong behaviour.

### C8. Boundaries (chapter 8)
- **Principle:** Keep third-party code at the edge, behind your own interface. Learn a third-party API by writing learning tests, which then also catch breaking changes when it upgrades.
- **Mechanism:** Vendors change on their schedule, not yours. A wrapper limits the blast radius to one place.
- **Applies here:** Code: adapters around SDKs and platform APIs (the Paper and NeoForge adapters are this). Scripts: wrap vendor modules you depend on. Instructions and decisions: wrap each AI provider behind one adapter; a learning test suite runs against each provider and model version.
- **Check:** Is any vendor type visible outside its adapter? Is there a test that fails when the vendor changes behaviour?
- **Misuse:** Wrapping stable standard libraries for no reason.

### C9. Unit tests (chapter 9)
- **Principle:** The three laws of TDD: write a failing test before production code; write only enough test to fail; write only enough code to pass. Test code is held to the same standard as production code. One concept per test. Tests are FIRST: fast, independent, repeatable, self-validating, timely.
- **Mechanism:** Tests are what make change safe. Dirty tests get abandoned, and then the code cannot be changed safely either.
- **Applies here:** Code: TDD. Scripts: Pester tests. IaC: validation, what-if or plan checks, and policy tests. Instructions: an evaluation set is the test suite for a skill or prompt, scored with a rubric (non-deterministic output cannot be self-validating by exact match, which is an Adapt of FIRST). Decisions: one test per decision-table row plus the no-match case.
- **Check:** Did the test exist and fail before the code? Do tests run fast and alone?
- **Misuse:** Tests written after the fact that only confirm what the code already does.
- **Scope (decided):** the three laws apply to **logic**: application code, scripts that contain logic, and decision-table rules. **IaC** is tested validation-first: what-if or plan output reviewed, then policy tests, then a deployment test in a non-production environment. **Skills and prompts** get their evaluation set written before the skill, with acceptance thresholds, which is the evaluation equivalent of test-first.

### C10. Classes (chapter 10)
- **Principle:** Classes are small, measured in responsibilities, not lines. High cohesion: methods use most of the class's fields. Organize for change: adding behaviour should mean adding a class, not editing one (the open-closed principle in practice).
- **Applies here:** Modules, script modules, IaC modules and skills: one responsibility each. If a module's description needs "and", split it.
- **Check:** Can the module's responsibility be stated in about 25 words without "and", "or", "but"?
- **Misuse:** Splitting cohesive behaviour into many classes that always change together.

### C11. Systems (chapter 11)
- **Principle:** Separate constructing a system from using it (dependency injection, factories, a main that wires everything). Grow systems incrementally. Use standards wisely, when they add demonstrable value. Prefer domain-specific languages where they make intent clear.
- **Mechanism:** If construction is mixed into use, nothing can be tested or swapped. Standards save time only when they fit, which is the same balance as comply or explain.
- **Applies here:** Code and scripts: configuration and wiring in one entry point. IaC: environments compose modules in one place. Decisions: decision tables are a small domain-specific language for policy.
- **Check:** Is wiring in one place? Does each adopted standard show its value?

### C12. Emergence: Kent Beck's four rules of simple design (chapter 12)
- **Principle:** In priority order, a design is simple when it: (1) runs all the tests, (2) has no duplication, (3) expresses the programmer's intent, (4) minimizes the number of classes and methods.
- **Mechanism:** Testability drives good structure; removing duplication and clarifying intent through refactoring makes good design emerge.
- **Applies here:** The tie-breaker for every design argument, in this order.
- **Check:** Apply the four rules in order before merging.
- **Misuse:** Using rule 4 to justify cramming, which breaks rule 3.

### C13. Concurrency (chapter 13)
- **Principle:** Keep concurrency code separate from other code. Limit shared data; prefer copies and independent workers. Know the execution models (producer-consumer, readers-writers). Test with more threads than processors and under varied timing.
- **Applies here:** Parallel agents and parallel pipeline jobs: no shared mutable state between concurrent agents (the Azure orchestration guide lists the same antipattern); each worker gets its own inputs and returns results to the orchestrator.
- **Check:** Is any mutable state shared between parallel workers?

### C14. Successive refinement (chapter 14)
- **Principle:** Clean code is written by writing it dirty and then cleaning it, in small steps, with tests passing after every step.
- **Applies here:** Never "it works, ship it." Every change ends with a cleanup pass under green tests. This is kaizen at the scale of one change.
- **Check:** Was the code refactored after it worked, before it merged?

### C15. Smells and heuristics (chapter 17)
- **Principle:** A catalogue of smells in groups: comments, environment, functions, general, names, tests (plus language-specific ones). For example: a build that takes more than one step, tests that take more than one step to run, dead functions, duplication, code at the wrong level of abstraction, feature envy, magic numbers, hidden temporal coupling, insufficient tests, skipped tests.
- **Applies here:** The review checklist. Two environment smells apply directly to every repository: building must be one command, and running all tests must be one command.
- **Check:** Run the chapter 17 list in review; cite smells by name.

---

## Part 3. SOLID

### S1. Single Responsibility Principle
- **Principle:** In *Clean Architecture*'s wording, a module is responsible to one actor only: one group of people who would ask for it to change.
- **Mechanism:** If two actors share a module, a change for one breaks the other.
- **Applies here:** A script, module, skill or agent serves one owner's needs. An agent shared by two teams with different change requests is split, or each team gets its own skill on a shared tool.
- **Check:** Who asks for this to change? If more than one actor, split.

### S2. Open-Closed Principle
- **Principle:** Open for extension, closed for modification (Bertrand Meyer, 1988; Martin's formulation uses abstraction and polymorphism).
- **Applies here:** New behaviour arrives as a new strategy, a new module, a new skill or a new decision-table row, without editing the existing engine. Shift-left curation depends on this: adding a rule must not touch the rule engine.
- **Check:** Did adding this feature require editing code that already worked?

### S3. Liskov Substitution Principle
- **Principle:** A subtype must be usable anywhere its base type is expected, without the caller noticing (Barbara Liskov, 1987).
- **Applies here:** Any worker model, provider adapter or platform adapter is a subtype of its contract. **The evaluation set is the substitution test:** a cheaper model may replace a worker only if it passes the same evaluation. Paper and NeoForge adapters pass the same checks (this is the Hallonia rule "a feature is done when it works on both platforms").
- **Check:** Does the replacement pass the original's full test or evaluation suite unchanged?

### S4. Interface Segregation Principle
- **Principle:** Clients should not depend on methods they do not use; prefer several narrow interfaces to one wide one.
- **Applies here:** Each agent gets only the tools its job needs (this is also least privilege). Each script module exports only what callers use. IaC modules expose only the parameters callers set.
- **Check:** Does any client receive capabilities it never calls?

### S5. Dependency Inversion Principle
- **Principle:** High-level policy does not depend on low-level detail; both depend on abstractions, and the abstractions belong to the policy side.
- **Applies here:** Decision tables and orchestration (policy) depend on tool contracts and model schemas they define; providers, platforms and SDKs (detail) implement them. The core never imports a platform or provider package.
- **Check:** Does any import point from policy toward a vendor, platform or provider?

---

## Part 4. Clean Architecture

### A1. The dependency rule
- **Principle:** Source dependencies point only inward, toward policy. Entities at the centre, then use cases, then interface adapters, then frameworks and drivers at the edge. Nothing inner names anything outer.
- **Applies here:** Domain logic and decision tables at the centre; tools, adapters and agents around them; platforms, AI providers, clouds and UIs at the edge. The AI model is a detail at the edge, never the centre.
- **Check:** Draw the dependency arrows; any arrow pointing outward is a defect.

### A2. Component cohesion: REP, CCP, CRP
- **Principle:** Reuse/Release Equivalence: what is reused together is released together, with versions. Common Closure: things that change together for the same reason go in one component. Common Reuse: don't force users to depend on things they don't use.
- **Applies here:** Skills, modules and packages are versioned and released as units; things that always change together live together.

### A3. Component coupling: ADP, SDP, SAP
- **Principle:** Acyclic Dependencies: no cycles between components. Stable Dependencies: depend in the direction of stability. Stable Abstractions: the more stable a component, the more abstract it should be.
- **Applies here:** Tool contracts and schemas are stable and abstract; prompts, models and adapters are volatile and concrete, and depend on the contracts, never the reverse.

### A4. Humble Object
- **Principle:** Split behaviour that is hard to test (a UI, a database, an external system) into a humble part that does as little as possible and a testable part that holds the logic.
- **Applies here:** **The model call is the humble object.** Keep it thin: build input, call the model, validate output against a schema. All logic that can be deterministic (routing, validation, rules, retries) sits outside it, where it can be unit tested.
- **Check:** How much logic lives inside the model call or the prompt that could be tested outside it?

---

## Part 5. Professional discipline

### P1. Professionalism (*The Clean Coder*)
- **Principle:** Professionals take responsibility for their work: they do no harm to function or structure, know their work works because they tested it, say no when something cannot be done well, commit only with precise language, and estimate honestly with ranges.
- **Applies here:** Agents included. An agent says no or escalates rather than faking done; reports test evidence, not "should work"; states estimates as ranges with confidence; never claims a verification it did not run.
- **Check:** Every "done" comes with evidence.

### P2. The disciplines (*Clean Craftsmanship*, *Clean Agile*)
- **Principle:** Five disciplines: test-driven development, refactoring, simple design, collaborative programming, acceptance tests. Small releases. Standards of productivity, quality and courage; and an ethical commitment to the people who depend on the software.
- **Applies here:** Every feature has acceptance tests written with it, including failure tests and human-judged tests where needed. Releases stay small. Collaborative programming includes pairing a person with an agent: the person reviews, the agent shows its evidence.
- **Check:** Acceptance tests exist before the feature is called done.

---

## Decisions (owner, 2026-12-04)

| Question | Decision |
|---|---|
| Scope | Both: the GoF *Design Patterns* principles (Part 1) and Martin's whole Clean series with SOLID (Parts 2 to 5). |
| Contested Clean Code rules (function size, argument counts, comments) | Martin's rules are the default. Ousterhout's deep modules and design-intent comments are accepted as named Adapts, recorded in review (C3, C4). The deep-module test and the agreed and contested ground for interface comments are worded in C3 and C4 (ADR 0025). |
| TDD | Three laws for logic; validation-first for IaC; evaluation sets written first for skills and prompts (C9). |
| Next pass | All 23 GoF patterns in depth: `gof-patterns.md`. |

## Still open

- **Edition.** *Clean Code* has a second edition (2025). This foundation is based on the first edition (2008); the second edition's changes have not been reviewed against it.
