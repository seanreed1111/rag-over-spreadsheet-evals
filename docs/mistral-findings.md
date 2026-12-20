# Mistral API findings

Checked on 2026-12-20, before writing the client (architecture section 24). Each answer gives
its source: a page of Mistral's documentation, or a probe of the live API made through
`~/.local/bin/with-mistral` (a model list, one request with a bad model name, and three small
chat calls, a few hundred tokens in all). Where the two disagree, the client follows the API.

## 1. Structured output

Two request shapes, from the documentation:

- JSON mode: `"response_format": {"type": "json_object"}`. The page asks that the prompt still
  tell the model to output JSON and describe the format.
  (https://docs.mistral.ai/inference/conversations/structured-output/json-mode)
- A JSON schema: `"response_format": {"type": "json_schema", "json_schema": {"name": ...,
  "schema": {...}, "strict": true}}`. The documentation calls this the more reliable option.
  (https://docs.mistral.ai/inference/conversations/structured-output/custom)

Limits on the schema are not documented. Probed with the project's own schemas, strict mode
accepted both the `ToolCall` union (`TypeAdapter(ToolCall).json_schema()`) and
`DraftAnswer.model_json_schema()`, and `mistral-medium-3-5` returned valid objects for each.
One thing to plan for: a field with a default is not in the schema's `required` list, so the
model may leave it out. The `DraftAnswer` reply omitted `cited_source_ids`, which defaults to
an empty list, so the explainer prompt must ask for the cited ids in words. The run loop still
validates every reply with Pydantic, whatever the API promises.

## 2. The model id

The documentation lists "Mistral Medium 3.5" (version v26.04) as `mistral-medium-3-5`, with the
alias `mistral-medium-latest` (https://docs.mistral.ai/getting-started/models/,
https://docs.mistral.ai/models/mistral-medium-3-5-26-04). Its model page says the model "is
deprecated since October 31, 2026" in favor of Mistral Large 4, with retirement on 2027-04-30.

The live model list (`GET /v1/models`) gives `mistral-medium-3-5` as an alias of
`mistral-medium-latest`, along with `mistral-medium-2604` and others, with `deprecation: null`
and structured-output-capable chat. A chat response's `model` field echoes the name that was
requested: asking for `mistral-medium-3-5` returned `"model": "mistral-medium-3-5"`, not the
dated `mistral-medium-2604`. So the id recorded in every answer and report is the requested
alias, and the report should also say which dated model the alias pointed to if that matters
later. The deprecation is Decision 25.

## 3. Rate limits and errors

The documentation mentions 429 for exhausted limits, 503 for an unavailable service tier and 403
for no entitlement (https://docs.mistral.ai/api/endpoint/chat). Whether a 429 carries
`Retry-After` is not documented, and the probe did not trigger one. Every live response carries
`x-ratelimit-limit-req-minute`, `x-ratelimit-remaining-req-minute`,
`x-ratelimit-limit-tokens-minute`, `x-ratelimit-remaining-tokens-minute` and
`x-ratelimit-tokens-query-cost`. The client therefore honors `Retry-After` when it is present and
falls back to its own backoff when it is not, as section 12.2 says.

An error body, from the probe (a 400 for an unknown model):
`{"object": "error", "message": "Invalid model: no-such-model", "type": "invalid_model",
"param": null, "code": "1500", "raw_status_code": 400}`. The client puts `type` and `message`
into its error and never the request.

## 4. Token usage

From the probe, the `usage` object holds `prompt_tokens`, `completion_tokens` and
`total_tokens`, plus `prompt_tokens_details.cached_tokens`,
`completion_tokens_details.reasoning_tokens` and `service_tier`. The trace records the first
three.

## 5. Request and response fields

Request (https://docs.mistral.ai/api/endpoint/chat, and the probe): `model`, `messages` with
roles `system`, `user` and `assistant`, `temperature` (the client sends 0), `max_tokens`,
`response_format`, and `random_seed`, which exists but is not needed. Response: `id`, `model`,
`choices[0].message.content` (the JSON text), `choices[0].finish_reason` (`stop`, `length`,
`model_length`, `error` or `tool_calls`) and `usage`. A finish reason of `error` fails the call
as a model error. Any other reply goes to the run loop as text: a reply cut short (`length`) is
almost always invalid JSON, so it fails validation and gets the run loop's repair.

## 6. Embeddings

Probed on 2026-12-20, for lesson 8's vector search (Step 70), with three small requests
through `with-mistral`:

- `POST /v1/embeddings` with `{"model": "mistral-embed", "input": [texts]}` returns
  `{id, object: "list", model, data, usage}`. Each `data` entry is `{object: "embedding", index,
  embedding}`, and `index` gives the input position. The client orders the vectors by `index`
  rather than trusting the list order.
- `mistral-embed` vectors have 1024 dimensions and unit length, so cosine similarity is a plain
  dot product (inner product).
- `usage` counts `prompt_tokens` and `total_tokens` (22 for two short sentences), with
  `completion_tokens` 0, so the chat client's `TokenUsage` reads it unchanged.
- An empty `input` list is refused with 422, so the client refuses it before sending. A bad
  model name is a 400 `invalid_model`, which is not retried, as with chat.
- `GET /v1/models/mistral-embed` gives the alias `mistral-embed-2312`, `deprecation: null` and a
  context of 8192 tokens.
