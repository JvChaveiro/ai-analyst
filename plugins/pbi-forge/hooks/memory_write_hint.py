"""Lembrete do plugin quando o Claude grava uma nota na memoria local.

Hook PostToolUse (matcher Write|Edit). Le o JSON do evento na entrada padrao e, se o
arquivo gravado for uma nota da memoria automatica do Claude Code
(~/.claude/projects/<projeto>/memory/<nota>.md, menos o indice MEMORY.md), devolve
um additionalContext lembrando que fato de ferramenta de Power BI vai para o plugin,
pelo comando /pbi-forge:lesson. Por que existe: a memoria local nao e versionada nem
chega a outras maquinas, e e ali que o aprendizado vazava.

Nunca bloqueia: qualquer entrada inesperada resulta em saida vazia e codigo 0.
Apenas biblioteca padrao. Saida em UTF-8.
"""
import json
import re
import sys

# Garante saida UTF-8 mesmo em console Windows.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HINT = ("Se isto é fato de ferramenta de Power BI, o destino é o plugin — use "
        "`/pbi-forge:lesson`; a memória é para como trabalhar.")

MEMORY_NOTE = re.compile(r"/\.claude/projects/[^/]+/memory/([^/]+\.md)$")


def hint_for(payload):
    """Texto do lembrete se o payload grava uma nota de memoria; senao None."""
    path = (payload.get("tool_input") or {}).get("file_path")
    if not isinstance(path, str):
        return None
    match = MEMORY_NOTE.search(path.replace("\\", "/").lower())
    if not match or match.group(1) == "memory.md":
        return None
    return HINT


def main(stdin_text):
    """Linha JSON a imprimir, ou string vazia."""
    try:
        payload = json.loads(stdin_text)
        if not isinstance(payload, dict):
            return ""
        hint = hint_for(payload)
    except Exception:
        return ""
    if hint is None:
        return ""
    return json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                              "additionalContext": hint}},
                      ensure_ascii=False)


if __name__ == "__main__":
    try:
        out = main(sys.stdin.read())
        if out:
            print(out)
    except Exception:
        pass
    sys.exit(0)
