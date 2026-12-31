# Changelog

All notable changes to this project are documented here.

## [Unreleased]

## [0.2.9] - Tests of the signature, rotation and shadow code

### Fixed

- The model-weights probe walks the directory in name order, so what it finds within its file limit no longer depends on the order in which the file system lists the names.

### Added

- A screenshot of the command line in the README, in the eight languages, from a real run with made-up sample data.

### Changed

- The README files in the eight languages state the current number of automated tests, 592.
- The name and e-mail of the author are now in the file headers.
- The lock of the shared tools records the current text of `tools/status_lights.py` and `tools/universal_readme_check.py`.

### Tests

- The failures, limits and hostile input of the pure Ed25519 code, the rotation and shadow configuration files, the shadow comparison and its log, the model-weights probe and the shadow, trajectory and token routes are covered with deterministic tests (78 new tests; branch coverage of the suite rises from 95 % to 97 %).

## [0.2.8] - Current shared tools and README, no scheduled workflows

- **The shared project tool is refreshed:** `doctor` counts a CHANGELOG note written right under the version heading, and the ecosystem release check reports a clear problem when `repositories` is not a list.
- **The README is regenerated from its source:** the iOS app is listed as SwiftUI in the related repositories, in the eight languages.

- **The shared tool lock no longer names the removed workflow:** `tools/shared_tools.lock.json` drops `dashboard-dispatch.yml`, which is not part of the repository any more.

- **No workflow runs on a timer any more:** the scheduled triggers (and the notice sent to the central dashboard, where there was one) are removed, so GitHub Actions only works on the software of this repository when it changes or when a person starts it.

## [0.2.7] - Hardening and fixes

- **The own token of the server no longer counts as a person:** a call the server signs in its own name (`hydra-umc-server`) could prepare and confirm a proposal. It is refused with `403`.

- **A web page can no longer use this service through the browser of its own machine:** with no token configured, a page opened on the same computer could point its domain at 127.0.0.1 (DNS rebinding) and read from and post to the API. While the service listens on loopback with no token, a request whose `Host` or `Origin` header does not name this machine now gets `421`; `HYDRA_UMC_VLA_ENGINE_ALLOWED_HOSTS` lists other names to accept (comma separated). A service with a token is not affected.

- **The API token alone can no longer confirm a proposal:** `prepare` and `confirm` now need the signed token of a person of HYDRA-UMC-SERVER, and with the confirmation on the engine does not start without `--identity-key-file`. `"require_identity": false` in the `confirmation` section restores the old behaviour, where whoever holds the API token confirms under any name.

- **A number too large for a float is refused instead of failing with an overflow:** every check of a finite number now goes through one helper, and a test keeps `math.isfinite` from being called anywhere else in the package.

- **The refusals of the confirmation proof, its key and token files and the question to the cognitive node are covered by tests:** malformed, forged, expired and misdirected proofs, keys and tokens that cannot be used, and a node that answers with an error, a redirect or something that is not an allow.

## [0.2.6] - A workspace name with a null byte is refused with 400

- **A workspace name with a null byte is refused with 400:** `GET /status?workspace=` raised an unhandled error in the handler and dropped the connection without an answer.
- **Token and password files saved with a byte order mark are read:** a file written by an editor of Windows as "UTF-8 with BOM" kept the mark in front of the secret, so the credential was refused or could not be sent in a header. The mark is dropped now; a file in another encoding (UTF-16) is refused with a clear message. The same holds for the identity key file of the server (shared module of the SDK).
- **A guard file in another encoding is a configuration error:** it ended the program with an unhandled error instead of saying that the file cannot be used.

- **A confirmation can be asked of the cognitive node:** with `serve --cognitive-node-url` (off by default) the approval of `confirm` is given only when HYDRA-UMC-COGNITIVE-NODE allows it. The question carries the robot as `subjectId`, the trajectory fingerprint as `actionId` and the `confirmationProof` when a proof key is set; any other answer, or no answer, withholds the approval.

## [0.2.5] - A shared proof and single use for confirmations, and a review queue that keeps what a person is reading

- **A confirmation can carry the shared proof:** `serve --confirmation-proof-key-file` adds `confirmationProof` (the `ConfirmationProof` of the SDK: the trajectory fingerprint, the robot, the operator, a time window, an identity for one use) to the answer of `confirm`. Off without the option; the approval itself is unchanged.
- **An approval of a proposal can be accepted once (`confirmation.single_use`, off):** with the setting on, each approval carries a random `approval_id` inside the signed message, and `verify_approval_once` with an `ApprovalLedger` refuses an approval that was already presented until the time it was valid for has passed (the ledger refuses new identities rather than forget one that is still valid). Approvals without the identity, from an engine with the setting off, are still accepted unless the layer that executes asks for the identity with `require_id`. Tests cover the repeat, an approval of another trajectory or robot, the expiry and the full ledger.

