# import sys
# import os
# import json
# from pipeline import run_pipeline

# GOLD   = "\033[38;2;201;168;76m"
# GREEN  = "\033[38;2;93;191;110m"
# RED    = "\033[38;2;217;83;79m"
# YELLOW = "\033[38;2;230;180;80m"
# CYAN   = "\033[38;2;100;200;220m"
# DIM    = "\033[2m"
# BOLD   = "\033[1m"
# RESET  = "\033[0m"
# LINE   = f"{DIM}{'─' * 60}{RESET}"


# def confidence_bar(score, width=30):
#     filled = int((score / 100) * width)
#     color = GREEN if score >= 75 else YELLOW if score >= 50 else RED
#     bar = "█" * filled + "░" * (width - filled)
#     return f"{color}{bar}{RESET} {BOLD}{score}%{RESET}"


# def print_header():
#     print()
#     print(f"{GOLD}{BOLD}  🏛  DRISHTI AI — Monument Recognition{RESET}")
#     print(f"{DIM}  Ollama · LLaVA 7b + Mistral + TF-IDF Reranking{RESET}")
#     print(f"{LINE}")


# def print_result(result, verbose=False):
#     if "error" in result:
#         print(f"\n{RED}  ✗ Error: {result['error']}{RESET}\n")
#         return

#     # Resolved location
#     print(f"  {DIM}Resolved to :{RESET} {result['resolved_location']}  "
#           f"{DIM}({result['resolved_lat']:.4f}, {result['resolved_lon']:.4f}){RESET}")

#     if result.get("safety_net"):
#         print(f"  {YELLOW}⚠  Safety net triggered — overrode Mistral's pick{RESET}")

#     print(f"\n{GOLD}{BOLD}  IDENTIFIED MONUMENT{RESET}")
#     print(LINE)
#     print(f"  {BOLD}{result['name']}{RESET}")
#     print()

#     print(f"  {DIM}Confidence{RESET}")
#     print(f"  {confidence_bar(result['confidence'])}")
#     print()

#     print(f"  {DIM}About{RESET}")
#     print(f"  {result['info']}")
#     print()

#     print(f"  {DIM}Why this match?{RESET}")
#     print(f"  {CYAN}{result['reason']}{RESET}")
#     print()

#     if result.get("ruling_out"):
#         print(f"  {DIM}Alternatives ruled out:{RESET}")
#         print(f"  {DIM}{result['ruling_out']}{RESET}")
#         print()

#     print(f"  {DIM}Top Candidates (hybrid score · distance){RESET}")
#     print(LINE)
#     for c in result["top_candidates"]:
#         is_match = c["name"] == result["name"]
#         marker   = f"{GREEN}✓{RESET}" if is_match else f"{DIM}·{RESET}"
#         name_str = f"{GOLD}{BOLD}{c['name']}{RESET}" if is_match else f"{DIM}{c['name']}{RESET}"
#         score_str = f"{GOLD}{c['score']:.3f}{RESET}" if is_match else f"{DIM}{c['score']:.3f}{RESET}"
#         print(f"  {marker} {name_str:<38} {score_str}  {DIM}{c['dist']} km{RESET}")
#     print(LINE)

#     if verbose:
#         print(f"\n  {DIM}── LLaVA Vision Analysis ──{RESET}")
#         for line in result["vision_description"].split("\n"):
#             print(f"  {DIM}{line}{RESET}")
#         print()


# if __name__ == "__main__":
#     import argparse

#     parser = argparse.ArgumentParser(
#         description="Drishti AI — Terminal Monument Recognition Test"
#     )
#     parser.add_argument("image",    help="Path to monument image (jpg/png)")
#     parser.add_argument("--place",  default="Konark", help='Location name e.g. "Konark" or "Puri" (default: Konark)')
#     parser.add_argument("--verbose", "-v", action="store_true", help="Show raw LLaVA vision output")
#     parser.add_argument("--json",   action="store_true",        help="Dump raw JSON result")
#     args = parser.parse_args()

#     if not os.path.exists(args.image):
#         print(f"{RED}✗ Image not found: {args.image}{RESET}")
#         sys.exit(1)

#     print_header()
#     print(f"\n  {DIM}Image   :{RESET} {args.image}")
#     print(f"  {DIM}Place   :{RESET} {args.place}")
#     print(f"\n  {YELLOW}⟳ Resolving location...{RESET}")
#     print(f"  {YELLOW}⟳ Running pipeline...{RESET}")
#     print(f"  {DIM}Step 1/3 — LLaVA vision analysis{RESET}")

#     result = run_pipeline(args.image, args.place)

#     print(f"  {DIM}Step 2/3 — TF-IDF semantic reranking{RESET}")
#     print(f"  {DIM}Step 3/3 — Mistral reasoning{RESET}")
#     print(f"\n  {GREEN}✓ Done{RESET}\n")

#     if args.json:
#         print(json.dumps(result, indent=2))
#     else:
#         print_result(result, verbose=args.verbose)

import sys
import os
import json
from pipeline import run_pipeline
from chatbot import chat, reset_chat

GOLD   = "\033[38;2;201;168;76m"
GREEN  = "\033[38;2;93;191;110m"
RED    = "\033[38;2;217;83;79m"
YELLOW = "\033[38;2;230;180;80m"
CYAN   = "\033[38;2;100;200;220m"
BLUE   = "\033[38;2;100;160;220m"
DIM    = "\033[2m"
BOLD   = "\033[1m"
RESET  = "\033[0m"
LINE   = f"{DIM}{'─' * 60}{RESET}"


