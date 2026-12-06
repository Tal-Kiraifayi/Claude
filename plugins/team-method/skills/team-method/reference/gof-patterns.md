<!-- Generated from standards/gof-patterns.md by scripts/sync-team-method.sh. Do not edit here. Relative links point to the standards repository on GitHub. -->

# The 23 Gang of Four patterns, applied

Companion to `clean-code-foundation.md` (Part 1, principles G1 to G5). Source: Gamma, Helm, Johnson, Vlissides, *Design Patterns* (1994), chapters 3 to 5. Intents are paraphrased, not quoted. Version 0.1, 2026-12-04. Status: **Proposed; review by pattern name** (for example "Decorator: emphasize…").

Each entry: **intent**, **use when**, **consequences** (gains and costs, from the book's Consequences sections), **in our work** across code, scripts and IaC, and agents and decisions, **misuse**, and **related** patterns. Where a mapping is an analogy rather than the pattern in its strict object-oriented form, it says so.

Classification (GoF): purpose is creational, structural or behavioural; scope is class (fixed at compile time through inheritance) or object (set up at run time through composition). Following G2, prefer the object-scope patterns.

| Purpose | Class scope | Object scope |
|---|---|---|
| Creational | Factory Method | Abstract Factory, Builder, Prototype, Singleton |
| Structural | Adapter (class form) | Adapter (object form), Bridge, Composite, Decorator, Facade, Flyweight, Proxy |
| Behavioural | Interpreter, Template Method | Chain of Responsibility, Command, Iterator, Mediator, Memento, Observer, State, Strategy, Visitor |

---

## Creational patterns

### Abstract Factory
- **Intent:** Provide one interface for creating families of related objects without naming their concrete classes.
- **Use when:** A system must work with one of several families of products, and the products in a family must be used together.
- **Consequences:** Isolates concrete classes; makes swapping a whole family a one-line change; keeps products consistent. Cost: adding a new kind of product means changing the factory interface and every factory.
- **In our work:** Code: one factory per platform (Paper, NeoForge) or per AI provider, producing the matching set of adapters. Scripts and IaC: one parameter file per environment that yields a consistent set of resources. Agents: a provider factory that returns a matching chat client, tool adapter and token counter, so a session never mixes providers.
- **Misuse:** A factory for a single family that will never have a second.
- **Related:** Factory Method (often implements it), Prototype, Singleton (a factory is often one per application).

### Builder
- **Intent:** Separate building a complex object from its representation, so one construction process can produce different representations.
- **Use when:** Construction has many steps or optional parts, and the steps should be independent of the final format.
- **Consequences:** Construction becomes step-by-step and readable; the internal representation can change. Cost: one more class per product.
- **In our work:** Code: a snapshot builder that assembles what an agent sees for a decision (Hallonia's decision snapshot, `E-04`). Scripts: building a request body or report step by step. Agents: a context builder that adds only the parts a step needs and compacts the rest; the same steps can render to a prompt, a log record or a test fixture.
- **Misuse:** A builder for an object with two fields.
- **Related:** Abstract Factory (creates families at once; Builder builds one product in steps), Composite (often what a builder builds).

### Factory Method
- **Intent:** Define an interface for creating an object, but let subclasses decide which class to create.
- **Use when:** A class cannot know in advance which objects it must create.
- **Consequences:** Removes concrete class names from the creating code. Cost: subclassing just to change one product (class scope; see G2).
- **In our work:** Code: a base errand that asks for its tool through a factory method. Scripts: in PowerShell the usual form is a function that returns the right connector for a parameter; prefer that (object scope) to subclassing.
- **Misuse:** Subclass hierarchies created only to vary one product.
- **Related:** Abstract Factory, Template Method (factory methods are often called from template methods).

### Prototype
- **Intent:** Create new objects by copying a prototypical instance.
- **Use when:** Objects to create are set up at run time, or differ only in a few settings from a known configuration.
- **Consequences:** Adds and removes products at run time; reduces subclassing. Cost: every prototype must implement a correct copy, including deep copies of what it owns.
- **In our work:** Code: Hallonia's bot profiles: a profile is the prototype, each bot a copy (`P-01`). Scripts and IaC: golden images, template repositories and template specs: clone, then set the few differing values. Agents: an agent definition cloned per session with its own state.
- **Misuse:** Shallow copies that share mutable state between clones.
- **Related:** Abstract Factory (can store prototypes), Memento.

### Singleton
- **Intent:** Ensure a class has only one instance and give a global point of access to it.
- **Use when:** Exactly one instance must exist, and clients must reach it from a known place.
- **Consequences:** Controlled access to one instance. Cost: it is global state in disguise, hides dependencies, and resists testing.
- **In our work:** Avoid as a pattern; get the single instance by dependency injection with a single lifetime (C11) instead. Watch for accidental singletons: one shared, rate-limited model endpoint used by parallel agents becomes a bottleneck and a single point of failure (the Azure orchestration guide names this).
- **Misuse:** Using it as a global variable store.
- **Related:** Abstract Factory, Builder and Prototype can use it.

---

## Structural patterns

### Adapter
- **Intent:** Convert the interface of a class into the interface clients expect, so classes with incompatible interfaces can work together.
- **Use when:** You must use an existing class whose interface doesn't match, especially third-party code (C8).
- **Consequences:** Reuses existing code without changing it; the object form adapts a whole family of subclasses. Cost: one more indirection; two-way adapters get complex.
- **In our work:** Code: the Paper and NeoForge adapters under one core. Scripts: wrapper functions around vendor modules. Agents: an MCP server is an adapter from the tool protocol to one system's API; each AI provider sits behind one adapter.
- **Misuse:** Adapters stacked on adapters because nobody fixed the interface that owns the mismatch.
- **Related:** Bridge (designed up front; Adapter is retrofitted), Decorator (same interface, more behaviour), Proxy (same interface, controlled access), Facade (new, simpler interface).

### Bridge
- **Intent:** Decouple an abstraction from its implementation so the two can vary independently.
- **Use when:** Both the abstraction and the implementation need to be extended, and you want to avoid a class for every combination.
- **Consequences:** Abstraction and implementation evolve separately and can be swapped at run time. Cost: more design up front.
- **In our work:** Code: game behaviour (abstraction) over platform code (implementation): two axes, no class per combination. Agents: orchestration logic on one side and model providers on the other: any orchestration runs on any provider.
- **Misuse:** A bridge where only one side ever varies; then a plain interface (G1) is enough.
- **Related:** Abstract Factory (can create and configure a bridge), Adapter.

### Composite
- **Intent:** Compose objects into tree structures and let clients treat single objects and groups the same way.
- **Use when:** You have part-whole hierarchies and want clients to ignore the difference between a leaf and a group.
- **Consequences:** Simple clients; easy to add new kinds of part. Cost: hard to restrict what a group may contain.
- **In our work:** Scripts and IaC: Azure management groups, subscriptions and resource groups are a composite, and policy assigned at any level applies to everything below. Pipelines: stages of jobs of steps. Agents: a skill made of sub-skills; behaviour trees are composites of nodes.
- **Misuse:** Forcing unlike things into one tree so they can share an interface.
- **Related:** Decorator (often used together), Iterator and Visitor (walk composites), Chain of Responsibility (parent links).

### Decorator
- **Intent:** Attach extra responsibilities to an object dynamically by wrapping it in an object with the same interface; a flexible alternative to subclassing for adding behaviour.
- **Use when:** Responsibilities must be added or removed per object, in combinations, without changing the object.
- **Consequences:** More flexible than inheritance; responsibilities mix and match. Cost: many small objects; wrapped and unwrapped objects are not identical.
- **In our work:** Code and agents: wrap a tool or model client with logging, retry, rate limiting, content-safety checks or caching, each as its own wrapper (this is what agent framework middleware does). Scripts: PowerShell proxy functions add behaviour to a command without changing it.
- **Misuse:** Wrappers whose order matters but isn't documented (for example retry outside or inside the rate limiter).
- **Related:** Adapter, Composite, Strategy (changes the inside; Decorator changes the outside), Proxy.

### Facade
- **Intent:** Provide one simple interface to a set of interfaces in a subsystem.
- **Use when:** A subsystem is complex and most clients need only its common uses.
- **Consequences:** Fewer objects for clients to deal with; weaker coupling between clients and the subsystem. Cost: the facade becomes a dumping ground if not kept narrow (S4).
- **In our work:** Code: Hallonia's tool list (start, order, status, wait, stop) is a facade over the game (`T-01`). Scripts: one entry-point script per operation over many internal functions. Agents: a narrow tool set per agent over a broad system API.
- **Misuse:** A facade that re-exposes everything underneath.
- **Related:** Abstract Factory, Mediator (coordinates peers; a facade only simplifies access), Singleton.

### Flyweight
- **Intent:** Share fine-grained objects efficiently by separating shared (intrinsic) state from per-use (extrinsic) state.
- **Use when:** An application uses very many objects whose shared state can be pulled out.
- **Consequences:** Large memory savings. Cost: extrinsic state has to be passed in on each use.
- **In our work:** Code: vanilla Minecraft's block states are shared instances, a textbook flyweight. Agents (analogy): a long shared instruction prefix kept identical across calls, with only the per-request part varying, is what makes prompt caching effective.
- **Misuse:** Making shared state mutable.
- **Related:** Composite (leaves are often flyweights), State and Strategy (often flyweights).

### Proxy
- **Intent:** Provide a stand-in for another object to control access to it.
- **Use when:** You need a remote proxy (a local stand-in for something remote), a virtual proxy (create on demand), a protection proxy (check rights) or a smart reference (extra work on access).
- **Consequences:** Adds a level of indirection that can hide distance, defer cost or enforce access. Cost: latency and one more moving part.
- **In our work:** Code: Hallonia's local bridge is a remote proxy for the game server (`T-03`); the cloud version of the same idea is the Ambassador pattern. Agents: an AI gateway in front of models (rate limits, logging, routing) is a proxy. Scripts: cached clients that connect on first use.
- **Misuse:** A proxy that quietly changes behaviour, which makes it a Decorator nobody declared.
- **Related:** Adapter (different interface), Decorator (adds behaviour; Proxy controls access).

---

## Behavioural patterns

### Chain of Responsibility
- **Intent:** Pass a request along a chain of handlers until one handles it, so the sender doesn't need to know which one will.
- **Use when:** More than one object may handle a request and the handler should be chosen at run time.
- **Consequences:** Loose coupling; handlers can be added or reordered. Cost: a request might not be handled at all.
- **In our work:** Agents and decisions: **the tiered decision model is this pattern.** Tier 0 code, tier 1 rules, tier 2 worker, tier 3 planner, then the change authority: each handles what it can or passes it on. The book's stated cost is exactly why the SOP requires a functional escalation at the end: no request goes unhandled. Scripts: error handlers that try known fixes before escalating.
- **Misuse:** Long chains where nobody can tell which handler acted; log the handler.
- **Related:** Composite (a parent can be the successor), Command.

### Command
- **Intent:** Turn a request into an object, so requests can be passed around, queued, logged and undone.
- **Use when:** You need to queue, schedule, log, undo or replay operations.
- **Consequences:** Decouples the invoker from the receiver; commands compose into macros; new commands don't change existing classes. Cost: one class per command.
- **In our work:** Code: Hallonia's fixed order list (`E-01`): every order is a command object, logged, stamped and discardable when stale (`E-05`). Agents: each tool call is a command with a schema. Operations: runbook steps and change records are commands, auditable and reversible.
- **Misuse:** Commands that reach into global state instead of carrying what they need.
- **Related:** Composite (macro commands), Memento (state for undo), Prototype.

### Interpreter
- **Intent:** Define a grammar for a simple language and an interpreter for sentences in it.
- **Use when:** A simple language recurs and efficiency is not critical.
- **Consequences:** Easy to change and extend the grammar. Cost: complex grammars become hard to maintain; use a parser or an existing engine instead.
- **In our work:** Decisions: decision tables are a small language; evaluate them with an existing engine or a standard expression language (DMN's FEEL) before writing a home-made interpreter (comply or explain).
- **Misuse:** Inventing a configuration language where JSON, YAML or a standard already fits.
- **Related:** Composite (the syntax tree), Visitor (operations on the tree).

### Iterator
- **Intent:** Access the elements of a collection in order without exposing how it is stored.
- **Use when:** You want uniform traversal over different structures.
- **Consequences:** Several traversals can run at once; the collection's interface stays simple. Cost: concurrent modification has to be handled.
- **In our work:** Scripts and IaC: every paged cloud API (Azure list calls with continuation tokens) should be wrapped in one iterator, so no caller handles paging by hand. Agents: streamed results consumed in order.
- **Misuse:** Loading everything into memory because paging was inconvenient.
- **Related:** Composite, Factory Method, Memento.

### Mediator
- **Intent:** Define an object that coordinates how a set of objects interact, so they don't refer to each other directly.
- **Use when:** Many objects interact in complex ways and the direct links make them hard to reuse.
- **Consequences:** Removes many-to-many coupling; interaction logic lives in one place. Cost: the mediator can grow into a monolith.
- **In our work:** Agents: the orchestrator in a multi-agent system, or the manager in group chat orchestration: agents talk through it, not to each other. This is also why agents must not share mutable state (C13).
- **Misuse:** A mediator that does the agents' work instead of coordinating it.
- **Related:** Facade, Observer (often used for communication with the mediator).

### Memento
- **Intent:** Capture an object's internal state so it can be restored later, without breaking encapsulation.
- **Use when:** You need snapshots for undo, rollback or resume.
- **Consequences:** Preserves encapsulation. Cost: snapshots can be large; their lifetime needs managing.
- **In our work:** Agents: checkpoints that let an interrupted orchestration resume (the Azure orchestration guide's checkpoint advice). Code: Hallonia's errand pause and resume. Operations: pre-change backups and restore points.
- **Misuse:** Mementos that leak internal state to whoever stores them.
- **Related:** Command (undo), Iterator.

### Observer
- **Intent:** Define a one-to-many dependency so that when one object changes state, its dependents are notified.
- **Use when:** A change in one object must trigger others without coupling them to it.
- **Consequences:** Loose coupling and broadcast. Cost: unexpected update cascades; notification order is not guaranteed.
- **In our work:** Operations: monitoring alerts, event subscriptions and webhooks. Agents: event-driven triggers. Hallonia's wait-for-the-next-event call is the pull form: the agent asks to be told of the next event (long polling).
- **Misuse:** Chains of observers that update each other in a loop.
- **Related:** Mediator.

### State
- **Intent:** Let an object change its behaviour when its internal state changes, as if it changed class.
- **Use when:** Behaviour depends on state, and conditionals on state are spreading through the code.
- **Consequences:** State-specific behaviour is localized; transitions are explicit. Cost: more classes.
- **In our work:** Code: a bot's stance (follow, hold, errand). Operations: a circuit breaker's closed, open and half-open states; the incident lifecycle. Agents: an orchestration's phases, each with its own allowed actions.
- **Misuse:** State objects for two states that a boolean handles clearly.
- **Related:** Flyweight, Singleton, Strategy (chosen by the client; State changes itself).

### Strategy
- **Intent:** Define a family of interchangeable algorithms, encapsulate each one, and let the client pick.
- **Use when:** Several variants of an algorithm exist and should be swappable without conditionals.
- **Consequences:** Removes conditionals; variants are testable alone. Cost: clients must know the strategies exist.
- **In our work:** Code: Hallonia's `Errand` (gather, harvest, craft). Agents and decisions: which model handles a task is a strategy chosen by the task's complexity; tier 2 workers are interchangeable strategies, provided each passes the same evaluation (S3).
- **Misuse:** A strategy interface with one implementation and no second in sight.
- **Related:** Flyweight, State, Template Method (varies steps through inheritance; Strategy varies the whole algorithm through composition).

### Template Method
- **Intent:** Define the skeleton of an algorithm in one place and let subclasses fill in certain steps.
- **Use when:** The invariant parts of an algorithm should be written once and only specific steps vary.
- **Consequences:** A fundamental technique for code reuse; the "don't call us, we'll call you" inversion. Cost: class scope (inheritance), so prefer Strategy for whole-algorithm variation (G2).
- **In our work:** Pipelines (an analogy in configuration rather than classes): reusable pipeline templates fix the stages (build, test, scan, deploy) and let each repository fill in steps. Runbooks: a standard runbook skeleton with variable steps. Agents: a skill that fixes its procedure and leaves named steps to the caller.
- **Misuse:** Templates with so many hooks that the skeleton no longer constrains anything.
- **Related:** Factory Method, Strategy.

### Visitor
- **Intent:** Represent an operation to perform on the elements of a structure, so new operations can be added without changing the elements.
- **Use when:** The structure is stable but the operations on it keep growing.
- **Consequences:** New operations are easy; related behaviour is gathered in one visitor. Cost: adding a new element type means changing every visitor.
- **In our work:** Scripts: PowerShell's syntax tree has a visitor base class, and lint rules walk scripts this way. IaC (analogy): policy engines that evaluate every resource in a template are visitors over a stable structure.
- **Misuse:** Visitors over structures that change often.
- **Related:** Composite, Interpreter.

---

## How the patterns map to the causes of redesign (G4)

When a design review finds one of GoF's eight causes of redesign, start with these patterns:

| Cause of redesign | Start with |
|---|---|
| Naming concrete classes when creating objects | Abstract Factory, Factory Method, Prototype |
| Depending on specific operations | Chain of Responsibility, Command |
| Depending on a platform | Abstract Factory, Bridge |
| Depending on representations | Abstract Factory, Bridge, Memento, Proxy |
| Algorithmic dependencies | Builder, Iterator, Strategy, Template Method, Visitor |
| Tight coupling | Abstract Factory, Bridge, Chain of Responsibility, Command, Facade, Mediator, Observer |
| Extending by subclassing | Bridge, Chain of Responsibility, Composite, Decorator, Observer, Strategy |
| Unable to change a class | Adapter, Decorator, Visitor |