- **A proposal that a person is reviewing is not dropped to make room, and the full queue can refuse instead:** when `confirmation.max_pending` is reached, the oldest proposal whose token was not issued within `token_seconds` is dropped (never one being reviewed; if all are, the answer is 429), and the new option `confirmation.when_full` set to `refuse` answers 429 without dropping anything. The default `drop_oldest` keeps the earlier behaviour.

- **The folder that is checked for `?workspace=` is the folder that is used:** the request path is resolved once, tested against the workspace of the server and then used as resolved, so a link that changes between the check and the use cannot lead outside it.
- **With the identity of the server on, the confirmation of a proposal is made by the person who is signed in:** the operator of the steps prepare, confirm and reject is taken from the signed token, a body that names somebody else is refused with 403, and a body without a name uses the signed-in person. A test covers the three steps.

## [0.2.4]

- **The simulation bench no longer fails by chance:** the case that corrupts the last character of a confirmation token now always changes it (the signature ended in the same character one time in sixteen, which left the token valid).
- **The SDK pin and the shared tools are up to date:** the SDK dependency names the newest release tag, and the shared tools are the canonical copies again.
- **A simulation bench for the engine:** `tests/test_simulation_bench.py` runs the real tokens, trajectory, guard and confirmation against a simulated model (smooth, noisy, runaway, saturated, walking toward a person, out of range, not a number, the wrong length), a simulated cell (a work volume with a danger and a warning zone) and a simulated operator (confirming once, twice, late, as someone else or with the token of another proposal), and states what must hold for every proposal whatever the model does. The workflow "Simulation bench" runs it on every change and `docs/SIMULATION.md` describes it. The manifest now declares the evidence level `simulator`.
- **The coverage of the tests is measured on every change:** the workflow "Coverage floor" runs the whole suite under line and branch coverage and fails when it falls under 91 %.
- **The command line is tested in this process:** `tests/test_cli_inprocess.py` runs the tokens, the trajectory with and without a guard, the status and every option set of `serve` that stops the start, which the tests that start a process for each command could not be measured on.
- **The shared HTTP helpers, the identity of the server and the metrics text are tested at their edges:** `tests/test_http_common_edges.py`, `tests/test_server_identity_edges.py` and `tests/test_service_metrics_edges.py`.

- **README: the platform statement:** a note says that where the README speaks of the CM5 it means the pilot bench that runs today, and that the target platform of HYDRA-UMC, an NVIDIA Jetson Orin NX 16 GB, is a design that has not been built or tested.
- **The Hailo boundary is tested end to end against a stand-in `hailo_platform`:** `tests/test_hailo_runtime_fake_device.py` opens a virtual device, loads a model with one input and one output on the PCIe interface, hands the stream parameters of the group to the model and refuses any other number of streams. Simulator evidence only; the byte layout of the output of a real compiled model and a real Hailo-8 are still untried.

- Build version synchronized with `hydra-umc.project.json` and the repository-native version source.

## [0.2.3] - A trajectory proposal can be signed with Ed25519, so that whoever checks holds no secret: serve --proposal-signing ed25519 (the key file holds a 32-byte seed) adds signaturealg, keyid and a 128-character signature, and... (and 1 more changes)

- **A trajectory proposal can be signed with Ed25519, so that whoever checks holds no secret:** `serve --proposal-signing ed25519` (the key file holds a 32-byte seed) adds `signature_alg`, `key_id` and a 128-character `signature`, and `verify_proposal_ed25519()` checks it with the public key alone, from a file of public keys by id that the server reads too. It refuses the same things as the shared-key check and a key that is not listed; the algorithm is chosen by the checker, never by the proposal. A fixed vector is checked on both sides. 10 new tests (292 in all).

- **The build test of the repository compiles only on CI or when allowed:** for the stacks that compile (`rust`, `go`, `android`, `flutter`, `firmware-c`), `tools/build_test.py` prints `BUILD_TEST=SKIPPED` with exit status 2 on a plain PC, never a pass; `ALLOW_LOCAL_BUILD=1` allows it and a CI runner always may. The `python` and `node` stacks are not locked.

## [0.2.2] - With the identity of HYDRA-UMC-SERVER on, nothing is open: the health path of the service and GET /health ask for an identity too, and a token of the server whose expiry is not a finite number, or that was issued in the... (and 3 more changes)

- **With the identity of HYDRA-UMC-SERVER on, nothing is open:** the health path of the service and `GET /health` ask for an identity too, and a token of the server whose expiry is not a finite number, or that was issued in the future, is refused. `python -m hydra_umc_vla_engine.server_identity probe --port PORT --key-file FILE` is the probe of a container: it signs a short-lived token of its own with the key file. Without the switch nothing changes.

