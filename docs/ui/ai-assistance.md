# AI Assistance

[Desktop guide](README.md) · [Documentation index](../README.md)

AI Assistance reviews **OFDM Profile Performance** results. MERLIN/Rust supply
all calculations; AI adds optional, read-only commentary. Normal viewing and
simulation work without an AI account.

## Try Demo AI without a key

Start a local demonstration session:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
./scripts/qt-desktop.sh --ai-demo
```

For the already-built development binary:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
./scripts/qt-desktop.sh --ai-demo --skip-build
```

Run **OFDM Profile Performance → FEC Performance**, then select **AI Analysis…**.
Select **Preview request**, then **Run approved demo**. The report and chat log
are marked **DEMO**; exported exchanges carry `demo: true` and `provider: demo`.
No credentials, model or provider tokens are used. The question is recorded but
not interpreted by a language model; the response is built from existing Rust
findings and their exact references. This tests the workflow, not an AI connection
or a genuine AI assessment. To ask this chat for an actual interpretation, export
the conversation and share the JSON here yourself.

`--ai-demo` locks the session to local demo responses. Restart without it for
live AI. Demo controls and wording appear only while AI demo mode is enabled.
Normal sessions do not show an option to turn it on. Demo mode never sends an AI
request. Normal release update checks are independent of AI and may still contact
GitHub.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/ai/ofdm-ai-demo-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/ai/ofdm-ai-demo-light.png">
  <img src="images/ai/ofdm-ai-demo-dark.png" alt="Local Demo AI report from real OFDM evidence, with no model or provider usage">
</picture>

## Sign in with your ChatGPT subscription

1. Start RAVEN normally (without `--ai-demo`).
2. Open **AI Assistance** or **Settings → System → AI**.
3. Choose **ChatGPT (subscription)** and select **Connect**. Your system browser
   opens the OpenAI sign-in and consent page. Allow ChatGPT plan usage if your account is eligible.
4. Return to RAVEN. Open **Key & model…**, choose a model from your account's
   returned catalog, and select **Save**.
5. Run **OFDM Profile Performance → FEC Performance**, then open **AI Analysis**.
6. Enter a question, select **Preview request**, inspect the exact data, and select
   **Analyze approved request**. Only this last action sends your OFDM evidence.

RAVEN uses HTTPS directly from Rust. The temporary browser callback listens only
on `127.0.0.1` inside the machine running RAVEN. On a VM, use the browser **inside
that VM**; a browser on your host computer has a different loopback address.
If sign-in cannot open the browser, cancel and retry from the VM desktop.