def confidence_bar(score, width=30):
    filled = int((score / 100) * width)
    color = GREEN if score >= 75 else YELLOW if score >= 50 else RED
    return f"{color}{'█' * filled}{'░' * (width - filled)}{RESET} {BOLD}{score}%{RESET}"


def print_header():
    print()
    print(f"{GOLD}{BOLD}  🏛  DRISHTI AI — Monument Recognition{RESET}")
    print(f"{DIM}  Ollama · LLaVA 7b + Mistral + TF-IDF Reranking{RESET}")
    print(f"{LINE}")


def print_result(result, verbose=False):
    if "error" in result:
        print(f"\n{RED}  ✗ Error: {result['error']}{RESET}\n")
        return False

    print(f"  {DIM}Resolved to :{RESET} {result['resolved_location']}  "
          f"{DIM}({result['resolved_lat']:.4f}, {result['resolved_lon']:.4f}){RESET}")

    if result.get("safety_net"):
        print(f"  {YELLOW}⚠  Safety net triggered — overrode Mistral's pick{RESET}")

    print(f"\n{GOLD}{BOLD}  IDENTIFIED MONUMENT{RESET}")
    print(LINE)
    print(f"  {BOLD}{result['name']}{RESET}")
    print()
    print(f"  {DIM}Confidence{RESET}")
    print(f"  {confidence_bar(result['confidence'])}")
    print()
    print(f"  {DIM}About{RESET}")
    print(f"  {result['info']}")
    print()
    print(f"  {DIM}Why this match?{RESET}")
    print(f"  {CYAN}{result['reason']}{RESET}")
    print()

    if result.get("ruling_out"):
        print(f"  {DIM}Alternatives ruled out:{RESET}")
        print(f"  {DIM}{result['ruling_out']}{RESET}")
        print()

    print(f"  {DIM}Top Candidates (hybrid score · distance){RESET}")
    print(LINE)
    for c in result["top_candidates"]:
        is_match = c["name"] == result["name"]
        marker    = f"{GREEN}✓{RESET}" if is_match else f"{DIM}·{RESET}"
        name_str  = f"{GOLD}{BOLD}{c['name']}{RESET}" if is_match else f"{DIM}{c['name']}{RESET}"
        score_str = f"{GOLD}{c['score']:.3f}{RESET}" if is_match else f"{DIM}{c['score']:.3f}{RESET}"
        print(f"  {marker} {name_str:<38} {score_str}  {DIM}{c['dist']} km{RESET}")
    print(LINE)

    if verbose:
        print(f"\n  {DIM}── LLaVA Vision Analysis ──{RESET}")
        for line in result["vision_description"].split("\n"):
            print(f"  {DIM}{line}{RESET}")
        print()

    return True


def run_chatbot(monument_context: dict):
    """Interactive chat loop in the terminal."""
    name = monument_context.get("name", "this monument")
    print()
    print(f"{GOLD}{BOLD}  💬  DRISHTI CHAT  —  Ask me anything about {name}{RESET}")
    print(f"{DIM}  Commands: 'quit' or 'exit' to stop · 'reset' to clear history{RESET}")
    print(f"{LINE}")

    history = reset_chat()

    while True:
        try:
            print()
            user_input = input(f"  {BOLD}You{RESET}  › ").strip()
        except (KeyboardInterrupt, EOFError):
            print(f"\n  {DIM}Chat ended.{RESET}\n")
            break

        if not user_input:
            continue

        if user_input.lower() in ("quit", "exit", "q"):
            print(f"\n  {DIM}Chat ended. Goodbye!{RESET}\n")
            break

        if user_input.lower() == "reset":
            history = reset_chat()
            print(f"  {YELLOW}↺ Conversation history cleared.{RESET}")
            continue

        print(f"\n  {GOLD}Drishti{RESET} {DIM}(thinking...)  {RESET}", end="\r")
        reply, history = chat(history, user_input, monument_context)

        # Clear the "thinking" line then print reply
        print(f"  {GOLD}{BOLD}Drishti{RESET} › {reply}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Drishti AI — Terminal Monument Recognition + Chat")
    parser.add_argument("image",     help="Path to monument image (jpg/png)")
    parser.add_argument("--place",   default="Konark", help='Location name e.g. "Konark" (default: Konark)')
    parser.add_argument("--verbose", "-v", action="store_true", help="Show raw LLaVA output")
    parser.add_argument("--json",    action="store_true",        help="Dump raw JSON result and exit")
    parser.add_argument("--no-chat", action="store_true",        help="Skip chatbot after recognition")
    args = parser.parse_args()

    if not os.path.exists(args.image):
        print(f"{RED}✗ Image not found: {args.image}{RESET}")
        sys.exit(1)

    print_header()
    print(f"\n  {DIM}Image :{RESET} {args.image}")
    print(f"  {DIM}Place :{RESET} {args.place}")
    print(f"\n  {YELLOW}⟳ Resolving location & running pipeline...{RESET}")
    print(f"  {DIM}Step 1/3 — LLaVA vision analysis{RESET}")

    result = run_pipeline(args.image, args.place)

    print(f"  {DIM}Step 2/3 — TF-IDF semantic reranking{RESET}")
    print(f"  {DIM}Step 3/3 — Mistral reasoning{RESET}")
    print(f"\n  {GREEN}✓ Done{RESET}\n")

    if args.json:
        print(json.dumps(result, indent=2))
        sys.exit(0)

    success = print_result(result, verbose=args.verbose)

    if success and not args.no_chat:
        run_chatbot(result)