- **The identity of HYDRA-UMC-SERVER, off by default (`serve --identity-key-file FILE`, or `HYDRA_UMC_VLA_ENGINE_IDENTITY_KEY_FILE`):** the service verifies the signed token (HS256 JWT with `exp`, `username` and `role`) that the server issues at login and accepts it next to its own token. A viewer may read but not change, a request with no credential is refused even on loopback, and an address that is not loopback no longer needs a token of the service. The key is the signing key of the server, read from a file that only the group of the service may read, at least 32 characters; without the switch nothing changes. `server_identity.py` is the canonical copy of the SDK. 2 tests.

- **The check for model weights uses the probe the family shares:** `model_weights.py` (vendored byte for byte from the shared SDK, kept identical by its sync) replaces the walk that this engine and the cognitive node each had; the engine still accepts the compiled `.hef` model only. The same tests pass against the shared walk.

- **The kinematic check can ask a running PHYSICS-REPLICA instead of a child process:** the `kinematics` section takes `service_url` (empty, so off, by default), `service_token_env` (the name of the environment variable that holds the token, never the token) and `service_fallback` (true: the child process answers when the service cannot be used). The address must be plain, and one that is not on this machine needs a token variable; redirects are not followed and the answer is bounded in size. A goal the service does not reach is a verdict, a service that ran out of time is `unavailable`.

## [0.2.1] - The HTTP helpers are the ones shared with the other Python services, a kinematic check of a trajectory and a human confirmation of a proposal in two steps, both off by default, and GET /metrics

- **The HTTP helpers are the ones shared with the other Python services:** `http_common.py` is the canonical copy of HYDRA-UMC-SDK (kept identical by its sync script): the body of a request is read with the same limit and the same refusals (a `Content-Length` that is not a number or is negative, `NaN` and the infinities, a body that is not UTF-8), the answers carry their length, and the server is a `BoundedThreadingHTTPServer`: at most `--max-threads` requests (1 to 1024, 32 by default) are handled at the same time and one more is answered `503` with `Retry-After` at once instead of starting another thread.
- **Kinematic check of a trajectory before it is offered (off by default):** the `kinematics` section of `configs/vla-engine.json` (`enabled` false unless it says true) names the program of HYDRA-UMC-PHYSICS-REPLICA, the URDF, the joint that carries the tool, the joints to start from, where the poses of the model sit in the frame of the robot (`origin`), the tolerance, the longest turn of a joint between two poses and a time limit. Every pose of the trajectory is tried with the `ik` command (a child process, no shell, at most `max_waypoints` poses), each one starting from the joints that reached the one before; a pose that cannot be reached, or a joint that would turn more than `max_joint_step`, is a `422` with the reason and no proposal, and a check that cannot run (the program is missing, fails, answers nothing readable or takes too long) is a `503` unless `fail_closed` is false, in which case the proposal carries the report. What it checks is the position of the tool: neither the orientation nor the collisions of the arm are checked here. Tested with a stand-in program; not tried with the real program and a real URDF.
- **Human confirmation of a proposal in two steps (off by default):** the `confirmation` section of the same file (`enabled` false unless it says true; it needs `--proposal-key-file` and `--robot-id`) makes every proposal wait for a person. `GET /confirmations/pending` lists the proposals with a summary computed from the poses (steps, length of the path, longest step, final pose, changes of the gripper, what the guard and the kinematic check said); `POST /confirmations/<id>/prepare` with the operator answers the summary and a `confirmationToken`, an HMAC-SHA256 under the installation key bound to the proposal, the operator and a nonce; `POST /confirmations/<id>/confirm` with the operator and the token answers a signed approval (fingerprint, robot, operator and a window of `approval_validity_ms`) that the layer that executes checks with `verify_approval`. The token is accepted once, for the operator that prepared it, and expires after `token_seconds`; a proposal not confirmed within `ttl_seconds` is forgotten; `POST /confirmations/<id>/reject` throws it away. The engine does not authenticate people: the operator is named by the caller that holds the bearer token. The relay in the server and the screens of the Watch and of the Android app are not part of this change.
- **`GET /metrics` in the text format of Prometheus:** the version, the uptime, the responses by class of status (2xx to 5xx) and the health, the aggregate of the checks of the service; only numbers about the service, never a path, an address, a token or a body. Behind the bearer token when the service has one. The code is the canonical `service_metrics.py` of HYDRA-UMC-SDK, copied byte for byte. 4 tests against a real server.

## [0.2.0] - Consistent predictions, a shadow mode, a confidence filter, rotation deltas composed as quaternions and property tests

