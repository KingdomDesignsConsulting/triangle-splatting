# Native Apple application integration · next after Phase B

Owner direction, December 14, 2026 Pacific. Schedule this phase immediately after the lead records completion of Phase B. It takes precedence over restarting the Phase A campaign. These are proposed deliverables and interface decisions for Triangle Splatting. No dependency on another project's implementation or repository is assumed.

## When to start

Keep real-time Metal rendering first. Record a Phase B closeout against the [active roadmap](../04-ADAPTIVE-PHASES-ROADMAP.md), including representative correctness, synchronized median and p95, sustained resource behavior, failure handling, fallback, rollback and independent verification. Identify precisely which source, SDK, binary, workloads and entry points are qualified. Resolve the public path's provenance and offline Metal requirements. Open numerical failures and missing release evidence stay visible. The 20, 30 and 60 renderer FPS targets are workload-specific. Account for each and distinguish attained, missed and still untested targets. A single benchmark does not close Phase B.

## Proposed delivery sequence

| Milestone | Deliverable | Acceptance evidence |
|---|---|---|
| Native boundary | Versioned engine interface with opaque handles, explicit lifetimes, capability and backend queries, typed errors and version negotiation. Evaluate a C ABI with a Swift package facade. | Swift consumer can create and release the engine, query capabilities, reject unsupported versions, exercise invalid inputs and recover after errors. No private Python types or compiler-specific C++ layout crosses the public boundary. |
| Scene documents | Versioned open, validate, save and reload operations. Separate a renderable scene from a complete resumable training checkpoint. | Round trips preserve camera convention, triangle order, appearance and metadata. Corrupt or unsupported data fails without losing the original. Interruption leaves a valid prior save. |
| Metal viewer | Native macOS window, Metal presentation, resize and interactive orbit, pan, zoom, focus and reset. Keep a headless engine for regression tests. | Match qualified reference views, camera transforms and orientation. Exercise resizing, display scaling, camera motion, unavailable device and backend fallback. Measure input-to-display latency, dropped frames, p95, resident memory and renderer-only time separately. |
| Training control | Swift-friendly asynchronous progress and state events. Expose start, pause, resume and cancel only through a separately qualified trainer. | Show iteration, elapsed time, loss and checkpoint status. Acknowledge pauses at safe boundaries. Test repeated requests, cancellation during saving, disk failure, application close, restart and exact restoration of model, optimizer, sampler and random state. Keep the UI responsive. |
| Live reconstruction preview | Publish completed snapshots with versioned ownership and bounded buffering. Coordinate preview and training GPU work. | No torn frames, stale handles, unbounded queue or preview-induced model mutation. Slow previews can drop stale updates. Compare throughput, time to quality and memory with preview enabled and disabled. |
| Integrated application | Join the native engine, viewer, document handling and supported controls in an opt-in macOS application. | Independently build and run from cleared sources. Open, navigate, save and reopen a scene. If supported, train, preview, pause and restore. Confirm accessibility, error recovery and rollback. Preserve the CLI and existing data compatibility. |

## First implementation decision after the gate

Check current repository assignments and the supported macOS, Xcode and Metal versions. Inventory reusable, cleared engine components. Record a narrow interface proposal and one new registered experiment for an end-to-end read-only viewer slice. Start with one known scene and a Swift consumer. Demonstrate one independently verifiable frame, then camera navigation and safe document handling. A missing trainer capability must be reported explicitly. Never simulate training progress or allow inference-only code to enter training.

The lead owns phase transition and scope. Assign separate engine, Swift/macOS, renderer and verification responsibilities as capacity permits. Use the project's existing isolation, resource, evidence and release rules. Keep unrelated workspaces, including Splat-Apple, separate.
