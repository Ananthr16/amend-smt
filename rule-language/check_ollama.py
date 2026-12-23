"""Preflight check before a real run: is Ollama up, is the model there, does one prompt work?

Run on your Mac:
  python check_ollama.py                    (checks qwen3.5:4b)
  python check_ollama.py qwen3.5:4b --think off
Options: --host URL (default http://localhost:11434), --think on|off (default: the model's
own default), --max-tokens N (default 4096), --timeout SEC (default 600).

It sends the first task's Notation A prompt (prompts/T1_A.txt) once and shows the reply,
whether the model thought first, how long it took, and whether the reply was cut off.
Standard library only. If z3-solver is installed it also grades the reply.
Every failure prints a plain-English next step.
"""
import argparse, json, os, sys, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))


def fail(msg, step):
    print(f"\nPROBLEM: {msg}\nNEXT STEP: {step}")
    sys.exit(1)


def call(host, path, body=None, timeout=10):
    """GET (body None) or POST JSON; returns the decoded JSON reply."""
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(host.rstrip("/") + path, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def http_error_text(e):
    try:
        return json.loads(e.read().decode()).get("error", "")
    except Exception:
        return ""


def load_prompt():
    path = os.path.join(HERE, "prompts", "T1_A.txt")
    if os.path.exists(path):
        return open(path, encoding="utf-8").read(), "prompts/T1_A.txt"
    try:
        import harness
        return harness.build_prompt(harness.TASK_IDS[0], "A"), "harness.build_prompt"
    except Exception:
        fail("could not find prompts/T1_A.txt", "run `python export_prompts.py` in this folder first")


def main():
    ap = argparse.ArgumentParser(description="Check that Ollama and the model are ready for run_local.py.")
    ap.add_argument("model", nargs="?", default="qwen3.5:4b")
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--think", choices=["on", "off"])
    ap.add_argument("--max-tokens", type=int, default=4096)
    ap.add_argument("--timeout", type=float, default=600)
    a = ap.parse_args()

    # 1. Is the server up?
    print(f"1. Ollama server at {a.host} ...", end=" ")
    try:
        version = call(a.host, "/api/version").get("version", "unknown")
        print(f"answering (version {version})")
    except urllib.error.HTTPError as e:
        fail(f"something answered at {a.host} but not like Ollama (HTTP {e.code})",
             "check the --host address; Ollama normally listens on http://localhost:11434")
    except (urllib.error.URLError, OSError) as e:
        fail(f"Ollama isn't running or can't be reached ({getattr(e, 'reason', e)})",
             "open the Ollama app (or run `ollama serve` in a terminal), wait a few seconds, then rerun this check")

    # 2. Installed models
    try:
        models = call(a.host, "/api/tags").get("models", [])
    except Exception as e:
        fail(f"could not list models ({e})", "restart the Ollama app and rerun this check")
    names = [m.get("name", "") for m in models]
    print(f"2. Installed models ({len(names)}):")
    for m in models:
        print(f"     {m.get('name')}  ({m.get('size', 0) / 1e9:.1f} GB)")
    if not names:
        print("     (none)")

    # 3. Is the requested model installed?
    want = a.model if ":" in a.model else a.model + ":latest"
    print(f"3. Model '{a.model}' ...", end=" ")
    if want not in names and a.model not in names:
        close = [n for n in names if n.split(":")[0] == a.model.split(":")[0]]
        hint = f" Installed versions of it: {', '.join(close)}." if close else ""
        fail(f"model not found.{hint}", f"run `ollama pull {a.model}` (or pass one of the installed names above)")
    print("installed")
    try:
        caps = call(a.host, "/api/show", {"model": a.model}).get("capabilities", [])
        print(f"   capabilities: {', '.join(caps) if caps else 'not reported by this Ollama version'}")
    except Exception:
        caps = []

    # 4. One real prompt
    prompt, source = load_prompt()
    think = None if a.think is None else a.think == "on"
    body = {"model": a.model, "messages": [{"role": "user", "content": prompt}], "stream": False,
            "options": {"temperature": 0.7, "num_predict": a.max_tokens, "seed": 1}}
    if think is not None:
        body["think"] = think
    mode = "model default" if think is None else ("on" if think else "off")
    print(f"4. Sending the first task's prompt ({source}, {len(prompt)} characters), thinking: {mode}, "
          f"max tokens {a.max_tokens}.\n   The first call also loads the model, so it can take a minute ...")
    t0 = time.time()
    try:
        data = call(a.host, "/api/chat", body, timeout=a.timeout)
    except urllib.error.HTTPError as e:
        msg = http_error_text(e)
        if "think" in msg.lower():
            fail(f"Ollama refused the thinking setting: {msg}", "rerun without --think, or with the other value")
        fail(f"Ollama returned HTTP {e.code}: {msg}", "make sure the Ollama app is up to date, then rerun this check")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        fail(f"no reply within {a.timeout:.0f} s ({getattr(e, 'reason', e)})",
             "the Mac may be short of memory: close other apps, or rerun with a larger --timeout")
    secs = time.time() - t0

    msg = data.get("message", {})
    content, thinking = msg.get("content", "") or "", msg.get("thinking", "") or ""
    done_reason = data.get("done_reason")
    tokens = data.get("eval_count")
    print(f"   took {secs:.1f} s, {tokens} tokens generated, finished because: {done_reason}")
    print(f"   thinking: {'yes, ' + str(len(thinking)) + ' characters (kept separate from the answer)' if thinking else 'no'}"
          + ("; the answer itself also contains a <think> section" if "<think>" in content.lower() else ""))
    shown = content if len(content) <= 2500 else content[:2500] + "\n   ... (cut here for display)"
    print("   reply:\n" + "\n".join("     | " + l for l in (shown or "(empty)").splitlines()))

    if done_reason == "length":
        where = "while still thinking" if thinking and not content.strip() else "while writing the answer"
        fail(f"the reply was cut off at {a.max_tokens} tokens {where}",
             "rerun with a larger --max-tokens (for example 8192), or with --think off; "
             "use the same setting for run_local.py")
    if "<rules>" not in content.lower():
        print("\nWARNING: the reply has no <rules> block, so run_local.py would score it as a parse error.")

    try:
        import harness
        g = harness.grade_output(harness.TASK_IDS[0], "A", content)
        print(f"5. Graded: {g['outcome']}" + (f" ({g['error']})" if g.get("error") else ""))
    except ImportError:
        print("5. Not graded here (z3-solver isn't installed: `pip install z3-solver`, needed for run_local.py too).")
    print("\nREADY: Ollama and the model work. Next: "
          f"python run_local.py {a.model} --tasks T1 --notations A --k 2"
          + (f" --think {a.think}" if a.think else "") + (f" --max-tokens {a.max_tokens}" if a.max_tokens != 4096 else ""))


if __name__ == "__main__":
    main()