- **Consistent predictions:** with `consistency.predictions` N above 1 in `configs/vla-engine.json` (1 is off, the default), `POST /trajectory/integrate` needs `alternatives`, N-1 further action sequences as long as `actions`, and offers no trajectory (HTTP 422, with the indices of the steps) when any value of an alternative differs from `actions` by more than `consistency.tolerance` (`linear` in metres, `rotation` in radians, `gripper`); a request without the alternatives is refused (HTTP 400) rather than let through.

- **Shadow mode:** with `shadow.enabled` true in `configs/vla-engine.json` (off by default; the route answers 404 while off), `POST /shadow/compare` takes the actions the model proposes and those the operator gave and answers the difference per step and its mean and maximum for the linear, rotation and gripper values; `shadow.log_file` appends one summary line per comparison for offline judging of a model. It moves nothing and authorizes nothing.

- **Confidence filter:** with `confidence.minimum` above 0 in `configs/vla-engine.json` (0 is off, the default), `POST /trajectory/integrate` needs one `confidences` value per action and offers no trajectory (HTTP 422, with the indices of the doubtful actions) when any is below the minimum; a request without the values is refused (HTTP 400) rather than let through.

- **Rotation deltas are composed as rotations (quaternions):** the three rotation values of an action (`droll`, `dpitch`, `dyaw`) are now a rotation vector (axis times angle, radians) that turns the tool exactly, instead of being added to the roll, pitch and yaw; the order of turns counts and the result is right for large angles and near pitch 90 degrees. A pose keeps its orientation as a unit quaternion (`Pose.orientation`; the angles are derived from it), and the guard cuts a turn that is too long as a rotation about the same axis. `configs/vla-engine.json` (`--config FILE` on `trajectory integrate` and `serve`, or `HYDRA_UMC_VLA_ENGINE_CONFIG`) sets `rotation.frame` (`base` or `tool`, the frame the model was trained with) and `rotation.integration` (`quaternion`, or the earlier addition of angles, `euler`, obsolete).

- **Property tests with hypothesis:** `tests/test_properties.py` checks that every token is a valid bin, that decoding an encoding is within half a bin, that a decoded token encodes back to itself, that encoding keeps the order of two values, that a value that is not finite is refused, and that a trajectory has one pose per action with wrapped angles. hypothesis is only a development dependency (the `dev` extra); the tests are skipped where it is not installed.

## [0.1.9] - Trajectory proposals signed with an expiry, a robot, the model and the instruction, and the universal README

- **A signed proposal can also bind the model and the instruction:** `serve --model-version V` and an `instruction_sha256` in the request of `POST /trajectory/integrate` are signed into the proposal (the signed message is now `v2`), and `verify_proposal()` can require them. 5 new tests (155 in all).

- **Trajectory proposals can be signed, with an expiry and a robot:** `serve --proposal-key-file FILE --robot-id ROBOT` (off by default) adds `robot_id`, `issued_at_ms`, `expires_at_ms` and an HMAC-SHA256 `signature` over the fingerprint, the robot and the time window to the proposal that `POST /trajectory/integrate` returns (60 seconds by default, 600 at most). `verify_proposal()` refuses an altered, expired, future-dated or other-robot proposal. A proposal is still never an order. Without the switch the answer is unchanged.

- **The notes of the project manifest no longer carry a hand-written test count:** the counts went out of date at every change; the number of tests is stated by the README, which is checked against the code.
- **README in the universal layout:** the README and its seven translations follow the layout that the four families share (22 sections in a fixed order), with an architecture picture and a repository-structure picture drawn from `docs/architecture.json` and `docs/structure.json`; the CI validator checks both pictures and the file tree.

- **The layout of the README is checked in the CI:** the validator runs `tools/universal_readme_check.py` and lists, as a warning, what differs from the universal layout of the README.

## [0.1.8] - A trajectory guard and optional Bearer token for the HTTP API