Subscription access is separate from an OpenAI API key. Eligibility and plan
and any credit limits you authorize in ChatGPT apply; there is no automatic
fallback to API-key billing. Your existing
ChatGPT conversations and this Codex chat are not imported. View app access and
usage in [ChatGPT Settings](https://chatgpt.com/settings/usage).

Access and refresh tokens stay private in Rust. By default they clear on exit.
Enable **Remember this connection in the OS credential vault** before Connect to save a snapshot in
your OS credential vault. Next launch, select **Connect** to restore it while it
is still valid. Expired access requires browser sign-in again; automatic token
renewal is not implemented. **Forget connection** removes the saved entry and
local tokens and attempts remote revocation. Unconfirmed revocation is reported;
check ChatGPT Settings if needed. Nonsecret host/client registration metadata is
stored separately from tokens.
Demo mode disables browser sign-in and continues to make no provider requests.

The subscription route is currently ChatGPT-only. Gemini, Claude and Grok retain
API-key setup; their subscription-login integrations are not implemented.

### Streamed analysis

RAVEN reads ChatGPT events incrementally and displays a report only after completion
and evidence validation. Large event traffic is handled separately from the final
report limit. If a stream fails or is cancelled, create a new preview before
explicitly trying again; RAVEN does not automatically repeat the request.

### If browser sign-in fails

The model list has its own 8 MiB metadata budget, separate from small token
responses. RAVEN identifies the failing stage, such as identity verification or model
catalog retrieval, and displays HTTP status when available. A model-catalog
failure is separate from OFDM evidence validation. Select ChatGPT and retry **Connect**
using the same account; do not delete the registration file or paste tokens into
the application. The [developer guide](../development/ai-assistance.md#sign-in-model-catalogs-and-diagnostics)
explains how to capture safe stage diagnostics on the VM.

## Connect with an API key

1. Open **AI Assistance** or **Settings → System → AI** and choose **OpenAI**.
2. Select **Key & model…**. Enter your exact model ID and
   [OpenAI API key](https://platform.openai.com/api-keys). This is an API secret,
   not an SSH private-key file. Models must support the existing strict JSON
   analysis contract; a ChatGPT subscription does not specify API model access.
3. Paste the key into the masked field, or use **Open file…** to choose a
   `.txt`/`.key` file containing just the key on one line, up to 4096 bytes.
4. Select **Save**. The configuration popup closes; the main
   connection popup stays open. Saving does not contact the provider.
5. Select **Connect** to check access to the saved OpenAI model. This retrieves
   model metadata without a capture or inference prompt. Success confirms
   key/model visibility, not inference compatibility or remaining quota.

The main popup uses the same **Connect**, **Key & model…**, and **Forget connection**
controls for each provider. ChatGPT connects through your browser and needs no API
key; its model picker uses the account's returned catalog. API-key providers use
manual exact model IDs. Gemini, Claude and Grok remain **setup-only**: their
Connect button is disabled until their analysis adapters are implemented. Kiro
remains deferred. No new subscription sign-in methods are introduced.

Credentials stay independent per provider in private Rust memory. A blank key
retains that provider's existing session key when changing its model. Temporary
key input clears on submit, provider change, popup close or demo-mode activation.
In **Key & model…**, enable **Remember this connection in the OS credential vault** and Save to
store the key in your OS vault. This is unchecked by default. Open the popup next
launch and select **Connect** to restore it; setup-only providers offer **Restore
saved connection** in Key & model. **Save** without Remember keeps the active key
in memory and removes its previous saved entry, if any.

**Disable AI** retains connections. **Forget connection** clears the active key
and deletes its saved vault entry; it does not revoke an API key at the provider
or delete a source key file. Failure to delete is shown so you can unlock the
vault and retry. Opening either popup never unlocks the vault or connects
automatically. Remembering credentials never approves an analysis request.

On Ubuntu, an unlocked Secret Service keyring (usually GNOME Keyring) is needed.
Windows uses Credential Manager; macOS uses Keychain and may ask for access.
If storage is unavailable or locked, RAVEN shows an error and uses no plaintext
fallback. You can retry or leave Remember unchecked for session-only use.
The file selected through **Open key file…** is still a plaintext file owned by
you; storing its contents does not encrypt or delete that original file.

API-key expiry dates are usually unavailable. **Test connection** can detect a
rejected key without sending capture data. During a request, authentication
rejection shows **AI Assistance · Reconnect**; replace the key or sign in again.
An authentication error may mean expired, revoked or invalid credentials. Quota,
permissions and network failures are shown separately. ChatGPT's known expiry is
checked locally on restore, in the open connection popup and before requests.
No analysis is silently retried or sent merely to check an expiration date.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/ai/ai-services-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/ai/ai-services-light.png">
  <img src="images/ai/ai-services-dark.png" alt="Compact provider connection controls">
</picture>

[API key and model settings — dark](images/ai/ai-key-model-dark.png) ·
[light](images/ai/ai-key-model-light.png)

## Ask about an OFDM run

1. Run **OFDM Profile Performance → FEC Performance** with your chosen profiles.
2. In the workspace, select **AI Analysis…**. Enter your question.
3. Select **Preview request**. Review the destination, model and **complete exact
   JSON body** in Request preview. Local findings remain separate from AI output.
4. Select **Analyze approved request** to send that frozen request once. API usage
   may incur charges. No request is sent merely by opening a popup or preview.
5. Read **AI report** for advisory observations, labeled hypotheses, limitations,
   suggested checks and evidence references. Provider-reported token counts are
   shown when supplied; they are not a cost estimate or invoice.

Changing the question, provider/key or source run invalidates approval. A new
preview and explicit approval are required. Follow-up questions use the current
run only; previous answers are **not** sent implicitly. Reopen the popup to read
the current report without making a new request.

The evidence includes original engine counters, exact decimal count strings,
per-profile scopes, effective transmission settings and their origins, source
capture hashes and the pinned MERLIN revision. It excludes MAC addresses, paths,
filenames, raw captures, sample arrays, payloads and source error text. The question
is sent as entered, so review it for private information. Narrow-band RxMER
summaries are not included; whole-run counters cannot localize an impairment.

**Cancel** or closing the analysis popup requests cancellation. A blocked network
operation may take up to the 60-second timeout to acknowledge it; already-sent
requests may still be processed/billed. Late results cannot attach to a replaced
run. Errors preserve your original numerical results and offline findings.

## Session chat log and export

The Chat log retains up to **20 accepted exchanges for the current run**, each
with its question, validated report, exact reference values, provenance, usage and
request digest. The oldest accepted exchange is removed at the limit. Changing
the run clears this session log. Rejected/raw responses are not retained.

Use **Export conversation…** to write a new JSON file explicitly; existing files
are never replaced. This export contains the evidence and accepted commentary,
not API keys. Review it before sharing. Automatic saving, a saved-history browser,
failed/cancelled-turn records, previous-turn context selection, automatic OAuth renewal
and token pricing/session totals remain planned.

## Screens

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/ai/ai-services-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/ai/ai-services-light.png">
  <img src="images/ai/ai-services-dark.png" alt="RAVEN AI provider setup and explicit model-access test">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/ai/ofdm-ai-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/ai/ofdm-ai-light.png">
  <img src="images/ai/ofdm-ai-dark.png" alt="Readable OFDM AI request review with prepared questions; native fixture-backed run with no provider call">
</picture>

### When an analysis is rejected

RAVEN shows the validation rule that failed: stream format, completed output,
report JSON/schema/size or evidence references. Each claim must reference one
profile only; summaries can discuss the run, but counters are never pooled across
profiles. Rejected text is not shown as a valid report and requests are not retried
automatically. Create a fresh preview after updating the app, then explicitly
approve the new request.

To capture safe phase/rule diagnostics while launching from a checkout:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
RUST_LOG=warn,viewer::ai=info ./scripts/qt-desktop.sh --skip-build 2>&1 | tee local/raven-ai.log
```

AI diagnostics exclude response bodies, questions and credentials. Other app
components may log paths; review the file before sharing it.

### Prepared questions and readable review

In OFDM Profile Performance → AI Analysis, choose **Profile performance overview**,
**FEC and decoder effort**, or **Findings and recommended checks**. Edit the question
if needed; **Use prepared question** restores the selected text. Choosing or
editing a question clears the previous approval without sending anything.

Select **Preview request** to read the question, per-profile settings/results,
findings and limitations in **Request review**. All panels wrap and scroll
vertically, including long reports and chat logs. **Technical details** holds the
exact outbound JSON, destination, model and SHA-256 when you want to inspect them.
**Analyze approved request** sends the frozen request once. Other PNM analyses'
prepared prompts are planned; they are not enabled AI upload paths yet.
