# Appium companion contract (cross-language)

See also the Java copy for the canonical wording:
`adapters-java/docs/appium-companion-contract.md` (same contract).

## Python package

- Package: `testit-adapter-appium`
- Core: `AppiumListener` + artifacts — **runner-agnostic** (pytest not required)
- Use with: any framework adapter + `testit-python-commons`
- Fail artifacts: call `AppiumListener.on_fail()` → `testit.addAttachments`
- UI steps: `with listener.before_command(title): ...` → `testit.step`
- Configuration: **listener fluent API only** (no Appium-specific CLI flags)
- Optional pytest plugin (`pip install testit-adapter-appium[pytest]`):
  `tms_appium_listener` fixture + auto `on_fail` on test failure

## Toggles

| Toggle | Listener (any runner) |
|--------|----------------------|
| Screenshots | `save_screenshots(True)` |
| Page/XML source | `save_page_source(True)` |
| Logs | `save_logs('driver')` |
| UI steps | `include_appium_steps(True)` |

UI steps require an explicit `before_command` context. Framework steps (`testit.step`) remain in the framework adapter and can wrap Appium UI steps.

## Non-goals

No adapterMode / sync-storage / metadata in this package.
No dedicated nose/behave plugins — use the listener API and call `on_fail()` from the runner failure hook.