- **A trajectory guard** (`guard.py`): the trajectory a model proposes is checked against a work volume, a longest linear and angular step, a limit on how much a step differs from the one before, the range of the gripper and the zones of HYDRA-UMC-SAFETY-ZONES in their own JSON (a move that enters or crosses a `danger` zone rejects it; a step in a `warning` zone is held to a fraction). Outcomes `ok`, `clamped` (cut back and re-integrated from the cut, so it stays continuous) and `rejected` (no poses; HTTP 422). `serve --guard-file` / `HYDRA_UMC_VLA_GUARD_FILE` turns it on for `POST /trajectory/integrate`, whose answer now carries a `guard` section (`not_configured` when there is none); `--require-guard` offers no trajectory without a guard; `trajectory integrate --guard-file` does the same on the command line. The READMEs now mark the camera-frame and SEMANTIC-PLANNER flows as planned: nothing feeds the engine frames today and nothing but the generic proxy of the server reads its output. Tested with synthetic trajectories.
- **Optional Bearer token for the HTTP API.** `serve --token-file FILE` (or `HYDRA_UMC_VLA_ENGINE_TOKEN`, at least 16 characters) makes every request carry `Authorization: Bearer <token>` (constant-time comparison); only `GET /health`, the health path of the manifest, stays open. On loopback no token is needed; any other address is refused at start without one.
- The manifest declares the health path of the service (`service.health_path: /health`), so the ecosystem status and the service registry of the SDK can probe it over HTTP and not only by its port.
- Building no longer changes the version; raising it is the explicit `bump` command (`python tools/hydra_project_tool.py bump`). The build scripts only report the version they built, and CI fails if a build script runs a bump.
- The build and run scripts use the Python of the `.venv` directly instead of an activate script, and create the venv with the `py` launcher when there is one; CI fails if a script activates a venv.
- The banner follows the animated style of the ecosystem banners, with the name, the kind and the technologies of the project.
- Added `tools/hydra_project_tool.py`: the same `validate`, `test`, `version`, `status` and `bump` commands in every repository. The checks run with `HYDRA_UMC_CI=1` and fail if the version changes; only `bump` changes it.

## [0.1.7]

- Maturity is functional: nothing here has been verified on real hardware yet.
- The READMEs say, in the eight languages, what is planned and what has only been tested against fakes, emulators or fixtures, and carry a short safety and security status note.

## [0.1.6] - Model output limited to the action space, zero token without drift, hardened service

- **Model output is checked against the action space:** `integrate_trajectory` only used the length of the action space, so a delta of 10 m or a gripper value of 7 was integrated into a trajectory with a fingerprint. Every delta must now be inside the action-space bounds (0.05 m, 0.1 rad per step, gripper within 0 to 1) and a sequence may have at most 1000 steps; otherwise the API and the CLI answer with an error.
- **"No movement" no longer drifts:** with an even vocabulary the zero token decoded to a small positive value, accumulating about 0.2 m per axis over 1000 still predictions. The symmetric axes now decode it to exactly 0.0 (`snap_zero`, on by default).
- **HTTP hardening:** the handler drops connections that stay silent (15 s), oversized bodies are discarded in 64 KiB pieces instead of one buffer of up to 16 MiB, `?workspace=` must stay inside the workspace the server was started with, and the numeric fields of `/tokens/encode`, `/tokens/decode` and `/trajectory/integrate` reject booleans, strings and non-integer tokens or vocabulary sizes. `GET /health` is new.
- **Hardware probes work under systemd:** the unit used `PrivateDevices=true`, which hides `/dev/hailo0`; it now keeps the real `/dev` with `DevicePolicy=closed` and the accelerator allowed.
- **Container workspace and model check:** the image reads `HYDRA_UMC_WORKSPACE`, and "model weights present" now needs a non-empty `.hef` file (symlinks are not followed) instead of any file such as a `.gitkeep`.
- **Corrupt Hailo output:** NaN, infinite or out-of-range tokens and confidence values raise `TokenizationError` instead of a bare `ValueError` or a giant integer.
- **Tests and docs:** `assert False` in the API tests is replaced by `pytest.raises`, the CLI reference shows the real `-h` output (including `status` and `serve`), the README (all languages) lists the known limits (98 tests).

## [0.1.5] - A NaN model output is refused instead of becoming the maximum movement

- `encode_action` rejects NaN and infinity: clamping a NaN picked the upper bound, so a model that produced NaN was encoded as token 255 on all 7 axes, which decodes to +0.0498 m on dx/dy/dz, +0.0996 rad on the rotations and a gripper at 0.998 - the maximum movement.
- A `vocab_size` outside 2-65536 (0, negative, a boolean, a float) is refused by `encode_action` and `decode_action`; it used to give wrong bins or an uncaught ZeroDivisionError that killed the handler thread.
- The HTTP API rejects the JSON literals `NaN`/`Infinity`/`-Infinity` (which `json.loads` accepts although they are not JSON) and the strings `"nan"`/`"inf"` with `400`.
- 14 new tests (85 in total) cover every axis, the API literals and strings, and a handler that keeps serving after a bad `vocab_size`; the 7 READMEs say so, plus a Portuguese README.

## [0.1.4] - Trajectory proposal marker

- POST /trajectory/integrate now returns a proposal block next to the poses: authorized is always false, the fingerprint (SHA-256 of exactly those poses) lets an approval elsewhere name the trajectory it covers, and it states that an authenticated control must approve before any execution.

## [0.1.3] - finite VLA trajectory input gate, and a real Content-Length cap on the HTTP API

