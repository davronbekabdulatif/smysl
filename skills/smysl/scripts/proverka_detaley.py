#!/usr/bin/env python3
"""Сверка конкретных деталей правки с источниками.

Берёт текст правки (файл smysl.md с таблицами "было / стало" или полную
предложенную версию) и тексты источников (txt/md, уже извлечённые из pdf,
docx, pptx). Выписывает из правки числа, проценты, имена собственные и
фразы в кавычках, которых нет в исходном тексте, и ищет каждую в источниках.
Печатает то, что не найдено: это кандидаты в выдуманные детали, их надо
либо подтвердить источником, либо заменить на [что именно: ...].

Запуск:
  python3 proverka_detaley.py --pravka smysl.md --ishodnik text.md \
      --istochniki src1.txt src2.txt ...

Скрипт грубый: он не понимает смысла, а ловит детали, которые нельзя найти
ни в исходнике, ни в источниках. Найденное проверять глазами.
"""
import argparse
import re
import sys


def norm(s):
    s = s.lower().replace("ё", "е")
    s = re.sub(r"[   ⁠‑]", " ", s)
    s = re.sub(r"[–—−]", "-", s)
    s = re.sub(r"\s+", " ", s)
    return s


def stalo_text(text):
    """Если в файле таблицы "| Было | Стало |", берём только колонку "Стало"."""
    out = []
    col = None
    for line in text.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            low = [norm(c) for c in cells]
            if "стало" in low:
                col = low.index("стало")
                continue
            if col is not None and len(cells) > col and not set(cells[col]) <= set("-: "):
                out.append(cells[col])
        else:
            col = None if not line.strip() else col
    return "\n".join(out) if out else text


STOP = set("""Было Стало Почему Источник Слайд Что Кто Как Где Когда Банк Это Если Для
Они Его Её Их Мы Вы Не Но И А В На По От До Из При Без Все Каждый Одной Слова Термин""".split())


def details(text):
    found = set()
    for m in re.finditer(r'"([^"]{3,120})"', text):
        found.add(("цитата", m.group(1)))
    for m in re.finditer(r"\d[\d\s.,–-]*\s?%?", text):
        v = m.group(0).strip(" .,–-")
        if len(re.sub(r"\D", "", v)) >= 1 and not re.fullmatch(r"\d", v):
            found.add(("число", v))
    for m in re.finditer(r"(?<![.!?]\s)(?<!^)\b([А-ЯЁA-Z][а-яёa-z]{2,}(?:\s[А-ЯЁA-Z][а-яёa-z]{2,})?)", text, re.M):
        w = m.group(1)
        if w.split()[0] not in STOP:
            found.add(("имя", w))
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pravka", required=True)
    ap.add_argument("--ishodnik", required=True, help="исходный текст, который правили")
    ap.add_argument("--istochniki", nargs="+", required=True)
    a = ap.parse_args()

    pravka = stalo_text(open(a.pravka, encoding="utf-8").read())
    ishod = norm(open(a.ishodnik, encoding="utf-8").read())
    src = norm(" ".join(open(p, encoding="utf-8", errors="ignore").read() for p in a.istochniki))

    missing = []
    for kind, d in sorted(details(pravka)):
        n = norm(d)
        if n in ishod or n in src:
            continue
        if kind == "число" and re.sub(r"\s", "", n) in re.sub(r"\s", "", src + ishod):
            continue
        missing.append((kind, d))

    if not missing:
        print("Все числа, имена и фразы в кавычках найдены в исходнике или источниках.")
        return 0
    print(f"Не найдено в исходнике и источниках: {len(missing)}. Проверить глазами:")
    for kind, d in missing:
        print(f"  [{kind}] {d}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
