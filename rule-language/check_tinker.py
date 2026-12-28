"""First connection test for Tinker. Costs well under one cent.

It (1) finds your API key without printing it, (2) connects to Tinker and checks that Qwen/Qwen3.5-4B is offered,
(3) builds one real task prompt from the dev set, (4) asks the base model for one reply, and (5) grades it with
our Z3 grader. Run it with:   .venv/bin/python check_tinker.py
"""
import asyncio, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "Qwen/Qwen3.5-4B"


def load_key():
    """TINKER_API_KEY from the environment, else from tinker_key.env / .env next to this folder or above it."""
    if os.environ.get("TINKER_API_KEY"):
        return "environment variable"
    for d in (HERE, os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))):
        for name in ("tinker_key.env", ".env"):
            p = os.path.join(d, name)
            if os.path.exists(p):
                for line in open(p, encoding="utf-8"):
                    line = line.strip()
                    if line.startswith("TINKER_API_KEY="):
                        value = line.split("=", 1)[1].strip().strip('"').strip("'")
                        if value and value != "PASTE_KEY_HERE":
                            if not value.isascii():
                                bad = [i for i, c in enumerate(value) if ord(c) > 127]
                                sys.exit(f"The key has {len(bad)} non-English look-alike characters (positions {bad}). "
                                         "Copy it again from the Tinker console, or make a new key.")
                            os.environ["TINKER_API_KEY"] = value
                            return p
    sys.exit("No API key found. Put TINKER_API_KEY=... in tinker_key.env (in the amend-smt folder).")


async def main():
    where = load_key()
    print(f"1. API key found in: {where} (length {len(os.environ['TINKER_API_KEY'])}, not shown)")

    import tinker
    from tml_renderers import chat, renderers
    from tml_renderers.tinker import token_spans_to_tinker_model_input
    import harness

    service = tinker.ServiceClient()
    caps = await tinker.RestClient().get_server_capabilities()
    names = [getattr(m, "model_name", str(m)) for m in getattr(caps, "supported_models", [])]
    print(f"2. Connected. Models offered: {len(names)}. {MODEL} offered: {MODEL in names}")
    if names and MODEL not in names:
        print("   (names that mention Qwen3.5:", [n for n in names if "Qwen3.5" in n], ")")

    tasks = harness.load_tasks_file(os.path.join(HERE, "tasks_dev_airline_baggage.jsonl"))
    task = tasks[0]
    prompt = harness.build_prompt(task["id"], "A")
    renderer = renderers.Qwen35.disable_thinking()
    msgs = chat.OpenAIMessage.from_openai_chat_dicts([{"role": "user", "content": prompt}])
    spans, parser = renderer.render_for_completion(msgs)
    model_input = token_spans_to_tinker_model_input(spans)
    print(f"3. Built the prompt for dev task {task['id']} ({task['kind']}): {model_input.length} tokens")

    sampler = await service.create_sampling_client_async(base_model=MODEL)
    params = tinker.types.SamplingParams(max_tokens=1024, temperature=0.7, stop=renderer.stop())
    res = await sampler.sample_async(prompt=model_input, num_samples=1, sampling_params=params)
    seq = res.sequences[0]
    tokens = list(seq.tokens)
    parsed = parser.parse_tokens(tokens)
    text = "".join(m.content.text for m in parsed.messages if isinstance(m.content, chat.Text)).strip()
    print(f"4. Got a reply: {len(tokens)} tokens, stop reason: {seq.stop_reason}")
    print("   --- reply (first 600 characters) ---")
    print(text[:600])
    print("   ------------------------------------")

    graded = harness.grade_output(task["id"], "A", text)
    print(f"5. Graded by Z3: outcome = {graded['outcome']}, score = {graded['score']}")
    print("\nAll five steps ran. The connection, the prompt format and the grader work together.")


if __name__ == "__main__":
    asyncio.run(main())