- **`api.py`'s `_read_json_body()` no longer trusts a caller-controlled `Content-Length` with no upper
  bound** - a lying/oversized header could force unbounded memory buffering (the same real DoS/OOM class
  already closed in this family's sibling `api.py` modules, e.g. HYDRA-UMC-ANOMALY-DETECTOR's own). Now
  capped at 1 MiB with a clean `400` instead of blocking on an unbounded read. New regression test proves
  a real just-over-the-limit POST is rejected.
- **New `Dockerfile`**, closing the real gap HYDRA-UMC-COGNITIVE-NODE's
  own `docker-compose.yml` named ("do not have published Dockerfiles
  yet"). Same `--addr`/`--port` CLI the real CM5 systemd unit
  (`systemd/hydra-umc-vla-engine.service`) already runs, bound to
  `0.0.0.0` instead of `127.0.0.1` - a container's own network namespace
  is the real isolation boundary here, not the loopback bind, and
  `127.0.0.1` inside a container would be unreachable from
  HYDRA-UMC-COGNITIVE-NODE's own container over the compose network.
  Deliberately installs the base package only, not the optional
  `[hailo]` extra - `hailort` is not on PyPI and `hailo_runtime.py`'s own
  import is already lazy, so the encode/decode/trajectory/status HTTP
  surface this image serves works without it. Non-root. Not
  build-tested (no Docker runtime on this dev machine) - every
  path/flag matches the one already verified live on the real CM5.
- **`trajectory.py`'s `integrate_trajectory()` now wraps accumulated
  roll/pitch/yaw** to `(-pi, pi]` - it used to accumulate angles by plain
  addition with no wraparound, unlike sibling
  HYDRA-UMC-VISUAL-SERVOING-API's own shortest-turn wrapping (`pose.py`/
  `servo.py`). A long action sequence (continuous wrist rotation) used to
  hand a downstream motor an ever-growing raw radian value instead of the
  canonical angle for the same physical orientation. New regression tests
  cover both the wraparound itself and that the wrapped angle is still
  the same real orientation (`sin`/`cos` match the unwrapped total).
- **`.github/workflows/ci.yml`** - the real `tests/` pytest suite is now
  actually installed and run in CI, matching the fix already landed in
  sibling repos this session. This repo's own baseline workflow only ever
  compile-checked (`py_compile`) `.py` files - it never ran `pytest`, so a
  regression in `tests/` could be merged without CI ever failing. CI-only
  fix, no runtime code changed, no version bump.
- **`main.py` / `trajectory.py`** - command and library trajectories now
  reject `NaN`, infinity, booleans, strings and non-array JSON actions before
  accumulating pose values. Invalid model or file data cannot silently create
  a non-physical trajectory that a later integration might mistake as usable.
- Added CLI and trajectory tests for malformed and non-finite values.

## [0.1.2] - The decode/trajectory example was incomplete in 6 languages

- The `tokens decode` -> `trajectory integrate` walkthrough (all 6
  translated READMEs) jumped straight from the decoded numbers to
  `trajectory integrate --actions actions.json` without ever creating
  that file, and without the English README's own explanation of why
  the decoded values differ from the encode input (the 256-bin
  discretization is lossy by design; decode recovers the bin's
  midpoint, not the exact original value). A reader following any
  non-English README had no way to know where `actions.json` came from.
  Added the missing `echo '[[...]]' > actions.json` line and a
  translated version of the midpoint explanation to all 6 languages,
  matching the English README exactly.

## [0.1.1] - An overflowing accumulation no longer returns an infinite pose

A code-quality review found that `_require_finite`
only ever validated the RAW inputs (`start`'s own fields, each action's own
7 values) - two individually finite values (e.g. `start.x=1e308`,
`dx=1e308`) can still silently overflow to `inf` when accumulated (`float
+ float` never raises on overflow, unlike `float ** 2`), and that
accumulated result was never re-checked before being appended to the
trajectory. `integrate_trajectory` now validates the raw accumulated x/y/z/
roll/pitch/yaw at every single step - before `_wrap_angle`, so an
already-infinite angle can no longer reach `math.sin`/`math.cos` there and
raise an unlabeled "math domain error" instead of the same clear message
every other field gets - and raises immediately on the first step that
overflows, rejecting the whole sequence atomically rather than ever
returning a trajectory truncated (or worse, silently corrupted) partway
through.

3 new tests: the exact overflow-to-infinite linear accumulation, the
angular case (confirms the clear message, not a raw math-domain error),
and a 4-step sequence where 2 genuinely valid steps accumulate fine before
step 3 overflows - confirming the whole sequence is rejected, not just the
one bad step.

Verified with `pytest tests/` (69/69 PASS, this repo's own real test
command).

## [0.1.0] - The 0.0.9 workspace approach was unreadable by its own service account

- **`systemd/hydra-umc-vla-engine.service`** - `--workspace` no longer
  symlinks to the real sibling-checkout root. Live-verified failure on
  the real CM5 this was first installed on: that checkout root lives
  under the operator's own home directory, itself `0700` (Debian's own
  default) - unreadable by this service's own unprivileged account no
  matter how `ProtectHome` is set (see HYDRA-UMC-VISION-NODE's own
  CHANGELOG, 0.0.6, for the full writeup - same real bug, found there
  first). `install_vla_engine.sh` now creates a real `root:root 0755`
  `workspace/HYDRA-UMC-COGNITIVE-NODE/models/` directly under `/opt`
  instead - `ProtectHome` reverts to this family's usual `true`.

## [0.0.9] - Real v0: JSON/HTTP server mode, plus CM5 deployment

- **`api.py`** (new) - `POST /tokens/encode`, `POST /tokens/decode`,
  `POST /trajectory/integrate`, and `GET /status` reach the exact same
  `action_tokens.py`/`trajectory.py`/`hardware.py` functions the CLI's
  own subcommands already run. `POST /trajectory/integrate` takes the
  action sequence directly in the JSON body rather than a server-side
  file path - the CLI's own `--actions PATH` only made sense on the same
  machine as that file. Real gap this closes: this project's own
  tokenization/trajectory math was only ever reachable as a one-shot CLI.
- **`main.py`** - new `serve` subcommand (`--workspace`/`--addr`/`--port`,
  default `127.0.0.1:8098`).
- **`systemd/hydra-umc-vla-engine.service`** (new) - unit for
  `HYDRA-UMC-OS/provisioning/install_vla_engine.sh` (new, that repo).
  `--workspace` symlinks to the real sibling-checkout root already on the
  CM5, the same layout `check_engine_status()` already expects
  (`workspace/HYDRA-UMC-COGNITIVE-NODE/models/`) - `ProtectHome` is
  `read-only`, not the family's usual `true`, since that root lives
  under the operator's home directory (same real lesson from
  HYDRA-UMC-VISION-NODE's own install).
- 11 new tests (`tests/test_api.py`, real end-to-end HTTP) - 64 total.

## [0.0.8] - Real HailoRT integration boundary, prepared ahead of the Hailo-10 module

- **Added `src/hydra_umc_vla_engine/hailo_runtime.py`** (new) - a real
  HailoRT (`hailo_platform`) integration boundary, so this engine is
  ready to actually run inference the moment a real Hailo-10 M.2 module
  is attached, rather than starting that work from zero then. `open_vdevice()`
  and `load_hailo_vla_model()` are written against the real, confirmed
  HailoRT Python API (`VDevice`, `HEF`, `ConfigureParams.create_from_hef(...,
  interface=HailoStreamInterface.PCIe)`, `InputVStreamParams.make()`/
  `OutputVStreamParams.make()`), lazily imported (same pattern as this
  ecosystem's other real hardware transports - `serial_transport.py`,
  `mavlink_transport.py`, `spi_bridge/transport.py`) so this development
  machine, which has no `hailort` installed, degrades to a clear
  `HailoNotAvailableError` instead of a bare `ImportError`.
  `hailo_output_to_tokens()` adapts a real `InferVStreams` inference
  result into this engine's own `{"tokens": [...], "confidence": ...}`
  contract (`model_manifest.validate_inference_output()`) and needs no
  real hailort to exercise - fully unit-tested against plain-list fakes
  standing in for a real numpy-backed result. `hailort` added as a new
  `[project.optional-dependencies]` extra (`pip install .[hailo]`);
  never a required dependency, since importing/testing this package must
  keep working on any machine without a Hailo module attached. 7 new
  tests (53 total). Actually running inference still needs a real
  compiled `.hef` model (no specific VLA model has been chosen yet - see
  `model_manifest.py`'s own note) and a physical Hailo-10 module, both
  future work - but loading one, once it exists, is no longer a blank
  page.

## [0.0.7] - Fixed a real version-mirror drift

- **`src/hydra_umc_vla_engine/__init__.py`**'s `__version__` had fallen
  one real build behind `pyproject.toml`/the manifest - running only
  `bump_manifest_version.py` (which only touches its declared
  `native_version.file`, pyproject.toml) without this repo's separate
  `bump_version.py` (the one that keeps `__init__.py` mirrored) leaves
  the two drifting apart. Fixed via the real, intended sequence
  (`bump_version.py` then `bump_manifest_version.py --sync`).

## [0.0.6] - Fixed a README example that did not match the real code

- **`README.md`** - the `tokens decode` example's shown output didn't
  reproduce with the real code: decoding the exact tokens from the
  `tokens encode` example two lines above (verified by actually running
  it) produces a different result than the README claimed (5 of 7 values
  wrong, one off by 12 bins). Replaced with the real, verified output,
  plus a short note that decode isn't a perfect inverse of encode by
  design (256-bin discretization recovers the bin midpoint, not the
  original value). Also added the missing `actions.json` creation step
  for the `trajectory integrate` example right after it, which
  referenced a file the README never showed how to create - the whole
  three-command example now runs end-to-end exactly as written,
  verified by actually running it.

## [0.0.5] - Model manifest contract, shape/confidence validation, honest safe mode

- **A real, versioned model manifest contract** (`model_manifest.py`, new) - `EXPECTED_MODEL_MANIFEST` mirrors `action_tokens.py`'s own real `VLA_ACTION_SPACE`/`DEFAULT_VOCAB_SIZE` directly (never a separately-maintained literal, so it can't silently drift from the tokenizer it describes), and restricts `hailo_arch` to this ecosystem's own real, closed Hailo chip family (the same set `HYDRA-UMC-DETECTION-HEF` already validates its model registry against). No specific OpenVLA/RT-2 variant has been chosen yet - this is honestly a shape/target contract, not a model loader.
- **Real shape + confidence validation for a future model's inference output** (`validate_inference_output()`) - checks `tokens` is exactly the right length with every value a real in-range integer, and `confidence` is a real number in `[0.0, 1.0]`. The real contract any VLA model integration would have to satisfy before its output is trusted enough to decode and execute.
- **A real, honest `status` subcommand** (`hardware.py`, new) - probes the real Hailo-10 device node (`/dev/hailo0`) and the parent `HYDRA-UMC-COGNITIVE-NODE`'s own real shared `models/` directory (this project has none of its own), and reports one of three real, honest modes: `no_accelerator`, `no_model_weights`, or `hardware_ready_no_inference` - never a fourth "ready" state, since no real inference code exists yet regardless of what hardware is present.
- 21 new tests (`test_model_manifest.py`, `test_hardware.py` new, plus a `test_cli.py` addition) = 40 total.
- Real verification: ran `status` live against this machine's real ecosystem checkout - correctly and honestly reported both the missing Hailo-10 device and the real, empty parent `models/` directory.

## [0.0.4] - Real v0: action tokenization and trajectory generation

- `src/hydra_umc_vla_engine/action_tokens.py` - the "Action Tokens" step
  from README.md's VLA inference flow: `ActionSpec`/`VLA_ACTION_SPACE`
  (the 7-DOF space real VLA papers train on - 6-DOF end-effector pose
  delta + gripper), `encode_action()` (continuous values -> 256-bin
  discrete tokens per dimension, clamping out-of-range input rather than
  rejecting it), `decode_action()` (tokens -> bin-center continuous
  values). This is the OpenVLA/RT-2-style discretization scheme - fixed
  math independent of which model or Hailo-10 NPU would produce/consume
  the tokens.
- `src/hydra_umc_vla_engine/trajectory.py` - the "Trajectory Generator"
  step: `integrate_trajectory()` turns a sequence of decoded per-step
  deltas into an absolute pose sequence (cumulative sum for the 6-DOF
  pose, last-value - not summed - for the gripper's absolute open/close
  state).
- `main.py` - new `tokens encode --action X [--vocab-size N]`, `tokens
  decode --tokens X [--vocab-size N]`, and `trajectory integrate --start
  X --actions PATH` subcommands.
- 19 tests (`test_action_tokens.py`, `test_trajectory.py`, `test_cli.py`).
- `pyproject.toml` - added a `dev` extra (`pytest`).

- `build.sh`/`build.bat` - added the real test-suite step and the
  no-autoclose-on-double-click behavior common to the rest of the
  ecosystem's scripts.
- `run.sh`/`run.bat` - now forward CLI arguments through to the entry
  point instead of ignoring them.

Still out of scope: real VLA model inference (OpenVLA/RT-2 quantized
for Hailo-10) - needs that real hardware and model weights.

## [0.0.3]
- Copyright/license header on every source file and build/run script.
- `CHANGELOG.md` (this file).
- Extended documentation across `README.md` and its 4 translations:
  advanced technical/architecture section, detailed build/run
  troubleshooting, and a full "Related Projects" section.

- Inline comments explaining the *why* behind non-obvious decisions
  (versioning scheme, src-layout, why this child has no hardware/
  firmware/os/models of its own).

## [0.0.0]
- Initial Python scaffolding: `pyproject.toml` (setuptools, src-layout),
  `src/hydra_umc_vla_engine/__init__.py` + `main.py` (real entry point -
  prints identity/version/role, exits 0).
- `bump_version.py` - version bump applied to
  `pyproject.toml` and mirrored into `__init__.py`.
- `build.sh` / `build.bat` - create/activate a venv, install the package
  editable, verify it compiles and imports.
- `run.sh` / `run.bat` - run the entry point.
